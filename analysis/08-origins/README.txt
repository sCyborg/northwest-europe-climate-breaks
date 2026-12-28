AIR ORIGINS   |   European station experiment, 1961–2025

Open Origins.html locally in a modern browser. Choose a station, season, release
level, travel time and comparison year. The orange line marks the selected year.
The algorithm chooses the green dates before any comparison with that year.
The tables describe decade means. For 1988, for example, they compare 1978–87
with 1988–97. All files use degrees Celsius for air temperatures, kelvins for
potential temperature, hPa for pressure and fractions for shares unless labelled.

DATA AND METHOD

Station data are the same KNMI and NOAA GHCN-M monthly inputs used in the
preceding maritime analysis. The 162 sites have equal weight in the Europe
sample. NL contains eight stations. Europe includes NL and is not an area mean.
Near and far in the CSV files split at 500 km from the North Sea.
https://www.knmi.nl/nederland-nu/klimatologie/daggegevens
https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-monthly

NOAA PSL NCEP–NCAR Reanalysis 1, 2.5 degree global grid
https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html
https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/
https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/
Daily mean u, v, omega, air temperature and surface pressure. Twelve pressure
levels from 1000 to 100 hPa. Each day from December 1960 through December 2025
has one nominal noon release per site at each of 92.5 and 85 percent of gridded
surface pressure (labels 925 and 850). The pressure follows the model terrain.
The daily fields are treated as centred at noon. December belongs to next
year's DJF. Annual is Jan–Dec. Months weighted by days, years weighted equally.

trace.c computes backward motion on a sphere with a three-hour midpoint step,
integrating pressure with omega and interpolating in lon, lat, pressure and time.
Bounds are 100 hPa and the lesser of 1000 hPa and local surface pressure minus 5.
ground_fraction and top_fraction count bounded end steps, low_fraction counts
steps within 100 hPa of the model surface. Interpolation near mountains can
use extrapolated reanalysis values. Endpoints represent sampled air aloft.
They do not identify the last surface contact, moisture origin or heat source.
There is no turbulent dispersion model. Diurnal variability and fast systems
are poorly resolved. Changes in assimilated observations can affect the record.

validation.csv compares matching Jan 31–Dec 31 arrivals in 1961, 1988, 1999,
2014 and 2025 against six-hourly fields at 12 UTC releases with the same step.
The check changes both wind and temperature sampling. It measures sensitivity,
not error against truth. Bias is daily minus six-hourly temperature. Treat
14 and 30 days as sensitivity experiments. Individual trajectories are uncertain
even at five days. The checks cannot establish whether biases were stable.

REGIONS

The first match wins. Bounds in degrees east, north, lower inclusive and upper
exclusive. Natural Earth land/water and North Sea mask from the previous work,
plus Greenland from Natural Earth countries (https://www.naturalearthdata.com/).
Arctic north of or at 66.5 N plus Greenland
North Sea mask
Scandinavia/Baltic 4..32,55..66.5
Eastern European land 19..45,45..66.5
Mediterranean/southern Europe -10..40,30..45
Labrador Sea/western Atlantic water -80..-35,40..66.5
Subtropical Atlantic/Azores water -80..-10,20..40
Northeastern Atlantic water -35..-5,40..66.5
Western/central Europe -12..19,45..66.5
North American land -170..-50,20..66.5
Other Eurasian land 32..180,25..66.5
Remaining endpoints in Other. These are operational sectors, with some
neighbouring areas included. Labrador land is grouped with North America.

WHAT THE TERMS MEAN

Source temperature = interpolated 1961–90 climatology at the endpoint's
location, time of year and pressure + source anomaly. The normal varies with
the routes and heights sampled. The anomaly also includes weather selection.
Temperature change en route = arrival aloft minus source. Its dry component
is T_source in K times ((p_arrival/p_source)^0.2854 - 1). The remainder
includes radiation, mixing, latent heat effects and reconstruction errors.
Potential temperature uses 1000 hPa reference pressure. No direct surface
flux is measured. Station observations are separate from the aloft identity.

mix.csv and source_regions.csv pool daily station endpoints within each decade.
They separate changes due to region shares (share difference times midpoint
temperature) and within-region temperatures (temperature difference times
midpoint share). Missing categories use the one available mean on both sides.
Total variation is half the sum of absolute share differences. Within-region
changes can also reflect altitude and shifts inside sectors. Day pooling may
differ slightly from the decade differences based on equal-year averages.
fixed_history.csv and fixed_breaks.csv provide a different check at 850 hPa,
cosine-weighted over fixed grid centres where surface pressure exceeded 850 hPa
every day of 1960–2025. High terrain, including much of Greenland, is excluded.
Those series use calendar seasons independent of the dates of sampled endpoints.

BLIND SEARCH

station_breaks.csv and regional_breaks.csv give first years of new mean levels,
using exact dynamic programming, 10-year minimum, 1–6 segments, minimizing
65 log(RSS/65) + (2k-1) log(65). Blank means no selected change. Gradual
trends can produce apparent steps. All 810 station observation scans are checked
against the previous results. overlap.csv counts exact year matches. Nearby
stations share weather and grid cells and cannot be treated as independent.
origin_peak always gives the strongest single split of the 12 shares jointly.
search_tests.csv tests this split and separate temperature diagnostics by
maximizing the scaled squared cumulative deviation over all admissible dates.
p_dates uses 1999 common permutations of 13 five-year blocks. p_family compares
the maximum score scaled by its permutation mean across 80 combinations of
season, lag, group and level within each metric. This assumes exchangeable
blocks, does not remove trends and does not adjust between different metrics.
A low value is evidence of time structure, not proof of an abrupt causal event.
The three selected dates are used for descriptive comparisons after scanning.

REPRODUCTION

Python with numpy, pyshp, shapely 2, matplotlib, netCDF4. Run from extracted
folder. Monthly caches stats/ and mix/ allow offline reproduction. Run in order
python analyze.py
python mixture.py
python fixed.py
python report.py
python explorer.py
python -c "from maps import *; render(np.load('density.npy'),np.full(4,8*sum(days[1:])))"
Season NPZ files contain values[year,level,station,lag,metric] in analyze.names
order and observed[year,station]. The interactive file rounds series to 0.01,
pressure to 0.1. All station names are in stations.csv, coordinates in geo.csv.

For a fresh full run in a separate folder copy the Python and C files, template,
stations.csv, geo.csv, temperatures.csv, features.csv, mask.npy and the Natural
Earth ZIP. On Windows with clang, curl.exe and sufficient disk and memory run
python fetch.py
python sixcheck.py
clang -O3 -shared trace.c -o trace.dll
python verify.py
python process.py wait
python resolution.py
python aggregate.py
python maps.py
Then run the offline steps above. Confirm all 355 NetCDF files arrived before
starting the solver. Annual raw fields and individual endpoints remain in the
working directory outside the portable archive. A daily endpoint array has
axes day, level, station, field. First two fields are arrival pressure and K,
then four sets of longitude, latitude, pressure, K, ground, top and low fractions.
python trend.py
trend_check.csv compares the level models to a straight trend (negative
levels_minus_linear_BIC favours steps). A second blind scan fits a linear
trend plus one optional intercept shift. A blank step_added_to_trend means
no BIC improvement with two extra parameters for size and unknown date.
