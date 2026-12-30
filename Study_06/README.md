# Study 06 | What survives a study break?
Private exploratory study. Use Python 3.12 in a fresh directory.

    python -m pip install -r requirements.txt
    python analyse.py > run.txt
    python verify.py
    python report.py

The first script downloads esm.csv from https://osf.io/download/gnxw7/ if absent and verifies the pinned SHA-256. If automated download fails, place the original file there manually. See https://osf.io/bhq3p/ and https://osf.io/download/csfwg/ for project and codebook. Do not distribute individual responses. The narrative and checks are for this frozen snapshot.

## Reading effects.csv
Rates, contrasts and bounds are fractions. Hours are median prompt separations. SS means adjacent study, SSS three intervals with study, SNS a non-study interval between study reports. A switch is a subset of SSS where the named middle set excludes all origin labels. Composite rows are paired bootstrap contrasts in the direction shown. Each event uses other days of its student at the same endpoint slot. For equal weighting average within students first. For shared restrict to students with both matched triples, retaining event weights. Wave rows subset focal events only. Jaccard measures similarity. In vsSwitch rows the reference is the actual switch outcome averaged within the specified matching keys. No IDs appear in the outputs.

The design note precedes the matched calculation but follows Study 05. Split by wave, middle overlap decomposition, switch comparisons and middle-matched controls are post hoc. fixed uses the same focal rows as check_middle with ordinary donor pools. exact requires a matching named middle set. Comparison days need no starting state. These controls change the scientific question and cannot identify a causal effect.

Search topics included STECCO task resumption and study task switching, interruption recall and resumption meta-analysis, backward inhibition n-2 repetition, and planning intrusive thoughts. Searches were targeted, not systematic. The paper cites the literature used. No claim of priority.
