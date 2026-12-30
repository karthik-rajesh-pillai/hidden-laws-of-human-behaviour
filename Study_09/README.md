# Study 09 | The timing of return
Private reproducibility package. No individual records included. Use Python 3.12 in a new folder, preferably with at least 12 GB RAM. Run sequentially.

    python -m pip install -r requirements.txt
    export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1
    python analyse.py >run.txt
    python design.py >design.txt
    python timing.py >timing.txt
    python predict.py >pred.txt
    python verify.py
    python report.py

The scripts retrieve the 2003-25 BLS archives and validate SHA-256 checksums. If downloads are blocked use https://www.bls.gov/tus/data/datafiles-0325.htm and place the original Activity, Respondent and Replicate Weights ZIPs here as act.zip, resp.zip and wgts.zip. The narrative is for this snapshot. The protocol digest detects edits but is not a public timestamp. The reserved sample has now been examined.

## Analysis map
- core.py selects 2021-25. pooled.py uses 2003-19 and 2021-25. Both validate diary length, remove zero durations, merge adjacent equal tier-one codes and restrict to complete classified windows. Both compare weighted averages on common support. Historical.csv (lowercase historical.csv) is an aggregate benchmark from Study 08.
- primary.csv gives differences in fractions, high count minus low, with 95% and 90% diary intervals. Each sequence contributes the signed within-cell residual times its survey weight share in its arm and the normalized harmonic cell mass. The standard error is the root sum of squares after aggregating contributions by diary. This holds cell weights fixed. Sparse cells can understate uncertainty.
- design.csv uses the BLS 160-weight variance calculation, recomputing overlap masses. Common uses four groups. Change means new minus old. The survey uncertainty check supplements the frozen rule.
- sensitivity.csv uses label equal for unit event weights, raw for no matching, min for minimum observations per group per cell, exclude for dropping the stated origin or current category code, age for 4+ versus 2-3 with current duration in 15-minute bins. Count tests use one versus each exact count. Moves compares groups within observed future switch counts, not a predictor.
- timing.csv varies landmark and endpoint. exact60 counts only returns in the last minute. oldtiming.csv repeats 59 and 60 minutes on historical diaries. opportunities.csv describes conditional routes. In contributions.csv the weight column sums to two because each arm sums to one. Signed category contributions sum to the matched gap.
- prediction.csv has paired log-loss gains relative to the duration model, using survey-weighted evaluation and diary influence intervals conditional on fitted models. Multiclass loss uses natural logs. Brier is binary for any return. No 2021-25 labels used for fitting. Designs were explored after seeing holdout results.
