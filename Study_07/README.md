# Study 07 | Category recurrence
Private exploratory research. Python 3.12. Run in order.

    python -m pip install -r requirements.txt
    python analysis.py > run.txt
    python verify.py
    python report.py

The script downloads esm.csv from https://osf.io/download/gnxw7/ and checks SHA-256. If necessary place the original file in the working directory. Project https://osf.io/bhq3p/ and codebook https://osf.io/download/csfwg/ . Raw surveys and identifiers are excluded. Narrative is for the verified snapshot only.

Rates are fractions. lags.csv uses all matched events, complete days with named first prompt, or study endpoints only. Matching availability varies by lag. middle.csv uses eligible triples with named origin and defined middle state. Paired estimate subtracts the same student's mean switch outcome for the same initial set. checks.csv compares intervening absences against unrestricted and absence-matched references. On common support let C be other-day conditional overlap given study, R unconditional reference, S endpoint study status and Y overlap. Category contribution is Y minus S times C. Study contribution is S times C minus R.

forecast.csv reports log loss and pooled ROC AUC. Personal frequencies use earlier valid days with one positive and one negative pseudocount. Flags use the first six DS02 fields. DS03 duration uses one-hot levels. Gap forecasts include all triples with non-study in the middle. thresholds.csv uses the extended model. transfer.csv checks a selective rule with student-disjoint training and later-block evaluation. Past records can inform that person's frequency features. Intervals condition on predictions. Secondary checks reuse the test block. See protocol.md for timing of decisions.
