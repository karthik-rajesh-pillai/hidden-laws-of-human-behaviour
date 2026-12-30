from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_09.pdf',pagesize=(595,842))
c.setTitle('The timing of return')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  09',44,43,10,'Helvetica-Bold',teal)
    line('29 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('REPLICATION STUDY        /     ATUS 2021-25                                         '+str(i)+'   /   8',44,813,10,'Helvetica',teal)
    y=123
def para(s):
    global y
    for t in simpleSplit(s,'Times-Roman',12,502):
        line(t,44,y,12,'Times-Roman');y+=15
    y+=7
def sub(s):
    global y
    y+=4;line(s,44,y,14,'Helvetica-Bold',teal);y+=23
def table(rows,x):
    global y
    for j,row in enumerate(rows):
        c.setFillColor(ink if not j else ('#EDF4F2' if j%2 else '#F7F8F9'))
        c.rect(44,842-y-8,507,23,stroke=0,fill=1)
        for s,start in zip(row,x):line(s,start,y,10,'Helvetica-Bold' if not j else 'Helvetica',ink if j else '#ffffff')
        y+=23
    y+=8
def end():
    print(y);assert y<804;c.showPage()
def get(name,keys='test outcome'):return pd.read_csv(name+'.csv').set_index(keys.split()).sort_index()
p=get('primary');s=get('sensitivity');d=get('design','test period outcome');t=get('timing','lag test outcome');o=get('oldtiming')
def pp(v):return f'{v*100:+.2f}'
def pct(v):return f'{v*100:.2f}%'
def ci(r):return pp(r.lower)+' to '+pp(r.upper)
def rates(title,g):
    table([['First return','One',title,'Gap','95% interval']]+[[label,pct(r.one),pct(r.many),pp(r.difference),ci(r)] for label,r in zip(['At first switch','At a later switch','Within the hour'],[g.loc[k] for k in ['first','later','y']])],[51,196,271,352,418])
def pattern(rows):
    table([['Comparison','First switch','Later','Overall','95% CI, overall']]+[[label,*[pp(q.loc[k].difference) for k in ['first','later','y']],ci(q.loc['y'])] for label,q in rows],[51,204,284,350,416])
page(1,'The timing of return')
sub('An independent set of US diaries tests the one-versus-seven result')
para('After three hours away from an activity, does it matter how many other things someone did? Earlier US diaries suggested a near-tie. People who had moved through seven activity spells returned less often at the first switch and more often at a later switch. Those differences almost cancelled. We tested that finding on five reserved survey years.')
sub('Abstract')
para('The full pattern did not replicate. In 60,809 matched sequences from 34,371 diaries, the seven-spell group returned to the original category within the following hour 10.88% of the time, compared with 9.18% for one spell. The difference was 1.70 percentage points. The survey-design 95% interval was +0.49 to +2.92 points.')
para('The later-return difference persisted across all five years. The first-switch difference was smaller and uncertain. A separate analysis of the timing showed that a concentration of recorded returns at exactly 60 minutes had been crucial to the historical near-tie.')
sub('Figure 1    /    Seven spells minus one, in percentage points')
line('2003-2019',44,y,10,'Helvetica-Bold',ink);line('2021-2025',176,y,10,'Helvetica-Bold',teal);y+=22
for tick in range(-2,3):
    xx=330+tick*64
    c.setStrokeColor('#92A6AF' if tick==0 else '#E1E9EA');c.line(xx,842-y,xx,842-y-139)
    line(str(tick),xx-4,y+154,9)
for j,(label,k) in enumerate([('First switch','first'),('Later switch','later'),('Any return','y')]):
    line(label,44,y+24+46*j,11,'Helvetica-Bold')
    for i,(data,col) in enumerate([(o.loc[('minute60',k)],ink),(p.loc[('seven',k)],teal)]):
        v=data.difference
        xx=330+6400*v;yy=y+14+46*j+i*16
        c.setFillColor(col);c.rect(min(330,xx),842-yy-4,abs(xx-330),9,stroke=0,fill=1)
        line(pp(v),xx+5 if v>0 else xx-34,yy+4,9,'Helvetica-Bold',col)
y+=182
para('Each period uses its own matched sample. Positive values mean more returns for seven spells. A spell is an uninterrupted stretch in one broad activity category. Seven spells can include the same category several times.')
para('The most consistent result concerns later switches. An additional analysis found that the number of preceding spells improved prediction slightly after accounting for the current activity and its duration.')
end()
page(2,'How the test was set up')
sub('1   /   Survey and study population')
para('We used the US Bureau of Labor Statistics (BLS) American Time Use Survey activity, respondent and replicate-weight files (BLS, 2026a). Study 08 used 2003-2019. We reserved 2021-2025 for this test and excluded 2020, when the survey used a different weighting procedure. These are different people observed for one day each, drawn from the same survey programme.')
table([['Selection step','Count','Unit'],['Source sample, 2021-2025','39,586','Person-days'],['Recorded activity rows','717,780','Records'],['After merging adjacent categories','622,147','Spells'],['Eligible at three hours','324,037','Sequences'],['One or exactly seven spells','84,721','Sequences'],['Both groups present in matched cell','60,809','Sequences']],[51,342,435])
sub('2   /   Timing and outcome')
para('From the end of a classified spell, advance 180 minutes. Require the original category to remain absent through that moment. Count the intervening spells, including the one in progress. Retain a full further hour within the diary and exclude unclassified time across the observation window. The outcome is the first return in minutes 1 through 60, inclusive.')
para('Suppose work ends at noon. At 3 pm a person is shopping. If the next recorded change is back to work by 4 pm, that is a first-switch return. Shopping followed by travel followed by work is a later return. Both use all eligible sequences as the denominator, including people who never switched.')
sub('3   /   Matching and weighting')
para('We compare sequences with the same starting category, category at three hours, clock hour and weekend status. Within each of 1,438 retained combinations, both groups get equal total influence. A cell with survey-weighted totals A and B contributes in proportion to AB divided by A plus B. Survey weights apply to events. People can contribute more than once.')
para('The comparison retains 71.8% of the one-or-seven sequences. Matching does not resolve differences in schedules, availability or unobserved goals. The current spell has lasted exactly three hours in the one-spell group and less time in the seven-spell group.')
end()
page(3,'The replication decision')
sub('4   /   Primary test, exactly seven versus one')
para('Before inspecting the reserved outcomes we wrote and hashed an internal protocol. It required both a negative first-switch gap and a positive later-return gap, each with a 95% interval excluding zero. The original method clusters by diary with matched weights held fixed. Gaps and intervals are in percentage points. Figures are rounded independently.')
rates('Seven',p.loc['seven'])
para('Only the later-return condition passed. To assess practical equivalence, we required the full 90% interval to lie inside plus or minus one point. We chose this tolerance as one return per 100 sequences. The interval was +0.93 to +2.48 points. It also failed the narrower 0.5-point and wider 2-point tests. This does not prove that the true gap exceeds one point.')
sub('5   /   Secondary test, seven or more versus one')
rates('Seven +',p.loc['7plus'])
para('Both directional conditions held in this broader group of 72,840 matched sequences. Including eight or more spells changes the sample and the matching weights. It cannot substitute for the exact-seven test. The positive overall gap also remains.')
sub('6   /   Survey-design check')
para('We recomputed group rates and overlap weights with all 160 BLS replicate weights. Following the ATUS User’s Guide, variance equals 4/160 times the sum of squared departures from the full estimate (BLS, 2026b). The exact-seven decision is unchanged.')
table([['Seven minus one','Gap','Diary 95% interval','BLS replicate 95%']]+[[label,pp(p.loc[('seven',k)].difference),ci(p.loc[('seven',k)]),ci(d.loc[('seven','new',k)])] for label,k in [('First switch','first'),('Later switch','later'),('Overall','y')]],[51,198,266,411])
para('The replicate intervals account for changing cell weights and survey design. The remaining sensitivity tables use the original diary intervals unless otherwise indicated.')
end()
page(4,'Which part changed over time?')
sub('7   /   Same mix of categories and clock hours')
para('The two surveys may represent different combinations of activities. We restricted the comparison to cells containing both spell counts in both periods. All four groups share the same cell weights, proportional to the reciprocal of the sum of their four inverse weighted totals. This changes the target population to the part represented in all four groups.')
table([['Route','2003-19','2021-25','Change','95% CI, change']]+[[label,*[pp(d.loc[('common',per,k)].difference) for per in ['old','new','change']],ci(d.loc[('common','change',k)])] for label,k in [('First switch','first'),('Later switch','later'),('Overall','y')]],[51,180,256,334,409])
para('Balancing the mix across periods locates nearly the entire change at the first switch. The later-return gap changed by only -0.01 points. The interval still allows a modest change in either direction. The table uses joint replicate weights for both periods.')
sub('8   /   Year-by-year stability')
pattern([(str(i),s.loc[str(i)]) for i in range(2021,2026)])
para('Later-return estimates were positive in every year. First-switch estimates changed sign. Each annual estimate uses that year’s available cells, so annual gaps need not average to the pooled gap. These comparisons do not isolate a pandemic effect.')
sub('9   /   Missing weeks in 2025')
para('The BLS reports no diary data for 30 September through 11 November 2025 during the federal shutdown (BLS, 2026c). Excluding the whole year leaves 46,490 matched sequences. The total gap falls to +1.22 points (95% interval +0.32 to +2.11). The later-return gap remains +1.66 points.')
para('Across all five leave-one-year-out fits, the overall difference ranged from +1.22 to +1.98 points. These fits overlap heavily. Their consistency is a sensitivity check, not five independent replications.')
end()
page(5,'What happened at minute 60?')
sub('10   /   A boundary hidden by the one-hour total')
para('The main analysis always includes minute 60. After observing the results we recalculated cumulative returns on the same matched sequences. A return exactly at the endpoint occurs four hours after the original category ended. The table reports seven minus one, in percentage points.')
pattern([('2003-19, through 59',o.loc['minute59']),('2003-19, through 60',o.loc['minute60']),('2021-25, through 59',t.loc[(180,'minute59')]),('2021-25, through 60',t.loc[(180,'minute60')])])
sub('Figure 2   /   Cumulative return gap in 2021-2025')
para('The vertical axis shows percentage points. Points use selected endpoints. The final two points are one minute apart.')
top=y;left=80
for k in range(5):
    yy=top+132-33*k
    c.setStrokeColor('#DDE7E8');c.line(left,842-yy,503,842-yy);line(str(k),58,yy+4,9)
for k in [0,15,30,45,60]:line(str(k),left+7*k-4,top+149,9)
line('Minutes after the three-hour mark',190,top+165,9)
x0=left;y0=top+132
for minute in [1,5,10,15,20,25,30,35,40,45,50,55,59,60]:
    r=t.loc[(180,'minute'+str(minute),'y')]
    xx=left+7*minute;yy=top+132-3300*r.difference
    color=gold if minute==60 else teal
    c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.6)
    c.line(x0,842-y0,xx,842-yy);c.circle(xx,842-yy,2.3,stroke=0,fill=1)
    if minute>=59:line(pp(r.difference),xx+6,yy+2,9,'Helvetica-Bold',color)
    x0,y0=xx,yy
y+=192
para('In the reserved years, 2.68% of one-spell sequences and 0.91% of seven-spell sequences returned exactly at minute 60. That minute alone reduced the gap by 1.77 points. In the earlier period it reduced the gap by 1.85 points, enough to erase the lead.')
para('The endpoint matters in both periods. It cannot explain the entire historical change, because a larger gap was already present at minute 59. Rounded diary reports and genuinely scheduled activities are both plausible. The survey cannot distinguish them here.')
end()
page(6,'How many chances were there to return?')
sub('11   /   Separate the opportunity from the choice')
para('A return at the first switch requires one change of category. A later return requires at least two. Holding the original matched weights fixed, the overall rate for each route is the proportion with enough switches multiplied by the return rate among those sequences.')
table([['Route and group','Enough switches','Return if enough','All sequences']]+[[('First' if r.route=='first' else 'Later')+'   /   '+str(r.n)+' spell'+('s' if r.n==7 else ''),pct(r.opportunity),pct(r.conditional),pct(r.rate)] for r in pd.read_csv('opportunities.csv').itertuples()],[51,206,332,454])
para('The seven-spell group was almost twice as likely to have at least two further switches. Even among sequences with two or more, the later-return rate was higher. The first-switch route shows the opposite conditional difference. Future switches are part of the outcome process and cannot serve as advance predictors.')
sub('12   /   Sensitivity to how groups are formed')
pattern([(label,s.loc[k]) for label,k in [('Equal event weights','equal'),('Match year too','year_match'),('At least 5 per group','min5'),('At least 20 per group','min20'),('Match future switches','movesMatch'),('Current duration*','age')]])
para('Minimum counts apply within every matched cell. Requiring 20 events per group changes the overall sign. The later-return gap remains positive. Matching the number of future switches, grouping six or more together, shrinks the later-return difference to +0.21 points. This conditions on a later event and may introduce selection bias.')
para('* A single uninterrupted spell has no duration overlap with seven spells at this point. The last row instead compares four or more against two or three within 15-minute bands of time already spent on the current activity. It answers a related question.')
sub('13   /   What this rules out')
para('A rule predicting progressively fewer returns as prior activity count rises is inconsistent with these estimates. They also offer no basis for treating seven as a universal threshold. The code package includes separate comparisons for counts two through ten.')
end()
page(7,'Does activity count help a forecast?')
sub('14   /   A chronological prediction experiment')
para('The model predicts three mutually exclusive outcomes at the three-hour mark. A sequence can end with no return within an hour, a return at the first switch, or a later return. We trained histogram-based gradient-boosted trees on a seeded random sample of 400,000 eligible 2003-2019 sequences. Evaluation covered all 324,037 eligible 2021-2025 sequences, including counts other than one and seven.')
para('The context model uses the original and current activity categories, clock hour, weekend status and original spell duration. The second model adds elapsed time in the current spell. The third adds the count of intervening spells. The models never receive future switch counts. A later data-quality check excludes unclassified windows, so real-time deployment could encounter a broader population.')
sub('15   /   How much information does the count add?')
pred=pd.read_csv('prediction.csv')
table([['Features','Log loss','Brier score','Predicted return']]+[[name,f'{r.loss:.6f}',f'{r.brier:.6f}',pct(r.predicted)] for name,r in zip(['Context','Add current duration','Also add count'],pred.iloc[:3].itertuples())],[51,227,329,431])
para('Multiclass log loss scores the probability assigned to the observed outcome. The Brier score here is mean squared probability error for any return. Lower values are better (Gneiting and Raftery, 2007). The weighted observed return rate was 7.22%.')
para('Adding the count reduced log loss by 0.000764, about 0.32% relative to the duration model. A paired diary-cluster interval for the gain was 0.000550 to 0.000977. The gain was 0.000961 when restricted to multiple spells. Across the one-or-seven subset it was 0.000385.')
sub('16   /   Why the gain is modest')
para('Knowing how long the current activity has lasted already reveals whether it spans the entire three hours. The model can therefore identify a one-spell sequence without being told the count. The remaining value of the count comes from distinguishing more complex histories.')
para('This model comparison was designed after inspecting the replication results. No reserved outcomes entered fitting, but the analysis is exploratory. Intervals condition on fitted models. No operational benefit or causal effect follows from this small gain.')
end()
page(8,'What the diaries can establish')
sub('17   /   Conclusion')
para('The seven-spell group consistently returned more often at later switches. The earlier offset at the first switch weakened. The observed near-tie depended on a particular period, a particular count comparison and inclusion of returns at the exact hour. The evidence does not support a general law that the two routes cancel.')
para('The survey tracks primary activity categories. Resuming paid work could mean starting a new task. We cannot identify unfinished intentions, recall, voluntary interruptions or the reasons for switching. The years 2021-2025 have now been examined and should no longer be described as untouched.')
sub('18   /   A stronger independent test')
para('In a new cohort, use timestamped task identifiers and independently record opportunities to resume. Randomise one versus several intervening tasks with total time fixed. Give participants identical opportunities to return and record actual timing. Specify the first-switch and later-return tests in advance, with prespecified checks around the hour boundary. Analyse completed and interrupted tasks separately.')
sub('Reproducibility')
para('The companion archive contains the original internal protocol and checksum, Python scripts, aggregate outputs, verification tests and download instructions. A second run reproduced the saved numeric tables. Individual diary records and source archives are excluded.')
sub('References')
refs=[
('Bureau of Labor Statistics (2026a). American Time Use Survey, 2003-2025 multi-year microdata files. Activity, respondent and replicate weights. US Department of Labor.','www.bls.gov/tus/data/datafiles-0325.htm'),
('Bureau of Labor Statistics (2026b). American Time Use Survey User’s Guide. Survey weighting and estimation of sampling error. US Department of Labor.','www.bls.gov/tus/atususersguide.pdf'),
('Bureau of Labor Statistics (2026c). Federal Government Shutdown: 2025 American Time Use Survey. US Department of Labor.','www.bls.gov/tus/notices/2026/october2025shutdown.htm'),
('Gneiting, T. and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association, 102, 359-378.','doi.org/10.1198/016214506000001437')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,9,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,298,853-y));y+=20
end()
c.save()
