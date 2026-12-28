Source: Royal Netherlands Meteorological Institute (KNMI), downloaded 28 December 2026.
https://cdn.knmi.nl/knmi/asc/klimatologie/onderzoeksgegevens/homogeen_260/tg_hom_mnd260.txt
https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/daggegevens/etmgeg_260.zip
Run python scan.py with numpy and matplotlib installed in the extracted directory.
Main data: 1901-2025, calendar day weights including leap days. Daily TG archive as cross-check.
The appended provisional 11.7 for 2026 is a separate sensitivity check only, on the headline scale.
BIC = n log(RSS/n) + p log(n), ignoring common constants. Each fitted coefficient and each searched date counts once. Lower is better. Step dates are first years of new segments. Hinge date is the meeting point of two continuous lines.
Simulation: generate 10,000 series per block size around the fitted continuous hinge using resampled residuals (individual years or circular five-year blocks). Refit the best two-step model and best continuous hinge each time. Report fraction whose BIC advantage for steps reaches the observed value. Exploratory comparison conditional on model families, not a probability that shifts are real.
