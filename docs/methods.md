# Methods and limitations

## Common protocol

Main station network: 162 stations from 30 countries, 8 KNMI Dutch and 154 outside the Netherlands NOAA GHCN-M adjusted monthly series. The European sample is a station-equal mean, including the Netherlands, not area weighted; Germany contributes 51 stations. Main coverage requires complete December 1960–December 2025 observations. Dutch daily observations are aggregated only over complete months. Calendar/day weighting includes leap years; annual is Jan–Dec, winter DJF is labelled by January, spring MAM, summer JJA and autumn SON. The De Bilt homogenized long-record comparison starts 1901 and ends 2025; a 2026 provisional headline value is only sensitivity, not a full observed year in main fits.

The common blind detector minimizes n log(RSS/n)+(2k−1)log(n) using exact dynamic programming, usually a ten-year minimum segment; break dates label the first year of the new fitted level. Candidate years are used only for scoring/descriptive comparisons after fits, not supplied to the main detector. Earlier visual inspection and hypothesis exploration affect interpretation and feature choices. Constant and smooth trends are relevant alternatives. A selected date is not a physical discontinuity.

## Validation and timing

Blocked five-year evaluation uses held-out test blocks and omits adjacent years in training; it can include future training periods. Frozen fits use 1961–1985 training, evaluate 1986–2025; rolling and alternative training cutoffs are sensitivity studies. Shared contemporaneous observed predictors make these retrospective reconstructions, not forecasts or independent causal experiments. A frozen series beginning 1986 cannot test a 1988 minimum-ten-year break. Negative R² is valid. Root-mean-square error is degrees Celsius; R² improvements are dimensionless differences (multiply by 100 for percentage points).

Structural change searches allow a date-dependent intercept; use 4,999 fixed-design block-wild bootstrap resamples, 3-year blocks, date and relevant feature search corrections, and one optional intercept shift. Results across seasons and overlapping windows are exploratory and dependent; primary corrected tests did not pass.

## Distances and near-surface paths

Geography uses Natural Earth approximate coast and marine masks and NOAA station coordinates, fixed locations, no relocation correction. The North Sea distance is distance to approximate sampled coastline vertices, not actual travel. 2D near-surface transport uses six-hourly 10m winds, ~1.9° Gaussian grid, 45-minute midpoint steps and 24/48/72-hour sensitivity. 15,404,256 attempted, 15,403,780 valid, 476 excluded outside supported latitude. Contact uses any classified midpoint; conditional durations/SST are undefined with no contact. Ocean SST sampled from ERSSTv5 is not direct heat flux. Coastal resolution and local turbulence, vertical motion and land/sea breezes are not resolved. A spatial test leaves one country out but uses known station normals and contemporaneous weather inputs.

## 3D endpoint experiment

Period 1961–2025, 162 sites, 7,702,128 daily paths and 30,808,512 endpoints. NOAA NCEP–NCAR Reanalysis 1 at 2.5°, daily averages for u/v, omega, air temperature and surface pressure, 12 levels 1000..100 hPa. Nominal noon releases are at 92.5% and 85% of local gridded surface pressure (UI labels 925 and 850 are not fixed pressure surfaces); four lookbacks: 5, 7, 14 and 30 days. Three-hour midpoint integration on a sphere with pressure interpolation and terrain/top bounds. Twelve operational source regions, first match wins. These are endpoint positions of reconstructed paths, not measured air parcels, last surface contact, moisture origins or heat sources.

Source temperature = historical location/pressure/time-of-year climatology (1961–1990) + anomaly. Transport change = arrival aloft − source. Dry component uses T in kelvin × ((p_arrival/p_source)^0.2854 − 1). Remainder includes mixing, condensation/evaporation, radiation, surface exchange and model errors; no direct surface heat flux measured. Potential temperature uses 1000 hPa reference. Share/within-region decomposition is arithmetic, affected by sampled pressure/altitude/within-sector routes; it is not attribution.

Daily vs six-hour sensitivity is evaluated for 1961, 1988, 1999, 2014, 2025, for matching Jan31–Dec31 nominal noon arrivals. The same region agreement at 5/7/14/30 days is only ~60/50/31/21%, median endpoint separation ~599/1033/2842/4967 km lower arrival. Daily averaging gives around 2.2–2.8°C warm bias over these validation years. Five days is the primary diagnostic, seven days sensitivity, 14–30 days exploratory; not error against actual measured paths, and five years do not establish stable biases.

Blind multivariate origin CUSUM chooses a maximum even with no true step; 1999 common permutations of 13 five-year blocks and a maximum over 80 settings within each metric adjust date/setting search but assume exchangeable blocks, do not detrend or correct between all metrics. No physical causal inference from single or correlated tests.

For the exact assumptions, region definitions, metrics, and implementation details, consult each stage README. The retained original scientific scripts, full source archive hashes, source data manifest and result hashes support checking the precise computations.
