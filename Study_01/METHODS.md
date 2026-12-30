# Human behaviour research | Pilot 01
Private working materials, December 2026. The exploratory results are based on real diary microdata. Code, drafting and analysis were AI-assisted. No claims of peer review or original discovery.

## Reproduction
Python 3.12.16 on Linux. Use a clean directory with at least 4 GB free RAM (8 GB recommended). Install the packages and run from this directory.

    python -m pip install -r requirements.txt
    python experiment.py > reproduced.txt
    python verify.py
    python report.py

If the source refuses automated downloads, obtain the Activity and Respondent ZIPs from https://www.bls.gov/tus/data/datafiles-0325.htm and store as act.zip and resp.zip. Do not extract. The script checks SHA-256 digests before analysis. Raw survey files are excluded. No respondent IDs are written to results. The input files contain 2003-2025. Only through 2019 is used for modelling. The previous full-file audit checked row counts and diary completeness, not model outcomes. The working paper uses fixed narrative for this snapshot. Revisit narrative when changing any analysis.

## Evidence trail
initial_models.csv contains the original models before adding the diagnostic hybrid. models.csv includes the hybrid and negative control. The shuffled row has no accuracy calculation. effects.csv reports gain in bits with 1,000 paired diary resamples (seed 2026). returns.csv partitions by observed category match. parts.csv splits the log score into two predictive tasks. All weights are per-event with each event inheriting the interview weight. An equal-diary estimand remains to be tested. run.txt is the complete run log. verify.py compares the two runs and reconciles independent calculations. Models are descriptive conditional probability estimates.

## Guardrails for the next experiment
Do not use 2021-2025 for selection. Freeze a dated protocol with primary outcome, exclusions, event and diary weighting, independent replication population, uncertainty method and failure criteria first. The new candidate hypothesis is a positive log-loss gain with more than half attributable to the return decision. A non-positive total makes the fraction unsuitable. Report both component gains, including negative values. Confirm coverage using survey design weights and replicate weights before population inference. Investigate whether clock resolution, long activities, constraints of work or multiple episodes coded as one category explain the result. Compare against a direct two-stage predictor and a baseline controlling for diary position and earlier category frequencies. Check alternative smoothing strengths on development data only. Treat 2020 separately. Do not treat persons as repeatedly observed across years. Do not publish individual records.

## Scope of literature search
Targeted web search on 28 December 2026. Seed phrases included time use diaries higher order Markov, ATUS daily activity sequences duration, everyday patterns across social contexts, and return activity interruption. Emphasis on studies of sequences, time-of-day dependence and duration. This was a scoping pass without systematic screening. Novelty remains open. The next review should cover event history, task resumption, transport and time geography, including backward and forward citation searches.
