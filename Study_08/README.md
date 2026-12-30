# Study 08 | One activity or seven?
Private exploratory analysis. No individual records are included. Use Python 3.12 with about 8 GB of available memory. In a fresh directory run

    python -m pip install -r requirements.txt
    python analysis.py >run.txt
    python verify.py
    python report.py

If automatic download fails, obtain the 2003-2025 Activity and Respondent ZIPs from https://www.bls.gov/tus/data/datafiles-0325.htm and name them act.zip and resp.zip. The script checks SHA-256 hashes and filters by respondent year through 2019 before constructing sequences. The paper is specific to this data snapshot. Do not overwrite a different release. The remaining years are reserved.

## Output guide
All estimates are fractions. Multiply by 100 for percentages or percentage-point differences. Analysis uses merged positive-duration primary tier-1 spells. TUACTDUR24 defines the 04:00 to 04:00 clock. Classification 50 is excluded throughout each observed window. Clock includes the exact start of a spell. The next-hour window is open on the left and closed on the right. The original category must be absent through the landmark. Event weighting uses TUFNWGTP scaled by a common constant. Repeated events within a diary are allowed.

counts.csv contains crude rates at 180 minutes, pooling 8 or more. effects.csv compares seven or more against one unless test is seven (exactly seven) or age (four or more against two or three, matched additionally on 15-minute current age). destination is restricted to switchers. origin rows follow numeric BLS codes. paths.csv splits recurrence on a common sample into first and later. Early covers 2003-15 and late covers 2016-19. noTravel and noPersonal remove those categories at the origin and landmark only. Reversal reads the same spell durations in opposite order and matches on hour bins measured from the opposite diary boundary. Its sample differs. It is a diagnostic only.

For each matched cell, use harmonic overlap mass proportional to low weight times high weight divided by their sum. The interval uses a normal approximation. Each event contributes its signed residual times its within-group cell weight fraction times normalized cell mass. Square the summed contributions of each diary and sum those squares for the variance. This treats weights and cells as fixed and omits complex survey variance. Do not report as BLS design-based intervals. The analysis plan is internal. The pathway split and reversal were exploratory additions. No claim of priority.
