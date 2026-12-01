# What Others Have Found

For each hypothesis and method, this page answers three questions: **has it been done before, is our result unique, and what do we add?**

## Summary

| Part | Done before? | Is our result unique? |
|---|---|---|
| H1 Concentration | Yes, many times | No: background |
| H2 Pressure turning point | Yes, including in London | No: we apply it |
| H3 Redistribution on event days | Partly | Partly |
| H4 Management spillovers | Hardly at all (not measured) | **Yes: our clearest contribution** |
| Forecasting with RNN, LSTM and GRU | Yes, many times | No: a tool |
| Alert levels | Yes, mainly for metro systems in China | No: a tool |

## H1 — Concentration

**Done before?** Yes. TfL's Elizabeth line evaluation reports 125,000 new jobs registered within 1 km of Elizabeth line stations between 2022 and 2023 (Transport for London, 2025). A comparison of the Jubilee Line Extension and Madrid's Metrosur found that the economic benefits appeared mostly around stations where land-use plans were already in place (Mejia-Dorantes & Lucas, 2014). Stratford's own growth is well documented: 128 million passenger movements in 2019, up from 40 million in 2006 (London Legacy Development Corporation; London Borough of Newham).

**Unique?** No. Part 1 describes the same growth with open data.

## H2 — Pressure turning point

**Done before?** Yes. Yap, Wong & Cats (2023) estimated how London Underground passengers value crowding from the routes they actually chose, and found that after the pandemic passengers dislike crowding more than before. Tirachini, Hensher & Rose (2013) review how crowding affects passengers and operations, including waiting time, reliability and well-being.

**Unique?** No. Part 3 applies Yap, Wong & Cats (2023) to the trains leaving Stratford.

## H3 — Redistribution on event days

**Done before?** Partly. Studies of special events look at the stations *closest to the venue*: for example, why pedestrian flow management in train stations worked at the Paris 2024 Olympics (Dubroca-Voisin, 2025), and crowds converging on Sun Yat-sen Memorial Hall station after events at the 40,000-seat Taipei Dome (Taipei Metro, 2025).

**Unique?** Partly. We found no study asking whether, when the main hub is busy, people use *other nearby stations instead*.

## H4 — Management spillovers

**Done before?** For unplanned closures, yes: Silva, Kang & Airoldi (2015) measured the effect of line and station closures in London, and Kaparias et al. (2019) used Oyster data to see whether passengers continue, change station or leave the network when there is disruption. For **deliberate crowd control**, only operational documents exist. A Crossrail Learning Legacy paper notes that Stratford had to handle regular football crowds after West Ham moved in, without the resources available during the Olympics (Harmer, 2016). Operators elsewhere do the same thing on purpose: Taipei Metro advises concert-goers to use the next station, Taipei City Hall, instead of the one next to the Taipei Dome.

**Unique?** **Yes.** We found no study that measures how much match-day crowd control at Stratford pushes people to nearby stations.

## Methods

**Forecasting.** Comparisons of RNN, LSTM and GRU for station passenger numbers are common, with mixed winners. At Nanjing East Road station in Shanghai, a GRU beat an LSTM for short-term rolling forecasts (Sha et al., 2020); other studies also find GRU slightly ahead of LSTM. Our result (GRU slightly ahead, all three close) fits this.

**Alerts.** A study of the Hongqiao hub in Shanghai set absolute, relative and sudden-change warning thresholds for passenger flow (Yuan et al., 2019), and a Guangzhou study built an early-warning system for passenger surges from ticket-gate data (Huan, Yao & Li, 2019). These work in real time inside stations. Ours works by day, which is all our data allow.

## Our contribution

1. **Measuring where match-day pressure goes (H3, H4)**, using only open daily data. This is the gap we found.
2. **Reporting accuracy station by station**, not as one average, and linking it to who is under-represented (see `docs/data_fairness.md`).
3. **A fully reproducible open-data pipeline**, without personal journey data.

H1, H2 and the models are context and tools, not contributions, and we say so when presenting.

## References

- Dubroca-Voisin, C.-M. (2025). The people at the gates: an analysis of the reasons of pedestrian flow management success in train stations at the Olympic Paris 2024 Games. HAL hal-05436537.
- Ghasemlou, K., Ergun, M. & Dadashzadeh, N. (2021). Exploring equity in public transportation planning using smart card data. *Sensors*, 21(9), 3039. <https://doi.org/10.3390/s21093039>
- Harmer, C. (2016). *Stratford Station – fit for football?* Crossrail Learning Legacy technical paper. <https://learninglegacy.crossrail.co.uk/documents/stratford-station-fit-football/>
- Huan, N., Yao, E. & Li, B. (2019). Early warning mechanism for the surge of passengers in metro systems based on automated fare collection data: case study of Guangzhou, China. *Transportation Research Record*. <https://doi.org/10.1177/0361198119838847>
- Kaparias, I., Xu, C., Smith, R. & Winslett, D. (2019). Assessing the customer impact of service disruptions on the London Underground network using Automated Fare Collection data. *8th Symposium of the European Association for Research in Transportation (hEART)*, Budapest.
- London Borough of Newham. Stratford regeneration: Stratford station. <https://newham.gov.uk/regeneration-1/stratford/3>
- London Legacy Development Corporation. Why Stratford Station needs an upgrade. <https://www.queenelizabetholympicpark.co.uk/node/3743>
- Mejia-Dorantes, L. & Lucas, K. (2014). Public transport investment and local regeneration: a comparison of London's Jubilee Line Extension and the Madrid Metrosur. *Transport Policy*, 35, 241–252.
- Sha, S., Li, J., Zhang, K., Yang, Z., Wei, Z., Li, X. & Zhu, X. (2020). RNN-based subway passenger flow rolling prediction. *IEEE Access*, 8, 15232–15240.
- Silva, R., Kang, S. M. & Airoldi, E. M. (2015). Predicting traffic volumes and estimating the effects of shocks in massive transportation systems. *PNAS*, 112(18), 5643–5648.
- Taipei Metro (2025). AI-driven passenger flow management system at Sun Yat-sen Memorial Hall station. UITP Awards project. <https://www.uitp.org/de/award-projects/ai-driven-passenger-flow-management-system-at-sun-yat-sen-memorial-hall-station/>
- Tirachini, A., Hensher, D. A. & Rose, J. M. (2013). Crowding in public transport systems: effects on users, operation and implications for the estimation of demand. *Transportation Research Part A*, 53, 36–52.
- Transport for London (2025). *Evidencing the value of the Elizabeth line* and *Elizabeth line post-opening evaluation: transport outcomes, interim findings*. <https://tfl.gov.uk/corporate/publications-and-reports/elizabeth-line-benefits-framework>
- Yap, M., Wong, H. & Cats, O. (2023). Public transport crowding valuation in a post-pandemic era. *Transportation*. <https://doi.org/10.1007/s11116-023-10420-1>
- Yuan, T., Zeng, X., Xiong, Q. & Wu, C. (2019). Research on the warning threshold of rail transit passenger flow by big data. In *ITASC 2019 Proceedings*, Smart Innovation, Systems and Technologies 127. Springer. <https://doi.org/10.1007/978-981-13-7542-2_16>
