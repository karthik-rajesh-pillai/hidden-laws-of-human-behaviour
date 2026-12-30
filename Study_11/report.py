from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_11.pdf',pagesize=(595,842))
c.setTitle('Two ways to record time')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  11',44,43,10,'Helvetica-Bold',teal)
    line('29 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY STUDY        /     TIME DIARIES                                         '+str(i)+'   /   6',44,813,10,'Helvetica',teal)
    y=123
def para(s):
    global y
    for t in simpleSplit(s,'Times-Roman',12,502):
        line(t,44,y,12,'Times-Roman');y+=15
    y+=5
def sub(s):
    global y
    y+=2;line(s,44,y,14,'Helvetica-Bold',teal);y+=23
def table(rows,x):
    global y
    for j,row in enumerate(rows):
        c.setFillColor(ink if not j else ('#EDF4F2' if j%2 else '#F7F8F9'))
        c.rect(44,842-y-8,507,23,stroke=0,fill=1)
        for s,start in zip(row,x):line(s,start,y,10,'Helvetica-Bold' if not j else 'Helvetica',ink if j else '#ffffff')
        y+=23
    y+=3
def end():
    print(y);assert y<804;c.showPage()
r=pd.read_csv('contrasts.csv').set_index(['period','match','outcome'])
def pct(x):return f'{100*x:.2f}%'
def pp(x):return f'{100*x:+.2f}'
def compare(items):
    rows=[['Comparison','Records','Duration','Stop time','Gap','95% interval']]
    for label,period,match,k in items:
        v=r.loc[(period,match,k)]
        rows.append([label,f'{int(v.n):,}',pct(v.duration),pct(v.stop),pp(v['diff']),pp(v.low)+' to '+pp(v.high)])
    table(rows,[50,162,224,296,363,414])
page(1,'Two ways to record time')
sub('Why a four-hour return can look like a behavioural rule')
para('An activity begins at 10:07. Someone remembers that it lasted an hour. Another remembers finishing at 11:00. The first account produces a round duration and an end time of 11:07. The second produces a round clock time and a duration of 53 minutes. A diary can preserve either pattern without telling us which time was more accurate.')
sub('Abstract')
para('Using the American Time Use Survey, we compared how the same person recorded different episodes of the same broad activity during one day. We restricted the comparison to starts away from a quarter-hour. In 2021-2025, 85.40% of stop-time entries ended on a quarter-hour versus 13.15% of duration entries. The direction reversed when we measured round durations.')
para('The distinction helps explain an earlier result. Of 259 returns exactly four hours after an activity ended away from a five-minute mark, 255 had only duration entries in between. Compared with three earlier quarter-hour lags, a single intervening record accounted for the entire positive excess. Other comparisons gave different results.')
sub('Figure 1    /    Two definitions of a round time')
for label,col in [('Duration entered',teal),('Stop time entered',ink)]:
    line(label,45 if col==teal else 213,y,10,'Helvetica-Bold',col)
y+=28
for label,k in [('Round end time','clock'),('Round duration','span')]:
    v=r.loc[('recent','same',k)]
    line(label,44,y+10,11,'Helvetica-Bold')
    for val,col in [(v.duration,teal),(v.stop,ink)]:
        c.setFillColor(col);c.rect(167,842-y-3,350*val,12,fill=1,stroke=0)
        line(pct(val),173+350*val,y,10,'Helvetica-Bold',col);y+=18
    y+=18
para('Bars start at zero. The analysis includes 48,450 records from 11,894 diaries with both entry methods available in the same activity category. A round end time falls at minute 00, 15, 30 or 45. A round duration is divisible by 15 minutes.')
sub('What the data establish')
para('The recorded times depend strongly on the form of entry. There is no independent timestamp for these episodes. The study cannot estimate the amount of memory error or determine which entry was more accurate.')
end()
page(2,'An observable distinction in the survey')
sub('1   /   Why examine entry method?')
para('Study 10 compared diary records with bike-share events and messages from different populations. A stronger test within the diaries is possible because the survey records whether the interviewer entered a duration or a stop time. The public data dictionary identifies these as values 1 and 2 of TUDURSTOP (BLS, 2026a).')
para('The method may reflect how a person described the episode, an interviewer’s decision or the nature of the activity. A scheduled appointment may have a memorable finish. A shower may be easier to describe in minutes. A comparison between these records cannot isolate a causal effect of the interview format.')
sub('2   /   Dataset and selection')
table([['Sample','2015-2019','2021-2025'],['Original diaries','50,649','39,586'],['Positive internal classified records','875,939','630,839'],['Start away from a quarter-hour','438,322','300,577'],['Both methods in same diary and activity','88,765','48,450'],['Diaries contributing to this contrast','20,359','11,894']],[51,349,449])
para('The two periods comprise 90,235 diaries and 1,706,399 original activity rows (BLS, 2026b). We omit 2020 and keep the two periods separate. Both were used earlier in the project. The comparisons are exploratory and the plan was recorded internally.')
para('We sum activity durations from 4 am, check that each diary covers 1,440 minutes and exclude the first and last boundaries, nonpositive rows, unclassified activity and missing method codes. We retain individual records for the entry analysis. For return detection we merge consecutive records in the same broad category.')
sub('3   /   Why start away from a quarter-hour?')
para('End time equals start time plus elapsed duration. When the start is a quarter-hour, a quarter-hour ending and a multiple-of-15 duration are the same outcome. When the start is elsewhere the outcomes cannot coincide, although neither may occur. This arithmetic makes the distinction observable.')
para('We compare episodes within one person’s diary and activity category. These are different episodes. No one was asked to report the same episode twice.')
end()
page(3,'The pattern reverses with the measure')
sub('4   /   How often is the clock time round?')
compare([(name,p,'same','clock') for name,p in [('2015-2019','early'),('2021-2025','recent')]])
para('Stop-time entries were roughly 71 to 72 percentage points more likely to end at a quarter-hour. Every table on this page compares stop-time entries minus duration entries. Rates are survey weighted. Gaps and approximate 95% intervals are in percentage points.')
sub('5   /   How often is the duration round?')
compare([(name,p,'same','span') for name,p in [('2015-2019','early'),('2021-2025','recent')]])
para('For elapsed minutes the difference reverses. In the recent period, durations divisible by 15 were about eleven times as common among duration entries. The contrast could partly reflect people choosing the form of reporting that fits an already round time.')
sub('6   /   Alternative comparisons for round end times')
compare([(label,'recent',k,'clock') for label,k in [('Same diary','diary'),('Same length band','sameBand'),('Off five minutes','off5'),('Exclude travel','noTravel'),('Clock context','context'),('On quarter','aligned')]])
para('The length check adds 30-minute duration bands to the main comparison. Duration is itself related to both outcomes, so this is descriptive. The clock-context check instead matches across people by category, starting hour, minute of hour and duration band. The on-quarter row is a separate group in which the two outcomes coincide.')
sub('7   /   Weighting and uncertainty')
para('In each matched cell with method-specific survey-weight totals A and B, we give both methods a common cell weight proportional to AB divided by A plus B. We linearise both the group means and the changing cell weights, sum contributions by diary and use a normal approximation. These are diary-cluster intervals. They omit full complex survey uncertainty and cannot adjust for unmeasured scheduling.')
end()
page(4,'Reconstructing the four-hour spike')
sub('8   /   Follow the entries between exit and return')
para('Study 10 identified returns at exactly 240 minutes even after an activity ended at a clock minute such as 10:07. We traced every original record between the end of the starting activity and the beginning of its next appearance. A return means the same broad category reappeared, possibly for a different purpose.')
para('We reuse 324,037 eligible sequences in 2021-2025. A person had to stay away from the starting category through 180 minutes, provide a full further hour of classified records and have diary time remaining after minute 240. We then focus on 44,136 sequences beginning away from a five-minute mark.')
q=pd.read_csv('chains.csv').set_index(['origins','lag'])
sub('9   /   Which records fill the intervening time?')
table([['Exit minute','Returns at 240','Only durations','Weighted share*']]+[[label,f'{int(v.returns):,}',f'{int(v.all_duration_n):,}',pct(v.all_duration_share)] for label,v in [(name,q.loc[(tag,240)]) for name,tag in [('All','all'),('On a quarter-hour','on'),('Off a quarter-hour','off'),('Off a five-minute mark','off5')]]],[51,213,326,437])
para('* Share of returns in which every intervening record used duration entry. Counts are unweighted. The final row is a subset of the third. A person whose activity ends at 10:07 and who reports four hours of another activity will return at 14:07 by construction.')
sub('10   /   What the 259 off-grid cases contain')
table([['Intervening records','All duration entries','At least one stop time','Total'],['One','100','2','102'],['Two or more','155','2','157'],['Total','255','4','259']],[51,200,342,505])
para('Only four cases had an intervening stop-time entry. One hundred cases consisted of just one entered duration of 240 minutes. A chain of durations can preserve the starting minute even when no explicit end time is entered.')
para('This is a description of cases selected because they returned at four hours. It is not a probability of returning given duration entry. Short chains have fewer opportunities for a stop-time entry. We therefore also examine how much single-record and longer sequences contribute to the overall spike.')
end()
page(5,'Does the excess survive a stricter test?')
sub('11   /   Decomposition with the denominator held fixed')
para('We compared the weighted probability of first return at minute 240 with the mean probability at minutes 195, 210 and 225. Each is a multiple of 15 after the same exit. The denominator remains all 44,136 eligible off-five-minute sequences. Each component counts returns with the specified number of intervening records.')
def decomp(base):
    z=pd.read_csv('decomposition.csv')
    z=z[(z.group=='off5')&(z.baseline==base)].set_index('component')
    def n(x):return f'{10000*x:.2f}'
    table([['Per 10,000 exits','At 240','Reference','Excess','95% interval']]+[[name,n(v.minute240),n(v.mean_reference),n(v.difference),n(v.low)+' to '+n(v.high)] for name,v in [(name,z.loc[k]) for name,k in [('One record','single'),('Multiple records','multiple'),('All returns','any')]]],[51,196,272,357,427])
decomp(195)
para('The total excess was 20.59 returns per 10,000 eligible exits. Single-record returns contributed +23.03, while multiple-record returns contributed -2.43. Rounding explains small differences in the sums. For multiple records, the interval includes both a decrease and a modest increase.')
sub('12   /   A nearby comparison changes the result')
para('Using the closer minutes 230 and 235 makes the comparison less sensitive to time passing, but neither minute is a multiple of 15. The excess is now visible in both components.')
decomp(230)
para('The baseline matters. The multiple-record contribution is positive compared with nearby five-minute marks, yet uncertain compared with earlier quarter-hours. Both analyses use earlier minutes only. We have no symmetric comparison after minute 240 in the original follow-up.')
sub('13   /   How to interpret the change')
para('One long episode is enough to account for the net excess relative to the earlier quarter-hours. That episode might really have lasted four hours. The data cannot separate accurate reporting of a scheduled block from an estimate rounded to four hours. These post hoc contrasts require a new sample before confirmation.')
end()
page(6,'What would show a memory error?')
sub('14   /   External evidence from matched trips')
para('Anderson et al. (2009, table 8.17) compared diary and GPS times for matched trips in a UK feasibility study. Among 1,045 matched starts and 1,044 matched ends, 21% of starts and 24% of ends matched exactly. About half of each fell within two minutes. Mean absolute differences were eight minutes for starts and nine for ends.')
para('Those are published summaries. We did not have the paired trip records to reanalyse. The matching procedure used time and location, which can favour closer pairs. GPS and a traveller can also define the start of a journey differently. We cannot transfer these error rates to the US survey.')
sub('15   /   A study that separates choice from measurement')
para('Obtain consent to pair timed activity logs with next-day reports. After an episode has ended, randomly assign a prompt asking for duration or for finish time. Use one prompt per episode. Rotate methods within person and avoid displaying previously recorded times. Record the actual starting and ending timestamps independently.')
para('Compare absolute errors, signed errors and movement onto round minutes when the logged event was off-grid. Separate scheduled from unscheduled activities. Estimate differences by assigned prompt, with participant-level uncertainty. A change in rounding with stable accuracy would have a different meaning from a change in both.')
sub('16   /   Conclusion')
para('The strongest finding is the reversal between clock and duration alignment within the same person and activity category. The four-hour result illustrates why this matters for behavioural modelling. A model can learn how time was entered alongside how people actually spent it. The current data establish neither a memory deficit nor a universal four-hour cycle.')
sub('References')
refs=[('Anderson, T., Abeywardana, V., Wolf, J. and Lee, M. (2009). National Travel Survey GPS Feasibility Study. Final report, version 4.0, pp. 58-59. Department for Transport.','assets.publishing.service.gov.uk/media/5a7bfee640f0b63f7572ab1c/NTS_GPS_Feasibility_Study_Final_Report.pdf'),('Bureau of Labor Statistics (2026a). 2003-2025 ATUS Data Dictionary. Public ATUS Interview Data. See TUDURSTOP and TUACTDUR24.','www.bls.gov/tus/dictionaries/atusintcodebk0325.pdf'),('Bureau of Labor Statistics (2026b). American Time Use Survey multi-year microdata. Activity and respondent files. US Department of Labor.','www.bls.gov/tus/data/datafiles-0325.htm')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,8,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,533,853-y));y+=20
end()
c.save()
