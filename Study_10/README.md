# Study 10 | On the quarter hour
Private, exploratory project. The scripts reproduce Study 10. Historical summaries on page 6 refer to Studies 08 and 09, whose archives contain their own reproduction scripts. No individual data are included. Use Python 3.12 from a fresh folder with network access.

    python -m pip install -r requirements.txt
    python analyse.py > run.txt
    python verify.py
    python report.py

The scripts download public source files on first use and validate SHA-256 checksums. URLs are in analyse.py and core.py. For manual download use the names in sources.sha256 and the ATUS Activity and Respondent multi-year 2003-25 archives as act.zip and resp.zip. No post-download uploads are needed. Report narrative is specific to this snapshot.

## Output map
- ratios.csv contains proportions, count ratios and 95% intervals. The local metric compares centre minutes with the mean at ±1 and ±2. Five uses ±5 and ±10. Before divides counts in the preceding five minutes by counts in minutes 0 through 4. Odd denotes minutes 15 and 45. All comparisons wrap within the pooled minute-of-hour distribution. For start and end comparisons we group by ride start date. Because these are pooled windows, they need not describe a particular appointment or time of day.
- profiles.csv gives fractions by minute of hour. paired.csv gives end minus start ratios and intervals with paired daily influence contributions. These are exploratory and do not incorporate a multiplicity correction.
- elapsed.csv gives first return counts and weighted proportions among eligible original category exits, conditional on 180 minutes away. Lags range from 181 to 240. On and off classify original end times relative to a quarter hour. Off5 is the subgroup ending outside all five-minute marks. lags.csv compares minute 240 with averages of indicated earlier minutes.
- plan.md is a private analysis note. Bicycle travel in ATUS uses TEWHERE 17 and tier 18. The diary cycling subset, off5 comparison and alternate lag baselines are exploratory additions. Cluster intervals are descriptive. They do not use the full BLS survey design.
