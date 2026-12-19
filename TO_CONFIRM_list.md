# TO CONFIRM list: Smart Solar Street Lighting deck (v3, 19 Dec 2026, with the completed Part 3)

Version 2 replaced assumed numbers with sourced values where a source exists. Version 3 adds what the completed Part 3 report settles, and removes the TO CONFIRM tags from the slides (section B lists the design values instead). Sizing, simulation and cost (slides 13–16) share one model, so change an input in `source/model.py` and rebuild rather than editing slide numbers by hand.

## A. Resolved with sources (v2) and from the completed Part 3 (v3)

| Item | v1 assumption | v2 value | Source | Slides |
|---|---|---|---|---|
| Design-month solar resource | 5.0 PSH | December 5.67 kWh/m²/day on 25° tilt (19 years of hourly data) | [9] | 8, 13, 14 |
| Panel heat loss | 0.80 flat | −0.41 %/°C measured in Muscat; summer cell ≈ 60 °C → −14 %, peak ≈ 76 °C → −21 %; December factor 0.91 | [4][5][9] | 4, 13 |
| Dust loss; missing Part 2 ref [5] | 10 %, no source | Muscat 2 MW plant: −4.8 % at 1 week, −18.1 % at 3, −38.1 % at 5; ≈ 8 % average with 3-week cleaning, design 10 %. New ref [5] | [5] | 4, 8, 13 |
| Battery ageing rule | life halves per +10 °C | Dropped: that is a lead-acid rule. Uses LiFePO4 limits instead (charge 5–50 °C, discharge −20–50 °C) | [6][7][16] | 4 |
| Lux check | not done | Lumen method ≈ 7.8 lux full (meets EN 13201 P4 = 5 lx), ≈ 2.35 lux dimmed (meets P6 = 2 lx) | [10] | 7 |
| Cycle life | LiFePO4 ≈ 2,000, gel ≈ 600 | LiFePO4 2,500 / 5,000 cycles at 80 / 50 % DoD; gel 500 / 750 | [7][8] | 12 |
| Battery size | 120 Ah | **150 Ah (1,920 Wh)**. 120 Ah gives only 2.9 December nights and fails NFR-01; 150 Ah gives 3.6 (2.6 without dimming) | model | 12, 13, 14 |
| Panel size | 200 Wp | 200 Wp confirmed (minimum 100 Wp); refills an empty battery in ≈ 3 sunny December days | model | 13 |
| Night length | 12 h | December night 13.3 h (sunset 17:25, sunrise 06:44) | [9] | 13, 14 |
| Dimming saving | ≈ 30 % | 32.3 % per year, **29.3 % in December** (just under the 30 % target) | model | 7, 14, 19 |
| Reliability | 1-night simulation | 19-year hourly run: 9 short nights out of 6,939 (99.9 %) | model, [9] | 14 |
| Electricity price | 50 baisa/kWh (100 high) | 25 baisa/kWh government tariff from 2025; high case 46 baisa (cost-reflective night price + distribution) | [11][12] | 16 |
| Discount rate | 6 % | 4.3 % (10-year Omani government bond, Nov 2025) | [13] | 16 |
| Grid emission factor | 0.5 kg/kWh | 0.49 kg CO₂/kWh → 87 kg CO₂ avoided per light per year | [14] | 18 |
| Grid extension cost | 12,000 OMR/km, no source | Kept, cross-checked against ESMAP $8–10k/km (2000) plus inflation | [15] | 15, 16 |
| Panel and battery prices | ≈ 650 OMR total | Panels 85, LiFePO4 150 Ah 155 OMR from retail listings; total 648 OMR | listings | 15 |
| Battery disposal rule | not named | MD 18/1993 hazardous waste regulations, amended by MD 56/2002 | [18] | 18 |
| National context | none | MTCIT expression of interest for solar street lights | [17] | 2 |
| Functional decomposition | draft | F-01 Generate energy, F-02 Store energy, F-03 Control lighting, F-04 Detect movement, F-05 Monitor system, with the sub-functions of Figure 3.1 | Part 3, 3.3 | 10 |
| Behavioral model | draft flow | Main flow follows Figure 3.2 (activity diagram); battery check, status timer and fail-safe kept as model detail | Part 3, 3.4 | 11 |
| Small-scale prototype | team decision | Planned (assumption in 3.2.3) | Part 3, 3.2.3 | 3 |
| Ethics and legal issues | draft | Six-category issues table and IEEE Code of Ethics discussion | Part 3, 3.5.1–3.5.2 [22] | 17 |
| Standards | our list | IEC 60598-2-3, IEC 60529, CIE 115 from the report, plus EN 13201-2, IEC 61215/61730, 62619, 62109-1 | Part 3, 3.5.3 [19]–[21] | 18 |
| Dimmed light level vs class | not checked | ≈ 2.4 lux dimmed, meets P6 | [10] | 7, 17 |

## B. Design values and estimates (no longer tagged on the slides)

The completed Part 3 report does not set these values. On 19 Dec the team chose to present them as our design values instead of tagging them TO CONFIRM. They still appear on the hidden Q&A page under "Design values". Prices are marked "indicative" on slides 15–16 until local quotes arrive. The sizing and cost slides depend on these values, so change them in source/model.py and rebuild.

| # | Item | Value used | Slides |
|---|---|---|---|
| 1 | Cleaning interval for the panel (sets the 10 % dust allowance) | every ≈ 3 weeks | 4, 8, 13 |
| 2 | LED power, luminaire efficacy and utilisation factor | 40 W, 150 lm/W, UF 0.4 (from the chosen luminaire's photometry) | 7, 12, 13 |
| 3 | Lamp schedule: full until 22:00 and from 05:00 (not set in Part 3) | December saving 29.3 % with this schedule | 11, 13, 14, 19 |
| 4 | Idle dim level and hold time (not set in Part 3) | 30 %, 2 min | 11, 14, 17 |
| 5 | Low-energy mode thresholds (not set in Part 3) | SOC < 25 %: idle 20 %, full 70 % | 11, 14 |
| 6 | Share of late night with motion | ≈ 20 % | 13, 14 |
| 7 | Electronics standby power | 1 W (24 Wh/day) | 13 |
| 8 | Status message interval (not set in Part 3) | every 15 min | 6, 10, 11 |
| 9 | Decision-matrix weights and scores (not in Part 3) | see slide 9 | 9 |
| 10 | Enclosure IP65 and parts rated ≥ 60 °C | to choose | 7 |
| 11 | Prices: MPPT, LED luminaire, controller parts, enclosure | 38, 35, 15, 25 OMR | 15 |
| 12 | Pole, foundation and installation | 220 + 75 OMR | 15 |
| 13 | Grid light and network costs | 330 OMR light, 10 OMR/m cable, 100 OMR service, 12,000 OMR/km | 15, 16 |
| 14 | Maintenance costs | grid 8, solar incl. cleaning 20 OMR/yr | 16 |
| 15 | Battery replacement | 155 OMR in years 8 and 16 | 16, 18 |
| 16 | Oman Highway Design Standards lighting section | not yet checked | 18 |
| 17 | Whether Oman's hazardous-waste rules name lithium batteries | not yet checked | 18 |

## C. Key v2 results (for the report)

- Daily load in December: 400 Wh with dimming (lamp 376 + electronics 24), 557 Wh without.
- December PV energy into the battery: 840 Wh/day from 200 Wp (derating 0.74 = heat 0.91 × dust 0.90 × MPPT/wiring 0.95 × charging 0.95).
- Lifecycle cost over 20 years at 4.3 %: solar 1,102 OMR; grid light at the grid edge 844; city light on an existing feeder 594.
- Break-even: solar is cheaper beyond ≈ 640 m from the grid. On a city street solar never pays back (NPV −508 OMR at 25 baisa, −459 at 46).
- Rural road 1 / 2 / 3 km from the grid: solar is cheaper from day 1, NPV +142 / +542 / +942 OMR.

## References

- [3] Oman Vision 2040 Implementation Follow-up Unit, Oman Vision 2040 Document, 2020.
- [4] E. Skoplaki and J. A. Palyvos, "On the temperature dependence of photovoltaic module electrical performance," Solar Energy, vol. 83, no. 5, pp. 614–624, 2009.
- [5] I. Al Siyabi, A. Al Mayasi, A. Al Shukaili and S. Khanna, "Effect of soiling on solar photovoltaic performance under desert climatic conditions," Energies, vol. 14, no. 3, 659, 2021. doi:10.3390/en14030659
- [6] J. Vetter et al., "Ageing mechanisms in lithium-ion batteries," J. Power Sources, vol. 147, pp. 269–281, 2005.
- [7] Victron Energy, "12,8 & 25,6 Volt Lithium Iron Phosphate Batteries Smart" datasheet (cycle life, temperature limits).
- [8] Victron Energy, "GEL and AGM batteries" datasheet (deep-cycle gel cycle life).
- [9] European Commission JRC, PVGIS 5.3, PVGIS-SARAH3 hourly radiation and ERA5 temperature, 2005–2023, 23.59° N, 58.41° E (accessed 18 Dec 2026).
- [10] CEN, EN 13201-2:2015 Road lighting, Part 2: Performance requirements (P classes).
- [11] Authority for Public Services Regulation, Decision 44/2024, electricity tariffs from 1 Jan 2025 (Oman Observer).
- [12] APSR, Cost Reflective Tariffs for Large Government, Commercial and Industrial Customers, 2017 (via ESMAP RISE).
- [13] Arab News, Oman Government Development Bonds 78 and 79 auction results, 20 Nov 2025 (10-year yield 4.29 %).
- [14] LowCarbonPower.org, Oman electricity carbon intensity 490 gCO2eq/kWh, Jul 2025–Jun 2026 (EIA, Ember, IEA data).
- [15] NRECA / ESMAP, Reducing the Cost of Grid Extension for Rural Electrification, Report 227/00, 2000.
- [16] M. Schimpe et al., "Comprehensive modeling of temperature-dependent degradation mechanisms in lithium iron phosphate batteries," J. Electrochem. Soc., vol. 165, no. 2, 2018.
- [17] Zawya, "Oman MTCIT unveils plans for solar-powered street lights" (expression of interest).
- [18] Ministerial Decision 18/1993, Regulations on the Management of Hazardous Waste, amended by MD 56/2002 (FAOLEX / UNEP LEAP).
- [19] IEC 60598-2-3:2002+AMD1:2011, Luminaires for road and street lighting.
- [20] IEC 60529:1989+AMD1:1999+AMD2:2013, Degrees of protection provided by enclosures (IP Code).
- [21] CIE 115:2010, Lighting of Roads for Motor and Pedestrian Traffic, 2nd ed.
- [22] IEEE Code of Ethics.

Web links: PVGIS https://re.jrc.ec.europa.eu/pvg_tools/ · [5] https://doi.org/10.3390/en14030659 · [7][8] https://www.victronenergy.com/batteries
