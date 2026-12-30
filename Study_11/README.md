# Study 11 | Reporting method and temporal alignment
Private working analysis. Use Python 3.12 from a fresh directory.

    python -m pip install -r requirements.txt
    OPENBLAS_NUM_THREADS=1 python analyse.py > run.txt
    python verify.py
    python report.py

The script retrieves the 2003-2025 Activity and Respondent ZIP archives from BLS and checks SHA-256. If automated download fails, place act.zip and resp.zip in the working folder from https://www.bls.gov/tus/data/datafiles-0325.htm . No respondent data are bundled. The report is for this specific snapshot. UK GPS results are published summaries in table 8.17 of the cited report, not a raw-data reanalysis.

## Outputs
contrasts.csv uses fractions. Early is 2015-19 and recent is 2021-25. Duration and stop columns refer to TUDURSTOP entry methods. Clock and span indicate endpoints or elapsed minutes divisible by 15. Raw uses no balancing. Diary matches respondent. Same matches respondent and tier-one category. SameBand adds 30-minute duration bands. Travel matches within diary for category 18. Context uses minute of hour, hour, activity and duration band. Aligned is the on-quarter arithmetic check. Annual and off5 rows use the same diary and category. All differences are stop minus duration. Delta-method residuals include derivatives of harmonic mass, then are summed by diary. Full survey design is omitted.

chains.csv traces raw entries between the end of a merged category spell and its first recurrence. Counts unweighted, shares weighted. Single and multiple refer to raw records, even if some consecutive rows have the same broad code. Off5 excludes exit times divisible by five. Off excludes minutes divisible by 15. decomposition.csv compares occurrence at lag 240 with mean occurrence at lags 195/210/225 or 230/235. Denominator fixed within each exit group. Standard errors aggregate influence contributions within a diary. Both baselines are post hoc. No individual is linked to an external log.
