# Human behaviour | Study 03
Private development work, 28 December 2026. Run from this directory with Python 3.12 on Linux (8 GB RAM recommended). Scripts use anonymous survey identifiers only for within-diary processing. No source microdata are bundled.

    python -m pip install -r requirements.txt
    OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 python study.py
    python routes.py
    python verify.py
    python paper.py

If direct download is blocked, obtain the original 2003–2025 ATUS multi-year Activity and Respondent archives at https://www.bls.gov/tus/data/datafiles-0325.htm and name them act.zip and resp.zip. The scripts verify the original SHA-256 hashes. Later releases may differ. Restriction to 2003–2019 occurs before calculating histories. Report prose is tied to this data release. The algorithms and validation set are exploratory, and the two scripts may take several minutes. The survey contains repeated cross-sections, not a long individual panel.

## Files
- design.md records the planned model comparison. The travel decomposition and common-sample analysis were added during exploration.
- benchmark.csv contains the earlier study's scores and serves as an independent rerun check. models.csv gives six forecast results. places 0, 1, 2 means no setting, current setting or both current and earlier settings. order means that the previous broad category and a candidate-match flag were included.
- contrasts.csv gives reductions in weighted log loss, in bits. order0, order1, order2 compare models without and with the preceding category at each setting level. attenuation equals order0 minus order2. attenuation_share divides it by order0. location_after_order is the gain from adding both settings when order is already available. return2 replaces only the probability of returning to the previous category with that of the richer model, rescaling all alternative probabilities in their original ratios. return_share divides this gain by order2. Ratios involving near-zero denominators should not be interpreted. equal_diary averages within each diary and then across diaries, with no survey reweighting.
- routes.csv holds signed matched differences, recent minus older. Multiply diff by 100 for percentage points. The label home throughout means the last episodes of the three preceding runs were coded home or yard. The next activity need not be at home. support.csv repeats the comparison on identical retained cases, allowing different overlap weights. Intervals in these two files are conditional normal approximations only.
- log.txt and route_log.txt capture run outputs. All tables are aggregate.

## Implementation
Use TUACTIVITY_N for order. Merge adjacent runs of each broad activity within diary. Keep final TEWHERE value in the run. Treat codes 1–21 and 30–32 as known. Map other values, including 89 and 99, to zero. Fixed places exclude modes 12–21 and the travel activity. A type match need not imply identical street addresses. TEWHERE for the preceding run may reveal that it was travel. Differences between the columns are predictive, not causal. Only tier 18 is used for travel. No destination, purpose, next episode setting, subsequent duration, or diary total enters predictors.

Pre-2013 conditional tables use 50 parent pseudo-counts at each level. Weekends are Saturday and Sunday. Duration cutoffs are 5, 15, 30, 60 and 120 minutes, right endpoint included. Subsequent models use 100,000 training events selected without replacement (seed 87), each expanded into 16 candidate rows. Candidate scores are binary probabilities normalised across candidates. For each model use 80 histogram boosting iterations, learning rate .12, max 23 leaves, minimum 90 samples per leaf, L2 penalty 2, no early stopping, seed 19. TUFNWGTP is normalised to mean 1 in training. Paired bootstrap intervals are percentiles from 1,000 resamples of validation diaries, seed 125, conditional on trained models. The survey sampling design and model uncertainty are not represented.

Matches use two earlier alternatives of equal frequency and a third distinct current activity. Earlier categories are ordered by recency. Require both orders within group. Average the two order means equally, then combine groups with weights proportional to the harmonic mean of their two survey-weight masses. Conditional standard errors use the square root of the sum of squared diary-level weighted residual contributions with group weights held fixed. Sparse groups can understate uncertainty. The setting comparison on common support means the same observations enter both contrasts, but their relative weights and groupings can change.
