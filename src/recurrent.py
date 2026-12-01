"""Small recurrent networks (RNN, LSTM, GRU) in NumPy, with 1 or more stacked layers.

Each network reads a sequence of daily values and predicts the next day's value from the
last hidden state of the top layer:  sequence -> [recurrent layer] x L -> dense -> value.
Gradients are computed with back-propagation through time; `gradient_check()` compares
them with numerical derivatives.
"""

import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


class RecurrentLayer:
    """One recurrent layer. cell = 'rnn', 'lstm' or 'gru'."""

    GATES = {"rnn": 1, "lstm": 4, "gru": 3}

    def __init__(self, cell, n_in, n_hidden, rng):
        self.cell, self.H = cell, n_hidden
        k = self.GATES[cell]
        self.p = {
            "Wx": rng.normal(0, 1 / np.sqrt(n_in), (n_in, k * n_hidden)),
            "Wh": rng.normal(0, 1 / np.sqrt(n_hidden), (n_hidden, k * n_hidden)),
            "b": np.zeros(k * n_hidden),
        }
        if cell == "lstm":
            self.p["b"][n_hidden:2 * n_hidden] = 1.0  # forget gate starts open
        if cell == "gru":
            self.p["bhn"] = np.zeros(n_hidden)  # bias inside the reset gate (as in PyTorch)

    def forward(self, X):
        """X: (batch, time, n_in) -> hidden states (batch, time, H)."""
        p, H = self.p, self.H
        B, T, _ = X.shape
        h = np.zeros((B, H))
        c = np.zeros((B, H))
        out = np.empty((B, T, H))
        self.cache = []
        for t in range(T):
            x = X[:, t]
            if self.cell == "rnn":
                h_new = np.tanh(x @ p["Wx"] + h @ p["Wh"] + p["b"])
                self.cache.append((x, h, h_new))
            elif self.cell == "lstm":
                z = x @ p["Wx"] + h @ p["Wh"] + p["b"]
                i, f = sigmoid(z[:, :H]), sigmoid(z[:, H:2 * H])
                g, o = np.tanh(z[:, 2 * H:3 * H]), sigmoid(z[:, 3 * H:])
                c_new = f * c + i * g
                tc = np.tanh(c_new)
                h_new = o * tc
                self.cache.append((x, h, c, i, f, g, o, tc))
                c = c_new
            else:  # gru: gates in the order r, z, n
                ax = x @ p["Wx"] + p["b"]
                ah = h @ p["Wh"]
                r = sigmoid(ax[:, :H] + ah[:, :H])
                u = sigmoid(ax[:, H:2 * H] + ah[:, H:2 * H])
                hn = ah[:, 2 * H:] + p["bhn"]
                n = np.tanh(ax[:, 2 * H:] + r * hn)
                h_new = (1 - u) * n + u * h
                self.cache.append((x, h, r, u, n, hn))
            h = h_new
            out[:, t] = h
        return out

    def backward(self, dOut):
        """dOut: gradient w.r.t. every hidden state (batch, time, H). Returns dX."""
        p, H = self.p, self.H
        g = {k: np.zeros_like(v) for k, v in p.items()}
        B, T, _ = dOut.shape
        dX = np.empty((B, T, p["Wx"].shape[0]))
        dh_next = np.zeros((B, H))
        dc_next = np.zeros((B, H))
        for t in reversed(range(T)):
            dh = dOut[:, t] + dh_next
            if self.cell == "rnn":
                x, h_prev, h_new = self.cache[t]
                dz = dh * (1 - h_new ** 2)
                g["Wx"] += x.T @ dz
                g["Wh"] += h_prev.T @ dz
                g["b"] += dz.sum(0)
                dX[:, t] = dz @ p["Wx"].T
                dh_next = dz @ p["Wh"].T
            elif self.cell == "lstm":
                x, h_prev, c_prev, i, f, gg, o, tc = self.cache[t]
                do = dh * tc
                dc = dc_next + dh * o * (1 - tc ** 2)
                dz = np.concatenate([dc * gg * i * (1 - i), dc * c_prev * f * (1 - f),
                                     dc * i * (1 - gg ** 2), do * o * (1 - o)], axis=1)
                g["Wx"] += x.T @ dz
                g["Wh"] += h_prev.T @ dz
                g["b"] += dz.sum(0)
                dX[:, t] = dz @ p["Wx"].T
                dh_next = dz @ p["Wh"].T
                dc_next = dc * f
            else:
                x, h_prev, r, u, n, hn = self.cache[t]
                dn = dh * (1 - u) * (1 - n ** 2)
                du = dh * (h_prev - n) * u * (1 - u)
                dr = dn * hn * r * (1 - r)
                dax = np.concatenate([dr, du, dn], axis=1)
                dah = np.concatenate([dr, du, dn * r], axis=1)
                g["Wx"] += x.T @ dax
                g["b"] += dax.sum(0)
                g["Wh"] += h_prev.T @ dah
                g["bhn"] += (dn * r).sum(0)
                dX[:, t] = dax @ p["Wx"].T
                dh_next = dh * u + dah @ p["Wh"].T
        self.grads = g
        return dX


class Forecaster:
    """Stacked recurrent layers + a dense output, trained with Adam on mean squared error."""

    def __init__(self, cell, n_hidden, n_layers, seed=0, n_in=1):
        rng = np.random.default_rng(seed)
        self.layers = [RecurrentLayer(cell, n_in if i == 0 else n_hidden, n_hidden, rng)
                       for i in range(n_layers)]
        self.out = {"w": rng.normal(0, 1 / np.sqrt(n_hidden), n_hidden), "c": np.zeros(1)}
        self.adam_state = {}
        self.step = 0

    def params(self):
        items = [(f"L{i}_{k}", layer.p, k) for i, layer in enumerate(self.layers) for k in layer.p]
        return items + [("out_w", self.out, "w"), ("out_c", self.out, "c")]

    def get_weights(self):
        return {name: d[k].copy() for name, d, k in self.params()}

    def set_weights(self, w):
        for name, d, k in self.params():
            d[k] = w[name].copy()

    def predict(self, X):
        h = X
        for layer in self.layers:
            h = layer.forward(h)
        self.last = h[:, -1]
        return self.last @ self.out["w"] + self.out["c"][0]

    def loss_and_grads(self, X, y):
        pred = self.predict(X)
        err = pred - y
        loss = (err ** 2).mean()
        dpred = 2 * err / len(y)
        grads = {"out_w": self.last.T @ dpred, "out_c": np.array([dpred.sum()])}
        top = self.layers[-1]
        dOut = np.zeros((X.shape[0], X.shape[1], top.H))
        dOut[:, -1] = np.outer(dpred, self.out["w"])
        for i in reversed(range(len(self.layers))):
            dOut = self.layers[i].backward(dOut)
            for k, v in self.layers[i].grads.items():
                grads[f"L{i}_{k}"] = v
        return loss, grads

    def adam_update(self, grads, lr, b1=0.9, b2=0.999, eps=1e-8, clip=1.0):
        norm = np.sqrt(sum((v ** 2).sum() for v in grads.values()))
        scale = min(1.0, clip / (norm + 1e-12))  # gradient clipping
        self.step += 1
        for name, d, k in self.params():
            gk = grads[name] * scale
            m, v = self.adam_state.get(name, (np.zeros_like(gk), np.zeros_like(gk)))
            m = b1 * m + (1 - b1) * gk
            v = b2 * v + (1 - b2) * gk ** 2
            self.adam_state[name] = (m, v)
            d[k] -= lr * (m / (1 - b1 ** self.step)) / (np.sqrt(v / (1 - b2 ** self.step)) + eps)

    def fit(self, X, y, X_val, y_val, lr, batch=32, max_epochs=300, patience=30, seed=0):
        """Early stopping: keep the weights with the lowest validation MSE."""
        rng = np.random.default_rng(seed)
        best, best_w, best_epoch, wait = np.inf, self.get_weights(), 0, 0
        for epoch in range(1, max_epochs + 1):
            order = rng.permutation(len(X))
            for s in range(0, len(X), batch):
                idx = order[s:s + batch]
                _, g = self.loss_and_grads(X[idx], y[idx])
                self.adam_update(g, lr)
            val = ((self.predict(X_val) - y_val) ** 2).mean()
            if val < best - 1e-7:
                best, best_w, best_epoch, wait = val, self.get_weights(), epoch, 0
            else:
                wait += 1
                if wait >= patience:
                    break
        self.set_weights(best_w)
        return best, best_epoch, epoch


def gradient_check():
    rng = np.random.default_rng(1)
    X, y = rng.normal(size=(4, 6, 1)), rng.normal(size=4)
    for cell in ["rnn", "lstm", "gru"]:
        net = Forecaster(cell, n_hidden=3, n_layers=2, seed=2)
        _, g = net.loss_and_grads(X, y)
        worst = 0.0
        for name, d, k in net.params():
            v = d[k]
            for j in range(v.size):
                old = v.flat[j]
                v.flat[j] = old + 1e-5
                up = net.loss_and_grads(X, y)[0]
                v.flat[j] = old - 1e-5
                down = net.loss_and_grads(X, y)[0]
                v.flat[j] = old
                num = (up - down) / 2e-5
                worst = max(worst, abs(num - g[name].flat[j]) / max(1e-8, abs(num) + abs(g[name].flat[j])))
        assert worst < 1e-5, f"{cell}: gradient check failed ({worst:.1e})"
    return True
