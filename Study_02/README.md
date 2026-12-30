# Hidden Laws of Human Behaviour | Development study 02
Private working analysis, 28 December 2026. AI-assisted code and text. No original diary records included.

## Reproduction
Run from this directory using Python 3.12 on Linux with sufficient RAM (8 GB recommended). Install dependencies in a clean environment.

    python -m pip install -r requirements.txt
    OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 python test_history.py
    python matched.py
    python verify.py
    python make_report.py

If automated downloading is unavailable, save unmodified Activity and Respondent archives from https://www.bls.gov/tus/data/datafiles-0325.htm as act.zip and resp.zip in this folder. Both scripts check the original SHA-256 hashes. The files include years beyond 2019. The scripts restrict respondents to 2003-2019 before building features. Never use 2021-25 to tune the model. The report has snapshot-specific text, so check the numerical summaries before reusing it with a changed data release.

## Reading the files
design.md records the intended modelling contrast before the runs. Matched comparisons were added during exploration. scores.csv is the forecast benchmark, checks.csv the paired sensitivity analysis, matched.csv the initial unweighted order reversal results and travel.csv the follow-up weighted and unweighted subgroup estimates. Log files preserve outputs. All decimal accuracy, share and matched contrast columns use proportions. Low and high in checks.csv are bootstrap percentile endpoints. In travel.csv they are conditional normal-approximation endpoints.

## Implementation
Each eligible episode supplies 16 candidate rows. Use all alternatives other than the current category because identical adjacent runs were merged. Train 80 histogram boosting iterations with 23 leaves, minimum 90 samples per leaf, L2 2, learning rate 0.12 and seed 19. The choice set has one positive. Normalise the 16 predicted binary probabilities to sum to one. All three models have the same sample and hyperparameters. The coarse probability table uses prior strength 50 at each stage, beginning at a uniform distribution, then pooled frequencies, hour by weekend, current class and duration. Duration cutoffs in minutes are 5, 15, 30, 60, 120 with right endpoints included. The earlier table is an input to each model. TUFNWGTP is normalised by the training mean for fitting. Unweighted equal-diary gain averages within diary before averaging across people.

For each match, call the two distinct earlier categories A and B. Match A-B-C and B-A-C with identical unordered pair, equal pair counts before C (same count across both orders), identical C, end hour, weekend indicator and duration bin of C. Require A, B and C to differ and be classifiable, and a classifiable outcome D. All three can include travel unless otherwise specified. Unclassified activity before the triple consumes time and position. The matched method controls the counts of the two alternatives, not the whole prefix. Unlike the matched analysis, the forecasting tie check only requires another allowed class with the same count as the previous class.

Within each order, take the mean of I(D=more recent) minus I(D=older). Average the two order means equally. Combine strata by the harmonic mean of the two order masses. An order mass is the sum of survey weights or the number of observations. Matched uncertainty holds the observed overlap weights and groups fixed, sums weighted residual contributions within diary, then uses the square root of the sum of squared diary contributions. Sparse cells (particularly singletons) can understate this uncertainty. These are diagnostic intervals. Time halves are rematched separately. Full-period results cannot be reconstructed by simply averaging their effects. Subgroup searches are exploratory and no multiple-testing corrections were applied.

## Before independent testing
Lock outcome, smoothing, sampling, travel definitions, pooled versus per-diary estimands, and design-based uncertainty. Require a positive weighted reduction in log loss on unseen years for the main claim. For the travel contrast require that the recent-minus-older difference is greater in the travel-pair subset than in the non-travel subset. Examine sample overlap, alternative coding, diary design and dependence. Keep 2020 separate. Validate on another survey before making cross-country claims.
