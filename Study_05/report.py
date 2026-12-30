from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
w=pd.read_csv('within.csv')
r=pd.read_csv('raw_rates.csv')
e=pd.read_csv('exploratory.csv')
f=pd.read_csv('extra_forecasts.csv')
c=Canvas('Behaviour_Study_05.pdf',pagesize=(595,842))
c.setTitle('Interest, obligation and returning to study')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  05',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     STECCO STUDY                                         '+str(i)+'   /   6',44,813,10,'Helvetica',teal)
    y=127
def para(s):
    global y
    for t in simpleSplit(s,'Times-Roman',12,502):
        line(t,44,y,12,'Times-Roman');y+=16
    y+=12
def sub(s):
    global y
    y+=7;line(s,44,y,14,'Helvetica-Bold',teal);y+=24
def table(rows,x):
    global y
    for j,row in enumerate(rows):
        c.setFillColor(ink if not j else ('#EDF4F2' if j%2 else '#F7F8F9'))
        c.rect(44,842-y-8,506,24,stroke=0,fill=1)
        for s,start in zip(row,x):line(s,start,y,10,'Helvetica-Bold' if not j else 'Helvetica',ink if j else '#ffffff')
        y+=24
    y+=13
def end():
    print(y);assert y<804;c.showPage()
page(1,'Do students return because they want to?')
para('Interest, obligation and the next study interval   /   A secondary analysis of repeated self-reports')
sub('Abstract')
para('If a student finds a task more interesting than usual, will they study again later that day? We examined 11,562 records from the STECCO experience-sampling file. The primary analysis linked 4,038 study reports to the next scheduled response on the same day. Students rated interest and obligation separately, allowing both to be high at once.')
para('Study was reported again after 77.2% of high-interest reports and 73.4% of lower-interest reports. Comparing students with themselves and accounting for context produced an estimated increase of 0.75 percentage points per one-point increase in interest. Its 95% interval extended from -0.42 to +1.92 points. The corresponding obligation estimate was +0.14 points, with an interval from -0.71 to +0.99.')
para('Interest and obligation did not reliably improve forecasts in the later measurement block or for unseen students. A secondary analysis of personal importance yielded a promising association that did not meet the 5% threshold after adjustment for eight comparisons. A separate analysis of returns after a break had much less information and wider intervals.')
sub('The central distinction')
para('A student can attend a compulsory class and still find it fascinating. In 969 of 4,038 paired observations, both interest and obligation were rated at least five out of seven. A simple split between voluntary and compulsory activity would hide these cases.')
para('The data identify what students said about their reasons for studying. They do not reveal whether the student was genuinely free to stop, whether a particular assignment resumed, or what would have happened if an obligation were removed.')
sub('Scope and status')
para('Private, AI-assisted exploratory working paper, 28 December 2026. This is a distinct dataset from the American diaries used in Studies 01-04. It does not constitute an international replication of their activity models. The US validation reserve remains unused.')
end()
page(2,'1   What should count as a return?')
sub('1.1   Reasons can coexist')
para('Ryan and Deci (2020) distinguish inherent interest from the personal value attached to an activity. A student may dislike a statistics exercise yet see it as essential for a future career. Enjoyment, importance and pressure therefore warrant separate measures. A single item for each reason is an imperfect indicator of a broader psychological construct.')
para('Tse, Lay and Nakamura (2021) examined choice in everyday activity and included a response option for simultaneous desire and obligation. Their focus was the quality of the experience. Our question concerns what students report doing in a subsequent time window.')
para('Sosin, Kramer and Neubauer (2024) studied fluctuations in autonomous motivation across weeks. The current analysis narrows the timescale to successive reports within a day. It uses the public STECCO project associated with Neubauer and Schmiedek (2024). The literature review is targeted. No claim of research priority is made.')
sub('1.2   Three different outcomes')
table([['Question','Sequence required','What remains unknown'],['Continuation','Study, then study','Whether study ever stopped'],['Return','Study, no study, study','Whether the task was the same'],['Task overlap','At least one task type recurs','Whether the assignment resumed']],[52,170,355])
para('For example, a student reports reading in the morning. At the next prompt they report no academic work. At the third prompt they report preparing a presentation. This counts as a return to study, but not a return to reading. Reading a different book would count as a task match.')
sub('1.3   Predictions examined')
para('The two initial questions concerned interest and obligation, estimated together. The strongest test of the original interruption question requires an observed non-study interval. Because fewer observations satisfy that requirement, the higher-powered next-interval comparison is reported separately.')
para('The eight-reason comparison and named-task analysis were added after the first estimates. They are exploratory and require independent confirmation.')
end()
page(3,'2   Data and methods')
para('The original STECCO file contains 321 distinct student identifiers and 11,562 prompt records from spring and summer 2021. The protocol comprises two seven-day blocks with five daytime prompts per day. Our analysis excludes the separate end-of-day survey. The file checksum was checked against the Open Science Framework record (STECCO, 2022).')
table([['Selection step','Observations','Students'],['Original prompt file','11,562','321'],['Study origins with a usable next report','4,038','298'],['Repeated pairs for the within-person model','4,016','276'],['Study, then no study, then a known outcome','533','201'],['Repeated break sequences for modelling','470','138']],[53,365,469])
para('Table 1. The break analysis branches from the paired sample. A valid origin had a complete, on-time study response, an eligible prompt position, valid duration and activity indicators, and both ratings. Of 5,310 eligible origins, 1,272 lacked a usable next response. No gap was bridged. The median interval between signals in the paired sample was 115 minutes.')
sub('2.1   Within-person analysis')
para('A fixed-effects linear probability model subtracts each student’s own mean from the outcome and predictors. The two ratings range from 1 to 7. We adjusted for prompt number, study day, current duration band and seven activity indicators. Ratings move together in the model, so each coefficient holds the other constant. Intervals use student-clustered standard errors with a finite-sample correction.')
para('Demeaning absorbs stable differences between students. Timetables, unfinished assignments or deadlines can still affect both motivation and subsequent behaviour. Conditioning on duration can also remove part of a pathway through which interest operates. We report an unadjusted within-person comparison as a sensitivity check.')
sub('2.2   Prediction')
para('Regularised logistic regression used prompt number, weekday, current task flags and duration. We added motivation ratings and compared predictions on the same observations. Student identifiers and future response times did not enter the models. Paired uncertainty ranges resampled whole students 3,000 times, conditional on fitted forecasts.')
end()
page(4,'3   Continuation and return after a break')
sub('3.1   Descriptive patterns')
rows=[['Interest','Obligation','Pairs','Study next','After break','Study again']]
for (_,u),(_,v) in zip(r[r.target=='next'].iterrows(),r[r.target=='break'].iterrows()):
    rows.append(['High' if u.interest_high else 'Lower','High' if u.obligation_high else 'Lower',f'{u.n:,}',f'{u.rate:.1%}',str(v.n),f'{v.rate:.1%}'])
table(rows,[53,132,220,283,368,459])
para('Table 2. High means 5-7 and lower means 1-4. The models use all seven levels. Students contribute multiple observations and may appear in several rows. The last two columns describe only sequences with an intervening non-study interval and a valid third report.')
sub('3.2   Differences within the same student')
line('Change in probability per rating point, in percentage points',45,y,10,'Helvetica-Bold',teal);y+=25
def xpos(n):return 194+24*(n+5)
c.setStrokeColor('#B3C0C3');c.setLineWidth(.7)
for n in [-5,0,5,9]:
    x=xpos(n);c.line(x,842-y+7,x,842-y-96);line(str(n),x-3,y+109,9)
for j,rr in enumerate(w[w.analysis.isin(['primary','after break'])].itertuples()):
    yy=y+j*28;col=teal if j<2 else gold
    line(('Next' if j<2 else 'After break')+' / '+rr.item,44,yy+4,10)
    c.setStrokeColor(col);c.setFillColor(col);c.setLineWidth(2)
    c.line(xpos(100*rr.low),842-yy,xpos(100*rr.high),842-yy);c.circle(xpos(100*rr.coefficient),842-yy,4,fill=1,stroke=0)
y+=136
para('Figure 1. Each line spans a 95% interval. All four include zero. After a break, the interest estimate was +3.51 points per rating step, but values from -1.04 to +8.07 were compatible with the data. The obligation estimate was -1.44 points, with a range of -4.82 to +1.95.')
sub('3.3   Stricter task matching')
para('Study recurred in 221 of 533 break sequences (41.5%). Among 496 sequences with a named initial task and adequate follow-up coding, 128 (25.8%) shared at least one named task category. The interest estimate for that stricter outcome was +0.78 points (-3.46 to +5.02). A task category is still broader than a specific interrupted goal.')
end()
page(5,'4   Do the ratings improve prediction?')
para('The time split used 2,469 pairs in the first measurement block and 1,569 pairs from 214 students in the second. Most evaluation students had contributed earlier records. A separate five-fold test held out entire students, using all 4,038 paired observations. The latter checks transfer across people without testing calendar change.')
rows=[['Test','Added ratings','Loss in bits','Gain in bits','95% range']]
for v in f.itertuples():
    rows.append(['Later block' if v.split=='time' else 'New students',{'context':'None','interest and obligation':'Interest + obligation','eight':'All eight','importance':'Importance'}[v.model],f'{v.bits:.4f}',f'{v.gain:+.4f}' if v.model!='context' else '-',f'{v.low:+.4f} to {v.high:+.4f}' if v.model!='context' else '-'])
table(rows,[52,143,272,347,419])
para('Table 3. Lower loss means better probability forecasts. Gain equals the context model’s loss minus the expanded model’s loss. All six gain intervals cross zero. Small differences can reflect sampling variation and model choice.')
sub('4.1   Why accuracy is a weak benchmark here')
para('Simply predicting study every time was correct on 76.23% of later pairs. Context alone achieved 75.72%, and adding interest and obligation yielded 75.46%. The constant probability fitted on the earlier block scored 0.7917 bits, close to the context model’s 0.7895. None of these models demonstrates strong individual prediction.')
sub('4.2   Personal importance deserves a separate test')
para('When all eight ratings were entered together, a one-point increase in importance corresponded to a 1.99-point increase in next-interval study probability. Its unadjusted p-value was 0.0073. After Holm correction across eight tests it was 0.0544. No item met the adjusted 5% threshold. The correction does not cover every exploratory model in this project.')
para('Importance alone added 0.0027 bits of forecast gain in the later block, with an interval spanning zero. Choosing it after inspecting the results makes this a candidate for replication.')
end()
page(6,'5   Limits and a better experiment')
sub('5.1   What survived the checks?')
para('The interest estimate remained uncertain after excluding lecture intervals, requiring a known preceding prompt, restricting signal spacing to 90-150 minutes and comparing observations within the same student-day. With no contextual controls, the joint within-person estimate for interest was +0.87 percentage points (-0.31 to +2.04).')
para('Roughly one in four eligible origins lacked a usable next report. Neither rating clearly predicted next-response availability in the adjusted check. This cannot rule out selective nonresponse. Students with many reports contribute more observations, and the after-break comparison selects only sequences where a break occurred.')
para('The observation window matters. A deadline could force a student to finish a task quickly. A student with high interest may finish before the next signal. Both could look like non-return. A later report of any academic work cannot separate completed work, resumption and switching to a new goal.')
sub('5.2   Proposed independent test')
para('A stronger design would give consenting adults two comparable optional tasks. Randomise the order, which task is interrupted and whether a genuine choice of task is offered. Record interest, personal importance, remaining work and intention to resume separately before the interruption. Keep time, incentives and the effort needed to resume equivalent across conditions.')
para('Allow a choice between resuming, switching and stopping. The primary outcome would be voluntary return to the exact unfinished task. Predefine the return window, exclusion rules, minimum meaningful effect and analysis before collecting data. Obtain ethical approval where required. No such experiment has been conducted here.')
sub('References')
refs=[('Neubauer, A.B. and Schmiedek, F. (2024) Approaching academic adjustment on multiple time scales. Zeitschrift für Erziehungswissenschaft, 27, 147-168.','doi.org/10.1007/s11618-023-01182-8'),('Ryan, R.M. and Deci, E.L. (2020) Intrinsic and extrinsic motivation from a self-determination theory perspective. Contemporary Educational Psychology, 61, 101860.','doi.org/10.1016/j.cedpsych.2020.101860'),('Sosin, A., Kramer, A.C. and Neubauer, A.B. (2024) Week-to-week fluctuations in autonomous study motivation. Journal of Educational Psychology, 116(1), 36-47.','doi.org/10.1037/edu0000811'),('STECCO (2022) Original experience-sampling data and codebook v1.0. Open Science Framework.','osf.io/bhq3p/'),('Tse, D.C.K., Lay, J.C. and Nakamura, J. (2021, online) Autonomy matters. Social Psychological and Personality Science.','doi.org/10.1177/19485506211048066')]
for j,(s,url) in enumerate(refs,1):
    for ln in simpleSplit(str(j)+'. '+s,'Helvetica',9,504):
        line(ln,44,y,9);y+=11
    line('https://'+url,55,y,9,'Helvetica',teal);c.linkURL('https://'+url,(53,838-y,445,852-y));y+=14
end();c.save()
