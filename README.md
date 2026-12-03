# Religion in Czechia, 2036
Status: draft, not a completed empirical analysis. No original microdata were available during preparation.
Obtain the official harmonised IVS file using https://www.gesis.org/en/european-values-study/data-and-documentation/integrated-values-surveys-ivs-1981-2022 and the official merge syntax. Verify variable names and value labels against the dictionary (especially F024, F028, F050, S002VS and S017); adjust code if needed. Do not publish microdata.
Install: `pip install pandas numpy scipy matplotlib pyreadstat`.
Run: `python analysis.py path/to/IVS.sav` (CSV or Stata also supported).
The script calculates weighted percentages by survey year, wave, and birth cohort. Monthly or more frequent attendance is the proposed practice threshold, subject to codebook verification. Forecasts use a linear time trend with a 95% prediction interval, bounded to 0–100%; these are model-based ranges, not guaranteed bounds. Surveys in the same year receive equal weight in the time trend. The latest survey year is held out for back-testing. Small cohorts and possible overlapping surveys require inspection. The code does not separate age, period and cohort effects and does not use cohort composition directly in the forecast.
After running, inspect all outputs, insert actual results into scenario.md, and complete AI_log.md with exact prompts and actual actions. Add MY_FORECAST.md as the final commit after reviewing the results.
Sources: EVS Trend File 1981–2017 v3.0.0, DOI 10.4232/1.14021; WVS Trend File 1981–2022 v4.1.0, DOI 10.14281/18241.27.

## Current deliverables
The scenario is complete as a qualitative narrative; scenario_ranges.csv records its illustrative assumptions separately from empirical output. The script writes actual results only when supplied with valid data. No observed wave percentages, cohort percentages or backcast errors are claimed. See SUBMISSION.md for the submission sequence and email. The personal forecast is supplied separately for the final commit.
