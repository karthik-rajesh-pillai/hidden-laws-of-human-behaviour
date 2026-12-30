from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_07.pdf',pagesize=(595,842))
c.setTitle('How long does a study pattern last?')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  07',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     STECCO STUDY                                         '+str(i)+'   /   5',44,813,10,'Helvetica',teal)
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
        c.rect(44,842-y-8,507,23,stroke=0,fill=1)
        for s,start in zip(row,x):line(s,start,y,10,'Helvetica-Bold' if not j else 'Helvetica',ink if j else '#ffffff')
        y+=23
    y+=13
def end():
    print(y);assert y<804;c.showPage()
l=pd.read_csv('lags.csv')
z=pd.read_csv('checks.csv')
def interval(r):return f'{100*r.lo:+.1f} to {100*r.hi:+.1f}'
page(1,'How long does a study pattern last?')
sub('Recurrence, competing activities and next-interval prediction')
para('A student reads in the morning and again in the evening. Did they return to reading after doing something else, or have they been reading throughout the day? Both count as recurrence. Only the first provides evidence of a return after an observed absence.')
sub('Abstract')
para('Using 11,562 daytime reports from 321 university students, we compared the repetition of six study categories against personal routines. At a median spacing of eight hours, the first and last reports shared an activity 8.9 percentage points more often than expected. This comparison allowed the activity to continue in between.')
para('When we required the original categories to disappear from every intervening report and matched that absence on comparison days, excess recurrence fell from 9.0 points after one intervening report to 0.5 after two. The estimated difference was 8.5 points (95% student bootstrap interval 3.7 to 13.3). This exploratory contrast compares different sets of eligible sequences.')
sub('Figure 1    /    Two definitions of recurrence')
for label,color in [('Any intervening activity',ink),('Original categories absent in between',teal)]:
    line(label,44 if color==ink else 240,y,10,'Helvetica-Bold',color)
y+=26
for tick in [-5,0,5,10,15,20,25,30]:
    xx=171+tick*11
    c.setStrokeColor('#B1C3CE' if tick==0 else '#E5EBEE');c.line(xx,842-y,xx,842-y-152)
    line(str(tick),xx-4,y+166,9)
for j in range(4):
    yy=y+17+j*38;line(f'Lag {j+1}',44,yy+4,10,'Helvetica-Bold')
    for k,h,color in [(0,l[l['sample']=='all'],ink),(12,z[z.type=='aligned'],teal)]:
        for r in h[h.lag==j+1].itertuples():
            val=r.excess if not k else r.estimate
            c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.5)
            c.line(171+1100*r.lo,842-yy-k,171+1100*r.hi,842-yy-k)
            c.circle(171+1100*val,842-yy-k,3.4,fill=1,stroke=0)
y+=190
para('Each lag is one survey step. Points show percentage points above the relevant other-day reference. Lines are 95% intervals. Lag 1 has no intervening report. The two series use different reference groups and cannot be subtracted to measure a causal effect.')
para('In 1,570 later-block forecasts, older history offered no overall gain beyond current activity and personal routine. The evidence supports short-term recurrence. It does not identify a fixed time when people forget or abandon a goal.')
end()
page(2,'Measuring a return')
sub('1   /   Research question and data')
para('Time-varying transition models use daily structure to describe behaviour (Wang and Osaragi, 2024). We ask what remains after accounting for a student’s usual pattern at a given survey slot. As Ghibellini and Meier (2025) distinguish recall from resumption, we avoid treating a repeated category as evidence of remembering a goal.')
para('The German STECCO project collected repeated student surveys in 2021 (Neubauer and Schmiedek, 2024, STECCO, 2022). We use its two seven-day measurement blocks, with up to five daytime prompts per day. A report describes an interval. Prompt spacing does not measure time spent on a task.')
sub('2   /   Matching')
para('Start with a report of classes or labs, presentations, group work, assignments, reading or preparation and follow-up. A later report scores one if it shares any of those original labels. No study and other-only endpoints score zero. We retain consecutive complete, on-time responses on the same day, ordered by prompt time, with valid status and complete study flags when studying.')
para('Hold the original set fixed and calculate its overlap with each valid report from that student at the endpoint slot on other days. Subtract the average comparison score from the observed score. Each matched sequence gets equal weight. The reference can include later days and is used only for description.')
table([['Lag','Median hours','Sequences','Observed','Routine','Excess','95% interval']]+[[r.lag,f'{r.hours:.2f}',int(r.n),f'{100*r.observed:.1f}%',f'{100*r.expected:.1f}%',f'{100*r.excess:+.1f}',interval(r)] for r in l.iloc[:4].itertuples()],[50,86,166,236,300,363,421])
para('Excess is in percentage points. The first drop was 11.8 points (9.9 to 13.7). Starting only at the first prompt on days with all five reports produced excesses of 28.5, 17.5, 10.4 and 8.9 points. This reduces changes in the composition of days across lags.')
sub('3   /   Uncertainty')
para('We resampled all 321 student identifiers with replacement 5,000 times, keeping each student’s sequences together. Intervals use the 2.5th and 97.5th percentiles. Contrasts use shared draws. Estimates are exploratory, with no correction for multiple comparisons.')
end()
page(3,'When the original activity disappears')
sub('4   /   The first possible return after an absence')
para('We next required every intervening report to exclude all original labels. A different form of study and a non-study interval both qualify. On other days we required valid reports at those intervening slots with the same exclusion. The comparison day need not start with the original task. This post hoc test asks whether the observed origin adds information after a run of absences.')
table([['Absent reports','Sequences','Students','Excess (points)','95% interval']]+[[r.lag-1,r.events,r.students,f'{100*r.estimate:+.1f}',interval(r)] for r in z[z.type=='aligned'].itertuples()],[51,163,251,325,428])
para('One absent report was followed by a clear excess. After two, the estimate was close to zero. After three, just 59 sequences remained. A student returning early cannot enter a longer absence group. This selection alone could produce a decline even if individuals never lost interest.')
para('The choice of comparison matters. Without requiring the intervening absences on other days, the estimate after one absent report was -0.2 points. That reference includes days when the activity may already be ongoing. The two estimates answer different questions.')
sub('5   /   Does switching displace the original activity?')
table([['Middle interval','Sequences','Study again','Match if studying','Match overall'],['No study','497','41.9%','61.5%','25.8%'],['Different study type','300','74.7%','37.5%','28.0%'],['Original type present','1,476','74.5%','78.6%','58.6%']],[50,186,263,347,461])
para('This table needs no other-day reference. The endpoint probability equals the probability of studying multiplied by the probability of matching given study. After a gap, 208 of 497 sequences ended with study and 128 matched. After a switch, 224 of 300 ended with study and 84 matched.')
para('The overall gap-minus-switch difference was -2.2 points (-9.0 to +4.3). Comparing 128 gap sequences with switches by the same 71 students starting with identical labels gave -6.1 points (-19.5 to +7.0). Neither estimate settles whether switching displaces a goal.')
sub('6   /   The eight-hour result')
para('Among study endpoints alone, excess overlap was +4.4 points (-1.4 to +10.0) at lag 4. Part of the longer pattern reflects whether students study at all. Evidence that they specifically return to the original category remains uncertain.')
end()
page(4,'Does older history improve forecasts?')
sub('7   /   A test on later observations')
para('We fitted six L2 logistic regressions, one per activity, to 2,528 consecutive triples from the first block. Each predicts a category in the third interval. The baseline uses the second interval’s activity flags, study status, duration band, survey slot, weekday and personal frequencies from earlier days. We added the first interval’s flags and study status to test older history.')
para('The second block contained 1,570 triples from 203 students, giving 9,420 binary predictions. All eligible triples enter, even those starting without study. Lower log loss rewards better probability estimates (Gneiting and Raftery, 2007). Positive gain means the older history helped. The two groups below refer to each individual category in the current report.')
table([['Category status','Predictions','Baseline','With history','Gain','95% interval']]+[[name,r.labels,f'{r.baseline:.5f}',f'{r.extended:.5f}',f'{r.gain:+.5f}',f'{r.lo:+.5f} to {r.hi:+.5f}'] for name,r in zip(['All','Absent','Present'],pd.read_csv('forecast.csv').iloc[[0,1,3]].itertuples())],[49,146,217,282,360,421])
para('The average gain was effectively zero. Older information helped slightly when a category was absent and hurt when it was present. An absent category may be entirely new to that day. This subgroup alone cannot establish a mechanism for resumption.')
sub('8   /   Can we use a probability threshold?')
table([['History model','Cut-off','Alerts','Correct','Precision','Recall'],['All categories','25%','1,253','603','48.1%','54.9%'],['All categories','50%','577','328','56.8%','29.9%'],['Currently absent','25%','173','46','26.6%','9.1%'],['Currently absent','50%','3','0','0%','0%']],[51,177,242,313,393,481])
para('For currently absent categories the 25% threshold caught 46 of 504 appearances. The 50% threshold missed all of them. Neither threshold can reliably identify abandonment. A negative outcome covers one interval only.')
sub('9   /   A model suggested by the errors')
para('Using older history only for absent categories reduced average loss by 0.00113. With five student-disjoint folds, fitting only on first-block data from other students, the gain fell to 0.00083 (-0.00017 to +0.00185). This rule was chosen after inspecting results. Both checks reuse the same cohort. Intervals condition on fitted models.')
end()
page(5,'What would count as replication?')
sub('10   /   The claim worth testing')
para('Holding the student and survey slot fixed, an activity seen before one interval of absence may predict its reappearance better than an activity seen before two. The independent test should specify this contrast in advance and measure task identity, completion and planned return. The observed contrast could reflect timetables, deadlines or selection into longer absences.')
para('A new diary should distinguish a pause from work on a competing goal. At every opportunity, record whether the original task was available. Model the first return among still-eligible tasks and treat the end of observation as censoring. Compare predictions on unseen participants against personal and calendar routines. Keep exact task return separate from category repetition.')
sub('11   /   Reproducibility and evidence status')
para('The Python package includes the analysis plan, source checksum, aggregate tables, verification tests and rendering code. Lag comparisons, the gap and switch analysis, and time-split prediction were planned internally. Matching intermediate absences, decomposing recurrence and using history selectively were exploratory additions. The same source appeared in Studies 05 and 06.')
para('These data cannot establish a biological time limit, prove that an unfinished intention persisted, or support a claim of scientific priority. The research contribution is a testable distinction between continued activity and reappearance after absence.')
sub('References')
refs=[
('Ghibellini, R. and Meier, B. (2025). Interruption, recall and resumption: a meta-analysis of the Zeigarnik and Ovsiankina effects. Humanities and Social Sciences Communications, 12.','doi.org/10.1057/s41599-025-05000-w'),
('Gneiting, T. and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association, 102, 359-378.','doi.org/10.1198/016214506000001437'),
('Neubauer, A. B. and Schmiedek, F. (2024). Approaching academic adjustment on multiple time scales. Zeitschrift für Erziehungswissenschaft, 27, 147-168.','doi.org/10.1007/s11618-023-01182-8'),
('STECCO (2022). Experience sampling data and codebook, version 1.0. Open Science Framework. Original daytime survey file gnxw7 and codebook csfwg.','osf.io/bhq3p/'),
('Wang, W. and Osaragi, T. (2024). Generating and understanding human daily activity sequences using Time-Varying Markov Chain models. Travel Behaviour and Society, 34, 100711.','doi.org/10.1016/j.tbs.2023.100711')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,9,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,298,853-y));y+=20
end()
c.save()
