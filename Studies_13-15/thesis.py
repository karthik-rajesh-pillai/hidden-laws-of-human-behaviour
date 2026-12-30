"""Render the fixed-snapshot synthesis from verified tables."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path
import pandas as pd, numpy as np
def data(file,idx):return pd.read_csv(file+'.csv').set_index(idx.split()).sort_index()
S=data('scores','window cohort model')
C=data('contrasts','window cohort model')
B=data('benchmark','cohort model')
A=data('within','cohort model pairs minimum')
G=data('groups','cohort group')
N=pd.read_csv('null.csv')
cities=['NYC','TKY','Gowalla'];names=dict(NYC='New York',TKY='Tokyo',Gowalla='Gowalla',heldNYC='NY held users')
def pct(x):return f'{x*100:.1f}%'
def f(x):return f'{x:.3f}'
def ci(r,d=4):return f'{r.low:+.{d}f} to {r.high:+.{d}f}'
def score(city,key,w=20):return S.loc[(w,city,key)]
c=Canvas('Hidden_Laws_of_Human_Behaviour.pdf',pagesize=(595,842))
c.setTitle('Hidden Laws of Human Behaviour | Predicting departures from routine')
c.setAuthor('Research draft for Karthik Pillai')
ink='#162E40';teal='#006C67';gold='#AE4622';muted='#456070';pale='#E6F2EF';white='#FFFFFF'
def txt(x,y,s,size=11,font='Helvetica',col=ink,right=False):
    s=str(s);c.setFillColor(col);c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,842-y,s)
def rect(x,y,w,h,col):
    c.setFillColor(col);c.rect(x,842-y-h,w,h,stroke=0,fill=1)
def rule(x,y,x2,y2,col=muted,w=1):
    c.setStrokeColor(col);c.setLineWidth(w);c.line(x,842-y,x2,842-y2)
def page(n,section,title):
    global y,num
    num=n;c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
    txt(45,42,'HIDDEN LAWS OF HUMAN BEHAVIOUR',9,'Helvetica-Bold',teal)
    txt(550,42,section.upper(),9,'Helvetica-Bold',teal,True)
    rule(45,54,550,54,'#ABC6C5',.65)
    fs=min(26,505*26/stringWidth(title,'Times-Bold',26))
    txt(45,95,title,fs,'Times-Bold');y=129
def para(s):
    global y
    for t in simpleSplit(s,'Times-Roman',12,501):
        txt(45,y,t,12,'Times-Roman');y+=15.5
    y+=10
def sub(s):
    global y
    y+=6;txt(45,y,s,13,'Helvetica-Bold',teal);y+=23
def note(s):
    global y
    for t in simpleSplit(s,'Helvetica',9.5,499):
        txt(45,y,t,9.5,'Helvetica',muted);y+=12.5
    y+=11
def box(s):
    global y
    lines=simpleSplit(s,'Times-Bold',13,469);h=19+17*len(lines)
    rect(45,y-12,505,h,pale);rect(45,y-12,3,h,teal)
    for t in lines:txt(60,y+6,t,13,'Times-Bold',teal);y+=17
    y+=26
def table(rows,widths):
    global y
    assert sum(widths)==505
    for j,row in enumerate(rows):
        rect(45,y-14,505,23,ink if not j else ('#EDF4F3' if j%2 else '#F6F8F9'))
        x=45
        for v,w in zip(row,widths):
            font='Helvetica-Bold' if j==0 else 'Helvetica'
            sz=min(10,10*(w-12)/max(1,stringWidth(str(v),font,10)))
            assert sz>=8.0,(v,sz)
            txt(x+6,y+1,v,sz,font,white if not j else ink);x+=w
        y+=23
    y+=10
def end():
    print(num,round(y));assert y<803
    rule(45,791,550,791,'#BCD0D1',.6)
    txt(45,812,'RESEARCH DRAFT     /     29 DECEMBER 2026',8,'Helvetica-Bold',muted)
    txt(550,812,f'{num:02d}    /    20',9,'Helvetica-Bold',teal,True);c.showPage()
def bars(rows,scale,axis,fmt=f):
    global y
    for label,v,col in rows:
        txt(45,y,label,10,'Helvetica-Bold');x=185
        rect(x,y-10,300,11,'#EFF3F4');rect(x,y-10,300*v/scale,11,col)
        txt(548,y,fmt(v),10,'Helvetica-Bold',col,True);y+=23
    note(axis)
rect(0,0,595,842,ink)
txt(46,61,'COMPUTATIONAL BEHAVIOURAL SCIENCE    /    STUDIES 01-15',10,'Helvetica-Bold','#91DBCF')
txt(45,161,'Hidden Laws of',46,'Times-Bold',white);txt(45,214,'Human Behaviour',46,'Times-Bold',white)
txt(47,268,'Predicting departures from routine',23,'Times-Roman','#99E0D2')
txt(47,300,'Evidence from diaries, repeated surveys and check-in histories',14,'Times-Roman',white)
# Probability profile, never a map or an individual trajectory
cal=pd.read_csv('calibration.csv')
for i,k in enumerate(cities):
    q=cal[(cal.cohort==k)&(cal.model=='tree')]
    x0=48+i*173
    rule(x0,574,x0+132,442,'#617F8A',.8)
    points=[(x0+132*r.forecast,574-132*r.observed) for r in q.itertuples()]
    for a,b in zip(points,points[1:]):rule(*a,*b,'#8BDBCD',1.5)
    for x1,y1 in points:c.setFillColor('#DFFAF3');c.circle(x1,842-y1,2.5,fill=1,stroke=0)
    txt(x0,604,names[k],11,'Helvetica-Bold',white)
txt(48,638,'Observed versus predicted probability of visiting a venue outside recent history.',10,'Helvetica','#B8D4DC')
txt(48,654,'Each point represents a forecast band. The diagonal indicates perfect calibration.',10,'Helvetica','#B8D4DC')
rule(46,703,550,703,'#6A9199')
txt(46,739,'Prepared for Karthik Pillai',18,'Times-Bold',white)
txt(46,768,'AI-assisted research draft    /    29 December 2026',11,'Helvetica','#B8D4DC')
c.showPage()
page(2,'Overview','Abstract')
para('Can a model tell when someone will depart from a familiar pattern? Across fifteen linked studies, we distinguish three outcomes that are easily confused: repeating a category, returning after an interruption and selecting a venue outside recent history. We also ask whether a model that ranks people well can identify unusual moments for an individual.')
para('In US activity diaries, accounting for location reduced the predictive gain from recent activity order by 76.5%. In German student surveys, activity categories reappeared more often than personal routines suggested after a gap. A later US replication found that returns at later switches persisted, but a near cancellation between early and later returns did not.')
para('For the final three studies, we trained models on earlier New York check-ins and evaluated 662,031 forecasts across later New York observations, Tokyo and a separate Gowalla sample. The boosted model achieved pooled areas under the ROC curve of 0.717, 0.719 and 0.779. Its advantage in log loss over a rolling personal benchmark was small in New York and larger on the external platform.')
para('Within-person ranking depended on the spacing of the predictions being compared. For users with at least 100 test forecasts, mean AUC for nearby pairs ranged from 0.509 to 0.543. For pairs separated by more than 40 check-ins, it ranged from 0.571 to 0.635. A simulation shows why a rolling score can be misleading even with independent outcomes.')
box('The evidence supports modest prediction of recorded deviations. It does not establish a universal behavioural law or identify the moment someone decides to break a habit.')
sub('Reading guide')
for a,b,n in [('I','Questions, prior research and data','03-04'),('II','Evidence from Studies 01-12','05-08'),('III','Prediction and international transfer, Studies 13-14','09-13'),('IV','A shared probability model, Study 15','14-15'),('V','Interpretation, limitations and reproduction','16-18'),('VI','References and source register','19-20')]:
    txt(45,y,a,10,'Helvetica-Bold',teal);txt(82,y,b,11);txt(548,y,n,10,'Helvetica-Bold',teal,True);y+=23
end()
page(3,'I   /   Research questions','What counts as a departure from routine?')
para('Consider a person who checks in at the same café every morning. A new café might signal exploration, a work meeting or simply the first time the person chose to log a familiar place. A record of movement contains evidence about past choices, but it rarely contains the reason behind them.')
sub('1.1   Prior research')
para('Song et al. (2010a) studied limits on predictability in human mobility. Their entropy-based bound concerns a particular representation of location sequences. Our task is binary and uses sparse check-ins. The metrics below cannot be interpreted as a replication of that bound.')
para('Models of exploration and preferential return link past visits to future choices (Song et al., 2010b). Barbosa et al. (2015) studied the role of recency. McInerney et al. (2013) directly studied departures from routine. Predicting an unusual visit is therefore an established research question. Here we compare evaluation methods and examine whether the conclusions transfer.')
para('A related literature asks whether people resume unfinished tasks. Ghibellini and Meier (2025) distinguish behavioural resumption from memory for a task. Our diaries do not establish that an activity was unfinished. We therefore define return in terms of recorded categories or places and avoid inferring psychological tension.')
sub('1.2   Three questions')
para('First, does information about sequence order improve a forecast beyond the clock, location and the person’s recent history? Second, do those gains persist when we change the population, platform or time period? Third, does separating an opportunity to change from the next recorded choice improve prediction or mainly help interpretation?')
sub('1.3   Research contribution')
para('We apply a common evaluation strategy to several scales of behaviour. The central methodological contribution is a comparison of pooled and within-person rankings, accompanied by an independent-outcomes control and an explicit test of the spacing between prediction pairs. The analysis also reports where a proposed mechanism fails.')
note('The project name states the motivating question. This is an exploratory research manuscript. It is not a peer-reviewed publication, a claim of scientific priority or an approved university submission.')
end()
page(4,'I   /   Evidence base','Which data can answer which question?')
table([['Source','Observations used or screened','Unit'],['US ATUS, 2003-19 and 2021-25','250,172 diaries','Person-day'],['STECCO, Germany, 2021','11,562 daytime records','Survey interval'],['Divvy and Citi Bike, 2024','1,670,963 rides in Study 10','Trip'],['CollegeMsg','59,835 messages','Message event'],['Foursquare, New York','227,428 raw check-ins','User and venue'],['Foursquare, Tokyo','573,703 raw check-ins','User and venue'],['Gowalla','1,277,949 sampled check-ins','User and venue']],[199,192,114])
note('Counts describe the starting samples at different stages. They must not be added as independent people or replications. The same diaries and trips support multiple analyses.')
sub('2.1   Cross-sections and repeated observations')
para('The American Time Use Survey (ATUS) provides one diary per respondent, with activity, timing and context (BLS, 2026a). It supports within-day prediction. It cannot track how a person’s habits form over months. STECCO follows students across repeated survey windows, with less detail about exact transitions (Neubauer and Schmiedek, 2024).')
para('The check-in files contain longer histories. Foursquare data were obtained through Netzschleuder (Yang et al., 2015). We read user, venue and time fields only. On Gowalla we read the corresponding columns from the public check-in file (Cho et al., 2011). We sampled Gowalla users with a fixed probability of 0.20, retaining their sequences together.')
sub('2.2   What counts as independent evidence')
para('The later ATUS years were reserved until Study 09. Subsequent analyses of those years are exploratory. Tokyo tests a model fitted in New York on another city in another country. Gowalla tests another platform from an earlier era. Neither constitutes a random sample of a country.')
para('We use the bike and messaging files only to study measurement. An automatically logged trip does not verify the contents of someone else’s diary. The distinction is important because timing enters both the outcome definition and the predictors.')
end()
page(5,'II   /   Studies 01-04','How much does the previous activity tell us?')
sub('3.1   A prediction at an activity boundary')
para('Study 01 predicted the next broad activity at the end of an episode. Models trained on 2003-2015 diaries were evaluated on 667,991 transitions from 2016-2019. Top-choice accuracy rose from 38.84% to 42.90% when the preceding category was included. A repetition such as work, lunch, work was one source of this gain.')
para('Study 02 merged consecutive identical categories and compared sixteen possible alternatives to the current activity. We estimated historical frequencies through 2012 and fitted boosted candidate models on 100,000 transitions from 2013-2015. In 566,332 later transitions, adding order information to a frequency model increased accuracy from 45.45% to 47.22%.')
sub('3.2   Conditioning on setting')
bars([('No setting',.05747,ink),('Current setting',.02516,teal),('Both settings',.01352,gold)],.06,'Figure 1. Study 03 reduction in log loss from adding recent order, in bits per transition. Bars run from zero to 0.06. Both settings means the current and preceding activity locations.',lambda v:f'{v:.4f}')
para('With both settings available, the extra value of recent order fell by 76.5% (diary bootstrap 95% interval 75.2% to 77.8%). Order retained some predictive information. This is an attenuation in a model comparison. It does not identify location as a causal mediator.')
sub('3.3   Control over working hours')
para('Study 04 linked the 2017-2018 Leave and Job Flexibilities Module (BLS, 2019) to the diary model. After balancing occupation, employment intensity, presence of children and weekend status, workers reporting flexible schedules had 0.0527 bits more prediction error per transition (replicate-weight interval 0.0234 to 0.0821, 10,018 diaries).')
para('An unadjusted difference in first-choice accuracy was less precise. A model can be less confident in a person’s schedule without changing its top guess. This is why the later studies emphasise the quality of probability forecasts.')
end()
page(6,'II   /   Studies 05-07','Returning to study after a gap')
para('The STECCO study followed 321 students in the original daytime file across two seven-day blocks (STECCO, 2022). An observation describes an interval. A student can report several activities. We treated a match as overlap in any of six named study categories.')
sub('4.1   Motivation and category recurrence')
para('Study 05 compared different intervals for the same student. Across 4,016 repeated pairs, a one-point increase in interest on a seven-point scale was associated with a 0.75 percentage point increase in subsequent study (95% interval -0.42 to +1.92). The obligation estimate was +0.14 points (-0.71 to +0.99). Neither result clearly separated from zero.')
para('Study 06 asked which activity appeared when study resumed. After a non-study interval, 125 of 198 matched sequences shared a starting category. The observed 63.1% exceeded the average of 51.3% at that student’s same survey slot on other study days by 11.9 points (student bootstrap interval 5.6 to 18.4). The reference could include later days. It was descriptive.')
sub('4.2   Why the denominator matters')
table([['Middle report','Sequences','Study again','Match if studying','Match overall'],['Non-study','497','41.9%','61.5%','25.8%'],['Different category','300','74.7%','37.5%','28.0%'],['Original present','1,476','74.5%','78.6%','58.6%']],[124,82,86,119,94])
note('Study 07. Eligible same-day triples without the other-day matching requirement. The product of the middle two percentages gives the last column before rounding.')
para('Students who studied again after a gap often picked up the original category. But only 41.9% studied again at the final survey. The overall gap-minus-switch difference was -2.2 points (-9.0 to +4.3). Selecting only students who returned changes the scientific question.')
sub('4.3   How long did the association last?')
para('When comparison days also excluded the starting category in the intervening reports, the excess return was 9.0 points after one absence and 0.5 after two. The difference was 8.5 points (3.7 to 13.3). Longer absences exclude early returners, so this cannot identify a memory lifetime. Older history brought essentially no overall log-loss gain across 9,420 later binary predictions.')
end()
page(7,'II   /   Studies 08-09','An apparent balance fails to replicate')
para('We next held elapsed time fixed. Starting at the end of a broad US activity, we required three hours without that category and a complete further hour of observation. A spell is a continuous stretch in one category. We compared one with exactly seven intervening spells, including the spell under way at three hours.')
para('We matched on starting and current category, clock hour and weekend status. Matched cells contributed in proportion to AB divided by A plus B, where A and B were the survey-weighted group totals. The outcome was the first return during minutes 1 through 60 after the waiting period.')
sub('5.1   Seven spells minus one, in percentage points')
table([['First return','2003-2019','2021-2025','Later 95% interval'],['At the first switch','-1.93','-0.27','-1.28 to +0.74'],['After another switch','+1.85','+1.98','+1.26 to +2.69'],['Total','-0.08','+1.70','+0.49 to +2.92']],[161,95,95,154])
note('414,061 historical and 60,809 later matched sequences. The last column uses all 160 BLS replicate weights (BLS, 2026b). Each period uses its own overlap weights.')
para('Study 09 required both component intervals to exclude zero in the anticipated directions. Only the later component passed. Its point estimate was positive in every later year. The total diary-cluster 90% interval, +0.93 to +2.48 points, also failed our preselected equivalence margin of plus or minus one point.')
para('When the activity and time mix was balanced jointly across periods, the first-switch difference changed by +1.58 points and the later difference by -0.01. The 2025 shutdown interrupted survey collection (BLS, 2026c). Excluding that year left an overall gap of +1.22 points.')
sub('5.2   An endpoint that changes the story')
para('Through minute 59, the historical seven-spell group led by 1.77 points. Adding minute 60 reduced that gap to -0.08. The later sample also showed a large last-minute drop, from +3.47 to +1.70 points. The one-hour cutoff was fixed before the replication. Inspecting minute 59 was a follow-up diagnostic.')
box('The positive later-return component survived. The claim that the two routes generally cancel did not.')
end()
page(8,'II   /   Studies 10-12','Recorded time can shape the result')
sub('6.1   Different ways to observe time')
para('In 567,345 classified ATUS transitions, 52.42% by survey weight fell at minutes 00, 15, 30 or 45. The share ranged from 6.51% to 6.75% in bike events and university messages (Citi Bike, n.d., Divvy, n.d., Panzarasa et al., 2009). These comparisons cannot quantify memory error because neither the events nor the populations are paired.')
para('Study 11 used the ATUS entry-method field. When an episode began off a quarter-hour, only one of two outcomes could occur. A round finish and an elapsed duration divisible by 15 are mathematically incompatible given that start.')
table([['Entry method','Round clock finish','Round elapsed duration'],['Duration entered','13.15%','60.49%'],['Stop time entered','85.40%','5.33%']],[164,153,188])
note('2021-2025. Matched within diary and broad activity category, 48,450 records from 11,894 diaries. The methods describe different episodes, and the choice of method was not randomised.')
para('Of 259 four-hour returns starting away from a five-minute clock mark, 255 had only duration entries between the exit and return. A single intervening record accounted for the entire net excess relative to minutes 195, 210 and 225. Against minutes 230 and 235, longer sequences also contributed.')
sub('6.2   A controlled measurement experiment')
para('Study 12 imposed known rounding on logged trips. We estimated the mixture of one-, five- and fifteen-minute grids and combined plausible durations with Chicago reference frequencies, adapting ideas from the literature on heaping (Heitjan and Rubin, 1990, Wang and Heitjan, 2008).')
para('The posterior median reduced individual mean absolute error by 12.8% on later Chicago trips and 24.1% on JC trips. In JC, however, replacing each time with one median increased total variation distance from 0.247 to 0.257. Pooling probabilities reduced it to 0.063. Correction harmed both systems when reporting precision depended on trip length.')
box('These results constrain interpretation. They do not justify editing real diary times with a model trained on simulated rounding.')
end()
page(9,'III   /   Study 13','Forecasting a departure from recent history')
sub('7.1   The label has to be knowable in advance')
para('After check-in t, let W(t) be the set of distinct venue identifiers in the last 20 recorded events, including t. The outcome Y(t+1) is one if the next venue is absent from W(t), and zero otherwise. A venue visited 21 events ago may count as outside even if it is familiar. A missing check-in may change the label.')
box('Example with a shorter window. After A, B, A, C, a visit to C is a repeat. B is a return. D is outside the window. Only D is positive in the binary forecast.')
sub('7.2   Entropy and the history benchmark')
para('For each venue j in the window, p(j) is its count divided by the window length w. We use normalised Shannon entropy, H = -sum p(j) log p(j) / log w (Shannon, 1948). One venue gives zero. A different venue at every event gives one. This is a diversity measure. It discards the order of events and is not an entropy rate.')
para('The history benchmark is logistic regression on the fraction of the previous 20 events that were outside their own preceding 20-event windows. It is available only after 40 check-ins. The richer model adds diversity, recent four-event novelty, current and preceding novelty, recurrence counts, lag since the current venue, repeats and history length.')
para('Timing variables include the logarithm of one plus the previous gap in minutes, similar summaries across four and nineteen gaps and an indicator for a gap of at least 24 hours. These describe time already observed. The future gap never enters the model.')
sub('7.3   Training and leakage controls')
para('We removed all same-user timestamp ties, ordered each history by UTC and retained repeated venue visits. The New York training set contains 127,320 forecasts from 1,034 users whose target events precede 1 November 2012. Testing starts when the current event reaches that date. A pair spanning the cutoff enters neither set.')
para('Fitted parameters remain fixed. As each new check-in becomes observable, it can update the following forecast. Inputs exclude identity, coordinates, venue names and destination metadata. Results are aggregate. A separate test excludes a seeded fifth of New York users from fitting.')
end()
page(10,'III   /   Study 13','What adds predictive information?')
sub('8.1   New York, later check-ins')
para('In 55,288 later forecasts from 920 users, 55.8% of next check-ins fell outside recent history. The table reports binary log loss in natural-log units and area under the receiver operating characteristic curve (AUC). Lower loss is better. AUC describes how often a positive event receives a higher score than a negative one, awarding half credit to ties.')
table([['Model','Log loss','AUC','Gain vs history']]+[[label,f'{v.loss:.5f}',f(v.auc),f'{v.gain:+.5f}'] for label,v in [(title,score('NYC',k)) for title,k in [('Training prevalence','constant'),('Entropy only','entropy'),('History benchmark','history'),('History and entropy','combined'),('Sequence without timing','sequence'),('Direct logistic','direct'),('Two-stage logistic','factor'),('Boosted trees','tree')]]],[205,98,78,124])
para('The entropy-only model was better than a constant forecast. Yet adding entropy to recent novelty frequency changed log loss by only 0.000004. This weak incremental result matters because the raw association looks large.')
sub('8.2   Observed outside rates by recent diversity')
bars([('H below 0.60',G.loc[('NYC','lowEntropy')].outside,ink),('H at least 0.90',G.loc[('NYC','highEntropy')].outside,teal)],1,'Figure 2. New York check-ins. Scale 0-100%. These descriptive cutoffs omit the middle group and are not validated decision thresholds.',pct)
para('A richer boosted model reduced loss by 0.00494 nats per forecast versus history (95% interval 0.00332 to 0.00656). It also gained 0.00737 on 11,294 forecasts from 182 users held out from fitting. That subset overlaps the main test and is not an additional sample.')
note('The tree model uses 70 iterations, 15 leaves at most, 150 observations per leaf at minimum and L2 regularisation of 2. Hyperparameters were fixed for these fits. For clarity, a gain of 0.00494 nats is about a 0.8% reduction from the New York history loss.')
end()
page(11,'III   /   Study 14','Does the New York model travel?')
para('Tokyo observations were scored from the same UTC cutoff without local refitting. The separate Gowalla test starts 1 July 2010 and ends in October 2010. This is a backwards-in-calendar transfer test using an older platform. Its users are a reproducibly sampled subset of the original file, not a particular national population.')
sub('9.1   Boosted model, 20-event window')
table([['Cohort','Forecasts','Users','Observed','Predicted','AUC']]+[[names[k],f'{int(v.n):,}',f'{int(v.users):,}',pct(v.observed),pct(v.predicted),f(v.auc)] for k,v in [(k,score(k,'tree')) for k in cities]],[104,91,69,84,90,67])
table([['Cohort','Gain vs history','95% interval','Equal-user gain']]+[[names[k],f'{v.gain:.5f}',ci(v,5),f'{v.equal_gain:.5f}'] for k,v in [(k,score(k,'tree')) for k in cities]],[106,107,170,122])
para('The loss improvement transferred in all three cohorts. The largest pooled AUC occurred on Gowalla, where average predicted risk was about four percentage points too low. A model can rank cases well while systematically understating their absolute probability.')
sub('9.2   What if recent history means a different window?')
table([['Direct model gain','10 events','20 events','40 events']]+[[names[k]]+[f'{score(k,"direct",w).gain:+.5f}' for w in [10,20,40]] for k in cities],[160,115,115,115])
para('The New York 10-event interval included zero. At 40 events, all cohorts had positive direct-model gains. Changing the window changes both the target and the eligible sample. The 40-event analysis requires 80 past visits, excluding shorter records. It does not establish an optimal memory length.')
sub('9.3   An effect that changed direction')
para('After a recorded gap of at least a day, outside rates were higher than after shorter gaps in New York (57.9% versus 54.8%) and Tokyo (58.1% versus 55.9%). Gowalla reversed the association (69.1% versus 75.1%). A logging gap is not a measured interruption to a person’s life.')
end()
page(12,'III   /   Diagnostic analysis','Predicting who is different and when')
para('A pooled AUC can compare an explorer’s outside visit with another person’s familiar visit. To ask when someone will deviate, we instead pair positive and negative events within one person. We compute AUC separately for every eligible person, then weight each person equally. This changes both the comparisons and the weights.')
sub('10.1   The same boosted forecasts, ranked differently')
table([['Cohort','Pooled','Within user','Eligible users','Pair-weighted']]+[[names[k],f(score(k,'tree').auc),f(v['mean']),f'{int(v.users):,}',f(v.pair_weighted)] for k,v in [(k,A.loc[(k,'tree','all',1)]) for k in cities]],[103,78,105,106,113])
para('The equal-user figures fall below 0.5. This does not justify reversing the predictions. Users with very short histories may contribute only a handful of pairs. An early outcome also enters the history used to score later observations. Both change the meaning of this diagnostic.')
sub('10.2   Hold the user group fixed and separate the pairs')
para('We restricted the analysis to users with at least 100 test forecasts and both pair types available. The eligible counts coincided across the three comparisons. Near pairs are at most 40 event positions apart. Far pairs are separated by more than 40. These choices followed inspection of the initial rankings.')
table([['Cohort','Users','All pairs','Near','Far','Far 95% interval']]+[[names[k],int(A.loc[(k,'tree','all',100)].users),*[f(A.loc[(k,'tree',b,100)]['mean']) for b in ['all','near','far']],ci(A.loc[(k,'tree','far',100)],3)] for k in cities],[96,62,77,62,62,146])
para('A possible interpretation is that a model recognises a different travel season more easily than an unusual stop this afternoon. That is an illustration only. Pair spacing measures recorded events, not calendar time. The observed data support a difference in ranking, not a mechanism for it.')
box('The model generalises better as a population ranking than as an alarm for an imminent departure from one person’s routine.')
note('Far pairs avoid direct overlap in the 40-event local history. Long-run user characteristics and serial dependence can remain. A same-user AUC is a retrospective comparison, not a separate real-time forecast.')
end()
page(13,'III   /   Diagnostic analysis','Why a rolling score can look backwards')
sub('11.1   A control with no predictable changes')
para('For each user we fixed a probability using only prior events at the first test forecast. We generated independent binary outcomes at that probability, using the actual test length and 20 simulated warm-up events. The score is the average of the preceding 20 simulated outcomes. We repeated the experiment 30 times.')
table([['Sequence lengths','Mean AUC','Min to max, 30 runs','Far pairs, run 1']]+[[names[k],f(q.mean()),f(q.min())+' to '+f(q.max()),f(A.loc[(k,'iid_demo','far',1)]['mean'])] for k,q in [(k,N[N.cohort==k].auc) for k in cities]],[141,90,153,121])
note('All columns use equal weight per eligible user. The min-to-max range describes simulation draws. It is not a confidence interval. The synthetic outcomes do not reproduce the venue-generation process.')
sub('11.2   A short derivation')
para('Let the next binary outcome be Y(t) and let S(t) average the preceding w outcomes. Suppose a person’s events are independent with probability p. For two different outcomes at t and t+k, with k at most w, the earlier outcome enters the later score. The later outcome cannot enter the earlier score.')
box('If Y(t) = 1 and Y(t+k) = 0, the expected positive-minus-negative score is -(1 - p) / w. With the outcomes reversed, the expected difference is -p / w.')
para('For example, if the earlier event is positive, the later score has expected value [1 + (w - 1)p] / w. The earlier score still averages p. Subtracting gives the first expression above. Beyond w, that direct contribution disappears. This calculation concerns expected score differences, not an exact AUC formula.')
sub('11.3   What the diagnostic changes')
para('A rolling forecast can be valid at the time it is made while a comparison between two forecasts is statistically dependent. Below-chance within-person ranking also appeared under independent outcomes. This is a reason to retain prospective probability loss as the main score and show ranking diagnostics separately.')
para('The simulation explains one source of distortion for the rolling benchmark. It cannot quantify how much of the boosted model’s ranking gap was caused by that mechanism.')
end()
page(14,'IV   /   Study 15','A shared model for change and return')
sub('12.1   An opportunity and a conditional choice')
para('Let X contain only information available when a forecast is issued. Let O be an event that makes the outcome possible and Y the event of interest. If Y cannot occur without O, the probability multiplication rule gives')
box('P(Y = 1 | X) = P(O = 1 | X) × P(Y = 1 | O = 1, X).')
para('This is a probability identity. Its value here is to separate two questions that otherwise collapse into the same rate. The definition of opportunity must be chosen for the particular outcome. It cannot be read off a single psychological parameter.')
table([['Application','Necessary event O','Outcome Y'],['Student surveys','Studies again','Starting type reappears'],['US diaries, direct','At least one switch','First switch returns'],['US diaries, later','At least two switches','First return at a later switch'],['Venue history','Different next venue','Outside the recent window']],[136,163,206])
para('For mutually exclusive routes, such as first and later return, add their products. The necessary events can overlap. The routes must not. In 2021-2025, 11.8% of one-spell sequences and 22.2% of seven-spell sequences had two or more subsequent switches. Their respective later-return rates conditional on enough switches were 10.3% and 14.4%.')
sub('12.2   Fitted version for venue histories')
para('For check-ins we estimated two logistic models on the same predictors. One predicts whether the next venue changes. Among changes, the other predicts whether the venue lies outside recent history. Multiplying their forecasts gives the outside probability. The next visit itself is not available to either model at scoring time.')
sub('12.3   Where measurement enters')
para('Let Z be a recorded time and T a possible underlying time. If recording adds no further outcome information once T and X are specified, average the product over T using P(T | Z, X). This assumption can fail if reporting method signals an appointment. Study 12 evaluated an explicit rounding model. The venue study instead perturbs time while keeping recorded order fixed.')
note('The three domains share a decomposition. They do not share fitted coefficients. The data do not identify an unrestricted model for unrecorded decisions or missed events.')
end()
page(15,'IV   /   Study 15','Does the decomposition improve prediction?')
sub('13.1   Same features, different probability models')
table([['Cohort','Direct loss','Two-stage','Gain','95% interval']]+[[names[k],f'{score(k,"direct").loss:.5f}',f'{score(k,"factor").loss:.5f}',f'{v.gain:+.5f}',ci(v,5)] for k,v in [(k,C.loc[(20,k,'factor')]) for k in cities]],[91,86,80,77,171])
para('Gain is direct loss minus two-stage loss. The fitted product was slightly worse in both cities. On Gowalla, the difference was close to zero and its interval included zero. The identity holds, but multiplying two estimated probabilities can compound estimation errors.')
sub('13.2   How much does timing contribute?')
table([['Cohort','Adding timing','Rounding timing','95% CI for rounding']]+[[names[k],f'{C.loc[(20,k,"direct")].gain:+.6f}',f'{v.gain:+.6f}',ci(v,6)] for k,v in [(k,C.loc[(20,k,'rounded')]) for k in cities]],[97,108,111,189])
para('The middle columns give reductions in log loss. Adding timing compares the direct model with the same sequence features without timing. Rounding compares the fitted direct model scored with rounded timestamps against its normal inputs. We rounded to the nearest 15 minutes, kept the event order fixed and permitted zero gaps.')
para('The greatest absolute effect of this rounding was about 0.00030 nats per forecast. It improved the score slightly on Gowalla. This is not the same experiment as Study 09. Moving an endpoint can change a binary label abruptly, whereas rounding an input can perturb an otherwise stable score.')
sub('13.3   A stronger personal benchmark')
para('We added the running outside rate and its difference from the recent rate to the tree. We smoothed the running rate with five initial successes and five failures.')
table([['Cohort','Personal loss','Extended tree','Gain','95% interval']]+[[names[k],f'{B.loc[(k,"personal")].loss:.4f}',f'{v.loss:.4f}',f'{v.vs_personal:.4f}',ci(v)] for k,v in [(k,B.loc[(k,'extended')]) for k in cities]],[94,96,98,64,153])
note('These additions followed inspection of the primary results and reuse the same evaluation periods.')
end()
page(16,'V   /   Interpretation','A result that depends on the comparison')
para('The main practical question is whether the model could alert someone to a change in their own routine. Model rankings look strong when a comparison can cross users. They are much less convincing for two close moments in the same person’s life. The distinction survives even when the eligible group is held fixed.')
sub('14.1   Within-person ranking at two separations')
gap=pd.read_csv('spacing.csv').query("model=='tree'").set_index('cohort')
for k in cities:
    v=A.loc[(k,'tree','near',100)]['mean'];z=A.loc[(k,'tree','far',100)]['mean']
    txt(45,y,names[k],11,'Helvetica-Bold')
    def at(q):return 173+352*(q-.48)/.19
    rule(at(.48),y-4,at(.67),y-4,'#D6E2E4',1)
    rule(at(.5),y-14,at(.5),y+6,muted,.9)
    rule(at(v),y-4,at(z),y-4,teal,2)
    for pos,co,dx in [(v,gold,-32),(z,teal,8)]:
        c.setFillColor(co);c.circle(at(pos),842-y+4,4.1,fill=1,stroke=0)
        txt(at(pos)+dx,y+14,f(pos),9,'Helvetica-Bold',co)
    y+=43
note('Figure 3. Orange denotes pairs at most 40 events apart. Green denotes more than 40. Axes span 0.48 to 0.67. Ticks mark 0.50. The sample is restricted to people with at least 100 test forecasts.')
table([['Paired contrast','Users','Far minus near','95% interval']]+[[names[k],int(v.users),f'{v.gain:+.3f}',ci(v,3)] for k,v in gap.iterrows()],[140,78,133,154])
para('The figure shows differences in ranking at different separations. It does not show that the model can forecast forty visits ahead. Both scores are one-event-ahead forecasts made at their own points in time. This distinction is essential for interpreting the result.')
sub('14.2   What transferred and what did not')
para('Both richer logistic and boosted models improved average loss over recent frequency in the primary window across the three test cohorts. The direction of the pause association, the absolute calibration and the magnitudes of the effects did not transfer uniformly. Country, city, calendar period and platform cannot be separated by this design.')
para('These results support prediction of recorded choices at the group level. They give little support for a claim that a model can anticipate a particular person’s spontaneous decision at a particular moment.')
end()
page(17,'V   /   Discussion','Boundaries of the evidence')
sub('15.1   Observation is selective')
para('A service can record a check-in only when someone chooses to register a visit. A home, a familiar commute and an unusual restaurant may have different probabilities of being logged. Uniform sampling of users cannot undo selective recording. A check-in gap may reflect platform use, travel or missing data.')
para('Users also need enough history to qualify. Requiring 100 test forecasts makes the spacing diagnostic cleaner, but selects a much more active group. Its 123 New York users represent only part of the 920 people in that test. Generalisation to casual users remains unresolved.')
sub('15.2   What we did not measure')
para('A habit is more than a repeated venue. We did not observe automaticity, intention, stress, regret or reasons for changing plans. The analysis can describe how a pattern begins and ends in a log. It cannot date the formation or extinction of a psychological habit. We did not build an individual decision alarm or a system for tracking people.')
sub('15.3   What would be a stronger test?')
para('Recruit consenting participants in several settings and record planned activities before they occur. Let them annotate whether a change was intended. Collect independent timestamps for the same episodes, use predeclared time windows and keep the final city or cohort for one evaluation. Distinguish a missing observation from an actual change.')
para('Before seeing outcomes, choose a minimum useful improvement over personal history and define how many false alerts would be acceptable. Report the effect on prospective log loss and compare same-person rankings with and without shared history. A useful model must improve decisions under the stated costs, not merely produce a measurable difference.')
sub('15.4   Conclusion')
box('Frequency and recent order carry transferable information about recorded routines. How much depends on context, the measurement process and which pairs of events are compared. The two-stage framework explains those distinctions better than it improves forecast accuracy.')
note('No individual intervention follows from these group-level analyses. All claims of first discovery, universal validity or causal explanation remain unestablished.')
end()
page(18,'V   /   Technical appendix','Reproduction and statistical checks')
sub('A.1   Data flow')
para('The companion archive separates the twelve earlier studies from the new analysis. The source manifests identify public downloads by checksum. Only aggregate tables, scripts and documentation are bundled. Earlier scripts retain their original filenames and relative paths. The paper can be rendered from saved aggregates without downloading the source records.')
table([['Stage','New York','Tokyo','Gowalla'],['Raw events in source','227,428','573,703','6,442,892'],['After user sampling','227,428','573,703','1,277,949'],['After removing time ties','226,814','572,346','1,277,775'],['Eligible test events','55,288','188,763','417,980'],['Eligible test users','920','2,109','6,321']],[196,100,96,113])
note('The Gowalla file contains 107,092 users with check-ins. The sampled subset contains 21,592 users before eligibility rules. We did not use the friendship graph. Data source links appear on pages 19-20.')
sub('A.2   Scoring and uncertainty')
para('Binary log loss is the mean negative natural logarithm of the probability assigned to the observed outcome (Gneiting and Raftery, 2007). The Brier score is the mean squared probability error. The audit tables contain these scores, group rates and calibration by intervals of width 0.1. The earlier multiclass studies use bits where specified.')
para('For a paired loss contrast, subtract each event’s model loss from the reference loss. Centre these differences at their mean and sum within each user. The square root of the sum of squared user contributions divided by the event count estimates the standard error. We use approximate 95% normal intervals conditional on training. Paired AUC comparisons use the standard error of the user differences.')
sub('A.3   Analysis status')
para('The internal protocol preceded model scoring. It was not publicly registered. The longer personal baseline, time-spacing audit, independent simulation and enhanced tree followed inspection. The intervals do not adjust for multiple testing, common calendar shocks or uncertainty from retraining. The earlier working papers describe their own sampling and weighting methods.')
note('Prepared with AI assistance for research review. The author should check all interpretations and any institutional disclosure requirements before academic submission.')
end()
def refs(items):
    global y
    for i,(ref,url) in enumerate(items):
        for st in simpleSplit(ref,'Times-Roman',11.3,495):
            txt(45,y,st,11.3,'Times-Roman');y+=14
        txt(45,y,url,9,'Helvetica',teal);c.linkURL('https://'+url,(45,840-y,45+stringWidth(url,'Helvetica',9),853-y));y+=24
page(19,'VI   /   Bibliography','References and data sources, A-M')
refs([
('Barbosa, H., de Lima-Neto, F. B., Evsukoff, A. and Menezes, R. (2015). The effect of recency to human mobility. EPJ Data Science, 4, 21.','doi.org/10.1140/epjds/s13688-015-0059-8'),
('Bureau of Labor Statistics (2019). American Time Use Survey 2017-2018 Leave and Job Flexibilities Module microdata files. US Department of Labor.','www.bls.gov/tus/data/lvdatafiles-1718.htm'),
('Bureau of Labor Statistics (2026a). American Time Use Survey 2003-2025 multi-year microdata. Activity, respondent and replicate weights files and interview data dictionary.','www.bls.gov/tus/data/datafiles-0325.htm'),
('Bureau of Labor Statistics (2026b). American Time Use Survey User’s Guide. Weighting, sampling error and variance estimation.','www.bls.gov/tus/atususersguide.pdf'),
('Bureau of Labor Statistics (2026c). Federal Government Shutdown: 2025 American Time Use Survey. Missing collection dates and weighting.','www.bls.gov/tus/notices/2026/october2025shutdown.htm'),
('Cho, E., Myers, S. A. and Leskovec, J. (2011). Friendship and mobility: user movement in location-based social networks. Proceedings of the 17th ACM SIGKDD Conference, 1082-1090.','doi.org/10.1145/2020408.2020579'),
('Citi Bike (n.d.). System data. JC trip history files, September and October 2024.','citibikenyc.com/system-data'),
('Divvy (n.d.). Divvy data. Chicago-area trip files, September and October 2024.','divvybikes.com/system-data'),
('Ghibellini, R. and Meier, B. (2025). Interruption, recall and resumption: a meta-analysis of the Zeigarnik and Ovsiankina effects. Humanities and Social Sciences Communications, 12.','doi.org/10.1057/s41599-025-05000-w'),
('Gneiting, T. and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association, 102, 359-378.','doi.org/10.1198/016214506000001437'),
('Heitjan, D. F. and Rubin, D. B. (1990). Inference from coarse data via multiple imputation with application to age heaping. Journal of the American Statistical Association, 85, 304-314.','doi.org/10.1080/01621459.1990.10476202'),
('McInerney, J., Stein, S., Rogers, A. and Jennings, N. R. (2013). Breaking the habit: measuring and predicting departures from routine in individual human mobility. Pervasive and Mobile Computing, 9, 808-822.','doi.org/10.1016/j.pmcj.2013.07.016')])
end()
page(20,'VI   /   Bibliography','References and data sources, N-Y')
refs([
('Netzschleuder (n.d.). Foursquare check-ins in New York and Tokyo (2012-2013). NYC and TKY edge lists derived from the data of Yang et al. (2015).','networks.skewed.de/net/foursquare_nyc_tokyo'),
('Neubauer, A. B. and Schmiedek, F. (2024). Approaching academic adjustment on multiple time scales. Zeitschrift für Erziehungswissenschaft, 27, 147-168.','doi.org/10.1007/s11618-023-01182-8'),
('Panzarasa, P., Opsahl, T. and Carley, K. M. (2009). Patterns and dynamics of users’ behavior and interaction: Network analysis of an online community. Journal of the American Society for Information Science and Technology, 60, 911-932.','doi.org/10.1002/asi.21015'),
('Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal, 27, 379-423. First instalment.','doi.org/10.1002/j.1538-7305.1948.tb01338.x'),
('Song, C., Qu, Z., Blumm, N. and Barabási, A.-L. (2010a). Limits of predictability in human mobility. Science, 327, 1018-1021.','doi.org/10.1126/science.1177170'),
('Song, C., Koren, T., Wang, P. and Barabási, A.-L. (2010b). Modelling the scaling properties of human mobility. Nature Physics, 6, 818-823.','doi.org/10.1038/nphys1760'),
('Stanford Network Analysis Project (n.d.). CollegeMsg temporal network. University messaging data.','snap.stanford.edu/data/CollegeMsg.html'),
('Stanford Network Analysis Project (n.d.). Gowalla check-ins. Only the check-in file was analysed.','snap.stanford.edu/data/loc-Gowalla.html'),
('STECCO (2022). Experience sampling data and codebook, version 1.0. Original daytime survey file gnxw7, codebook csfwg. Open Science Framework.','osf.io/bhq3p/'),
('Wang, H. and Heitjan, D. F. (2008). Modeling heaping in self-reported cigarette counts. Statistics in Medicine, 27, 3789-3804.','doi.org/10.1002/sim.3281'),
('Yang, D., Zhang, D., Zheng, V. W. and Yu, Z. (2015). Modeling user activity preference by leveraging user spatial temporal characteristics in LBSNs. IEEE Transactions on Systems, Man, and Cybernetics: Systems, 45, 129-142.','doi.org/10.1109/TSMC.2014.2327053')])
end()
c.save()
