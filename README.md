# Hidden Laws of Human Behaviour

**Predicting departures from routine** · Karthik Pillai · Independent preprint · December 2026

[Read the reviewed paper](Human_Behaviour_Reviewed.pdf) · [Compare the rerun](rerun/comparison.csv) · [Inspect the model scores](Studies_13-15/scores.csv)

Can a model predict when someone will break a routine? A model can rank check-ins across a population reasonably well while struggling to distinguish two nearby moments in the same person's life.

## What the models found

The boosted model trained on earlier New York check-ins predicted whether the next recorded venue was absent from the previous 20 check-ins.

| Test cohort | Forecasts | Pooled ROC AUC |
|---|---:|---:|
| New York | 55,288 | 0.717 |
| Tokyo | 188,763 | 0.719 |
| Gowalla sample | 417,980 | 0.779 |

Across these 662,031 forecasts, pooled performance combines differences between people with changes within each person. Among people with at least 100 test forecasts, the mean within-person AUC was only 0.509–0.543 for pairs up to 40 check-ins apart. It rose to 0.571–0.635 for more distant pairs. See the [paired analysis](Studies_13-15/spacing.csv). A recorded departure need not reflect a deliberate decision.

## Reproduce the analysis

The study directories contain the original scripts, protocols, aggregate tables and instructions. Studies 01–04 examine US time diaries, 05–07 use repeated student surveys, and 08–12 examine return timing and measurement, including bike trip records. Studies 13–15 share a check-in analysis. Some cohorts overlap. Their sample sizes cannot be added.

Use Python 3.12 in a virtual environment. From the repository root, check the saved tables with the following commands.

```sh
python -m pip install -r Studies_13-15/requirements.txt
for study in Study_* Studies_13-15; do
  (cd "$study" && python verify.py) || exit 1
done
```

For a full fit, use a fresh copy and follow each directory's README and Study 01's METHODS.md. The final three studies run as follows.

```sh
cd Studies_13-15
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python study.py && python audit.py && python verify.py
```

The [rerun](rerun/README.txt) reproduced 68 output tables byte for byte. Six historical comparisons are separate inputs. The rerun tables are stored once in their study directories. Public source downloads are subject to the original providers' terms. No individual records are distributed.

## Scope and contributions

This exploratory preprint has not been peer reviewed. Karthik Pillai directed the research and reviewed the manuscript. AI assisted with literature searches, programming, statistical analysis and drafting. The original report generators retain historical working-paper wording. Use the reviewed PDF linked above for the current contributions statement.
