# Study 12 | Recovering rounded trip times
Private simulation benchmark for measurement error in behavioural studies. It does not estimate actual reporting errors in survey data. Use Python 3.12 with at least 6 GB available memory in a new folder.

    python -m pip install -r requirements.txt
    OPENBLAS_NUM_THREADS=1 python model.py >run.txt
    python verify.py
    python report.py

The model downloads four public archives from the URLs in model.py and verifies sources.sha256. If necessary place the unmodified September and October 2024 Divvy and JC ZIPs under the short names listed in sources.sha256. Do not distribute the individual source records. The paper is tied to this snapshot.

September Divvy estimates eight priors using 0.5 per duration bin. October 1-10 estimates the grid mixture. Later dates and JC are evaluation only. The model only observes the simulated report, entry format, clock phase, bike type, membership and weekend. True whole minutes use half-up rounding of elapsed seconds. Seeds 121-123 generate calibration and two test simulations. Simulations reuse draws within system. In the ceiling and unseen-grid tests, reports with no compatible model value are assigned 120 minutes. The same-station risk table caps raw inputs above 120 at 120. Unknown station IDs are omitted for classification only. Gains are paired and positive favours the model.

metrics.csv gives minutes, probability fractions and detection quality. Missing recall means no altered reports. histograms.csv gives total variation and mass on multiples of 15. classification.csv reports natural-log losses. subgroups.csv describes performance by true duration, change status or simulated 15-minute report. extra.csv includes a prior-only benchmark and two exploratory challenges. In the duration-dependent test, rides up to 10 minutes have 80/20/0 percent probabilities on 1/5/15 minutes, other rides 20/30/50. mixture.csv reports the calibration fit. No post-hoc test replaces the plan in plan.md.
