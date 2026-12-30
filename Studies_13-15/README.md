# Hidden Laws of Human Behaviour | Studies 13-15
Private exploratory research draft prepared for Karthik Pillai, 29 December 2026. AI assistance was used to write code, analyse results and draft the manuscript. The protocol is internal. Its hash checks file integrity and does not constitute external preregistration.

## Reproduce
Use Python 3.12 and run in the directory with this file. Installing requirements once suffices for these scripts. Saved aggregates let you run verify.py and thesis.py without downloading any records.

    python -m pip install -r requirements.txt
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python study.py > run.txt
    python audit.py > audit.txt
    python verify.py
    python thesis.py

On PowerShell set the environment variables separately. The two analysis scripts download three public archives on first use, verify their SHA-256 hashes and work locally. If a scripted download fails, use the exact public links in study.py and the filenames in sources.sha256. Do not redistribute the source archives or publish user histories. No person-level records are in this package. Both scripts can take several minutes. Run them sequentially. The narrative is tied to the archived data snapshot and should be revised if inputs change.

## Methods and outputs
study.py covers the three studies. It filters simultaneous user timestamps, checks direct entropy against the rolling calculation, constructs event histories and compares fixed NYC fits. Windows 10, 20 and 40 require 40, 40 and 80 total events including the current one. Events spanning the UTC train/test cutoff are omitted from scoring. Test histories update as outcomes arrive. No transfer model is refitted on destination data. The heldNYC comparison uses a different model and a subset of the NYC evaluation events. Do not add those observations to the total.

- scores.csv contains binary log loss in nats, Brier score, pooled AUC, unweighted average of user AUCs for people with both outcomes, and paired gain relative to history. High gain is good. Equal_gain weights user means equally. Constant predictions use the training proportion.
- contrasts.csv reports baseline loss minus model loss, grouped by window and cohort. Coefficients.csv (filename coefficients.csv) contains unstandardised logistic parameters at 20 events. Calibration.csv (filename calibration.csv) reports 0.1-wide bins numbered 0 through 9. Groups.csv (filename groups.csv) uses the current observed gap and prior history. A long pause means at least one day since the preceding check-in.
- audit.py covers post hoc comparisons. The personal rate uses all observed outside labels up to the forecast origin with 5 positive and 5 negative initial counts. Fixed holds the first test rate for each person. The extended tree includes current personal rate and recent minus lifetime frequency. benchmark.csv compares these with the initial models.
- within.csv uses half credit for ties and requires both outcome classes. Minimum is the required number of test forecasts. Near and far mean at most 40 versus more than 40 event indices apart. Paired differences in spacing.csv keep users with both eligible pair types and at least 100 forecasts. Pair-weighted and equal-user estimates target different averages. The spacing audit is retrospective.
- null.csv contains independent Bernoulli diagnostics at each user's initial test rate, 20 warm-up outcomes and the observed sequence lengths. iid_demo is the first simulation for that cohort. No causal conclusions follow from this control.
- thesis.py generates the complete PDF. References and earlier chapter values are frozen summaries checked against the earlier study reports and aggregate outputs, included in the same archive. The source studies were conducted sequentially and earlier research plans are superseded by later tests.
