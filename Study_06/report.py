from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_06.pdf',pagesize=(595,842))
c.setTitle('What survives a study break?')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  06',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     STECCO STUDY                                         '+str(i)+'   /   6',44,813,10,'Helvetica',teal)
    y=127
def para(s):
    global y
    for t in simpleSplit(s,'Times-Roman',12,502):
        line(t,44,y,12,'Times-Roman');y+=15
    y+=10
def sub(s):
    global y
    y+=7;line(s,44,y,14,'Helvetica-Bold',teal);y+=23
def table(rows,x):
    global y
    for j,row in enumerate(rows):
        c.setFillColor(ink if not j else ('#EDF4F2' if j%2 else '#F7F8F9'))
        c.rect(44,842-y-8,506,23,stroke=0,fill=1)
        for s,start in zip(row,x):line(s,start,y,10,'Helvetica-Bold' if not j else 'Helvetica',ink if j else '#ffffff')
        y+=23
    y+=13
def end():
    print(y);assert y<804;c.showPage()
df=pd.read_csv('effects.csv').set_index(['test','kind'])
def row(k,t='SNS'):return df.loc[(k,t)]
def fmt(x):return f'{100*x:+.1f}'
def ci(r):return f'{fmt(r.low)} to {fmt(r.high)}'
def results(items):
    rows=[['Comparison','Events','Observed','Reference','Excess','95% interval']]
    for name,k,t in items:
        r=row(k,t)
        rows.append([name,int(r.events),f'{100*r.observed:.1f}%',f'{100*r.reference:.1f}%',fmt(r.delta),ci(r)])
    table(rows,[50,176,228,296,369,426])
page(1,'What survives a study break?')
sub('Activity recurrence in the daily lives of university students')
para('Suppose a student reads in the morning, spends the next interval away from academic work, then studies again. How surprising is it if they read again? For a student who reads every afternoon, it tells us very little. The useful comparison is with that same student at the same survey slot on other days.')
sub('Abstract')
para('We analysed 11,562 daytime survey records from the STECCO project. Among 198 matched sequences from 132 students who reported studying again after a gap, the last report shared a study category with the first in 125 cases. The average other-day match rate was 51.3%. The observed rate of 63.1% exceeded it by 11.9 percentage points (95% student bootstrap interval 5.6 to 18.4).')
para('A second result illustrates why the comparison matters. Students appeared less likely than usual to return after switching to a different study category. When the comparison days also contained a preceding different category, the estimate changed sign. The data leave open whether a pause confers any advantage over switching.')
sub('Figure 1   /   How often did a category recur?')
for label,v,color in [('Other days',.5125029,ink),('After a gap',125/198,teal)]:
    line(label,44,y,11,'Helvetica-Bold')
    c.setFillColor(color);c.rect(155,842-y-4,335*v,16,stroke=0,fill=1)
    line(f'{100*v:.1f}%',164+335*v,y,11,'Helvetica-Bold',color);y+=30
para('Both bars start at zero. The reference averages each event’s comparison rate, so a student with many comparison days does not automatically dominate the estimate.')
sub('Scope')
para('The unit is a sequence of reports. A repeated category could involve a new book or assignment. We cannot tell whether work was unfinished, whether the student intended to return, or whether the person remembered a specific task.')
end()
page(2,'Three different kinds of return')
sub('1   /   Memory, intention and action')
para('The Zeigarnik question asks whether people remember unfinished tasks better. The Ovsiankina question asks whether they resume interrupted work. Ghibellini and Meier (2025) found stronger evidence for a general tendency to resume than for a general recall advantage. A diary of activities is closer to the behavioural question, although it cannot identify an interrupted goal.')
para('Planning complicates the picture. Masicampo and Baumeister (2011) found that making specific plans could reduce intrusive thoughts about unfulfilled goals. Someone who plans to return at 4 pm might think very little about the task until then. Observing that return would tell us little about earlier mental tension.')
sub('2   /   A competing task changes the comparison')
para('Mayr and Keele (2000) studied how switching tasks can inhibit a previous task set in controlled experiments. A student who changes from reading to assignments might keep working on assignments for hours. That alone could reduce the chance of observing reading again. A natural sequence cannot distinguish continuing the new task from inhibition of the old one.')
sub('3   /   What the present study adds')
para('The earlier project analysis counted 128 overlaps among 496 eligible sequences that began with study followed by a gap. A student who never returned in the final interval contributed a zero. Here we condition on studying again. That separates the choice of activity from the choice to study at all. We also drop the earlier requirement for motivation ratings.')
para('Our contribution is a comparison of two ways to estimate expected recurrence in the same diary. First we match the student and survey slot. Then we ask how much changes when we also match the preceding activity state. This second analysis arose after inspecting the first results.')
sub('Example')
para('A reading report followed by a non-study interval and then reading plus preparation counts as a match. If two of five other study reports at that slot included reading, the event contributes 1 minus 0.40, or +0.60, to the average difference.')
end()
page(3,'Data and statistical design')
sub('4   /   Sampling and eligibility')
para('The STECCO study followed university students in Germany across two seven-day blocks in 2021 (Neubauer and Schmiedek, 2024, STECCO, 2022). We used the original daytime file with five scheduled prompts per day. The separate evening survey is outside the analysis. Responses describe intervals since waking or the previous survey.')
table([['Sample','Records or sequences','Students'],['Daytime prompt file','11,562','321'],['Study, non-study, study with named origin','208','139'],['At least one comparable endpoint','198','132'],['Preceding non-study also matched','110','65']],[51,335,468])
para('We require complete, on-time reports with valid study status, consecutive slots within a student-day and increasing signal times. Both endpoints require complete activity flags. Categories are classes or labs, presentations, group work, assignments, reading and preparation or follow-up. Other alone cannot start a sequence and scores zero at the end.')
sub('5   /   Estimation')
para('Let A and B be the first and last sets of named activities. The score is one if they share at least one label and zero otherwise. We hold A fixed and replace B with each valid study report from the same person and final slot on a different day. The mean replacement score is that event’s reference. All eligible events receive equal weight in the main estimate.')
para('A reference can include later days. This is a descriptive comparison. It cannot be used as a real-time prediction. Matching a survey slot approximates time of day because prompts vary in clock time. No observation bridges a missing middle prompt.')
sub('6   /   Uncertainty')
para('We resampled students with replacement 5,000 times, retaining their full sets of events and comparison days. The same draws enter both sides of every contrast. We report percentile intervals. They account for repeated observations within students but cannot correct selection into study, missed surveys or common deadlines across students.')
end()
page(4,'How much does routine explain?')
sub('7   /   Recurrence across different intervals')
results([('Adjacent study','main','SS'),('Study in middle','main','SSS'),('Gap in middle','main','SNS')])
para('Excess and intervals are in percentage points. The median spacing between endpoint signals was 1.95 hours for adjacent reports, 4.03 hours with study in the middle and 3.88 hours with a gap. These are distances between prompts. Actual time spent away from work is unknown.')
para('Study in all three intervals produced higher raw overlap than a gap (70.2% versus 63.1%). Yet those sequences also had higher expected overlap. The difference in excess recurrence, study minus gap, was -2.4 points (95% interval -9.3 to +4.5). Restricting both groups to the 124 students represented in both gave -1.8 points (-9.2 to +5.6). Neither comparison establishes equivalence.')
sub('8   /   Does the gap result survive alternative definitions?')
results([(name,k,'SNS') for name,k in [('Same block','block'),('Same weekday','weekday'),('Same label count','count'),('Single origin label','single'),('Exclude classes','noLecture'),('Known start','known'),('Equal student weight','equal'),('First block events','wave1'),('Second block events','wave2')]])
para('Each row changes one condition. Known start requires the first prompt of the day or a valid prior report. The block-specific rows use comparison days from both blocks. They share participants and comparison data, so they are internal checks only.')
para('Giving partial credit for overlap also preserved the pattern. Mean Jaccard similarity, the number of shared labels divided by the number of distinct labels across both reports, was 0.442 after a gap versus 0.335 on comparison days.')
end()
page(5,'The switch result changes sign')
sub('9   /   Exploratory analysis after seeing the main estimates')
para('We separated sequences with study in the middle by whether the middle report shared any named activity with the first. A switch requires at least one named middle activity and no shared label. Of 1,339 matched triples with study throughout, 38 had no named middle category and were excluded from this split.')
results([('Shared in middle','retained','SSS'),('Switched','switched','SSS'),('Gap','main','SNS')])
para('Against ordinary study days, the gap exceeds the switch by 19.9 points (10.7 to 29.3) after subtracting the two reference rates. But a switch guarantees that the original category was absent in the middle. Ordinary comparison days have no such constraint.')
sub('10   /   Hold the events fixed and change the comparison days')
results([('Gap, ordinary','fixed','SNS'),('Gap, matched','check_middle','SNS'),('Switch, ordinary','fixed','switch'),('Switch, matched','check_middle','switch')])
para('For a gap, matched days require a preceding non-study report. For a switch, the preceding study report must have named activities disjoint from the focal starting set. The earlier origin itself need not appear on the comparison day. The stricter rule leaves 110 gap events and 170 switches.')
para('The switch overlap stays at 36.5%. Its reference falls from 41.6% to 29.2%, reversing the sign of the estimate. The gap-minus-switch contrast shrinks from +17.6 points (6.9 to 28.4) to +6.6 (-5.1 to 17.8). The latter range allows a modest switch advantage or a substantial gap advantage.')
sub('11   /   Direct comparison within students')
para('Only 45 gap events from 36 students had a switch event from the same student with identical starting labels. The raw paired difference was +15.9 points (-3.8 to 35.8). The small matched sample limits what we can infer. All switch analyses are exploratory, with no adjustment for multiple comparisons.')
end()
page(6,'What would settle the question?')
sub('12   /   A test that could disprove the interpretation')
para('Give participants several identifiable tasks. Randomly interrupt one before completion or let it finish. Then assign a time-matched rest or a competing task. Offer an unprompted choice among the original task and alternatives with comparable rewards. Record the first choice and time to return. Test recall separately after the choice so that the memory test cannot prompt a return.')
para('The key prediction is a larger rest-versus-switch difference for unfinished work than for completed work. Randomise planning instructions in a separate follow-up. Register the primary contrast, exclusions and a simulation-based sample size before collection. A precise near-zero interaction would weaken the unfinished-goal explanation.')
sub('13   /   Novelty and limits')
para('A targeted search covered Zeigarnik and Ovsiankina effects, task switching, backward inhibition, breaks and STECCO activity recurrence. We did not locate this precise matched comparison. This was a scoping search, and priority remains unverified. A daily timetable or deadline could generate the observed recurrence. This student sample cannot establish a universal behavioural law.')
sub('References')
refs=[
('Ghibellini, R. and Meier, B. (2025). Interruption, recall and resumption: a meta-analysis of the Zeigarnik and Ovsiankina effects. Humanities and Social Sciences Communications, 12.','doi.org/10.1057/s41599-025-05000-w'),
('Masicampo, E. J. and Baumeister, R. F. (2011). Consider it done! Plan making can eliminate the cognitive effects of unfulfilled goals. Journal of Personality and Social Psychology, 101, 667-683.','doi.org/10.1037/a0024192'),
('Mayr, U. and Keele, S. W. (2000). Changing internal constraints on action: the role of backward inhibition. Journal of Experimental Psychology: General, 129, 4-26.','pubmed.ncbi.nlm.nih.gov/10756484/'),
('Neubauer, A. B. and Schmiedek, F. (2024). Approaching academic adjustment on multiple time scales. Zeitschrift für Erziehungswissenschaft, 27, 147-168.','doi.org/10.1007/s11618-023-01182-8'),
('STECCO (2022). Experience sampling data and codebook, version 1.0. Open Science Framework. Data file gnxw7 and codebook csfwg.','osf.io/bhq3p/')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,9,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,298,853-y));y+=20
end()
c.save()
