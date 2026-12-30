# Hidden Laws of Human Behaviour | Data feasibility audit 01

Use Python 3 with pandas installed. Run python audit.py from this directory. For offline use, save the original Activity and Respondent ZIP archives as act.zip and resp.zip beforehand. The script otherwise attempts to download them. Compare the printed SHA-256 digests with results.txt. The bundle contains no individual diary records.

## Data and unit of analysis

U.S. Bureau of Labor Statistics, American Time Use Survey, 2003–2025 multi-year files, accessed 28 December 2026.
https://www.bls.gov/tus/data/datafiles-0325.htm
https://www.bls.gov/tus/datafiles/atusact-0325.zip
https://www.bls.gov/tus/datafiles/atusresp-0325.zip

TUCASEID identifies the diary. TUACTIVITY_N identifies episodes within a diary. TUACTDUR24 counts minutes inside the diary window. TRTIER1P gives the broad activity code. TUYEAR gives the survey year. survey_years.csv contains unweighted sample counts, not population trends. No empty cells in these selected fields does not imply every code has a substantive meaning. Review the coding lexicon, including category 50, before modelling. A duration sum of 1,440 confirms the total, not the absence of overlap, gaps or reporting errors.

## Proposed test, no models fitted

At the end of an activity, predict the next broad activity category. Compare a model using time and day type alone with one also using prior activity history. Score on whole unseen diaries. Exclude the final episode as a prediction origin. Evaluate whether any advantage survives collapsing consecutive identical broad categories, removing transitions through travel and controlling for diary length. Avoid full-day totals or other information from the future. Use survey weights for population estimates and report weighted and unweighted outcomes separately.

Develop on 2003–2015. Validate on 2016–2019. Reserve 2021–2025 for a final test after locking decisions. Analyse 2020 separately because of the collection interruption documented at https://www.bls.gov/tus/database.htm . Compare log loss and cluster uncertainty by diary. Check survey-design variance methods before population inference. Confirm common activity coding and external permissions before international comparisons. A repeated cross-section cannot identify individual longitudinal changes or establish a universal law.
