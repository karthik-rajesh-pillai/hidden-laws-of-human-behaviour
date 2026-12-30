from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_10.pdf',pagesize=(595,842))
c.setTitle('On the quarter hour')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  10',44,43,10,'Helvetica-Bold',teal)
    line('29 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY STUDY        /     CLOCK TIMING                                         '+str(i)+'   /   6',44,813,10,'Helvetica',teal)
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
r=pd.read_csv('ratios.csv').set_index(['source','part','centre','metric'])
def result(src,centre='quarter',metric='local',part='all'):return r.loc[(src,part,centre,metric)]
def interval(row):return f'{row.low:.3f} to {row.high:.3f}'
page(1,'On the quarter hour')
sub('How much of a daily routine is visible in the way we record it?')
para('Study 09 found that including a single minute could erase an apparent difference in returns to an activity. We investigated two explanations. People might organise their lives around clock boundaries, or those boundaries might be particularly common in the times people report.')
sub('Abstract')
para('Of 567,345 classified changes in US time diaries, 52.42% by survey weight occurred in one of four minutes each hour. The corresponding share in bike-share departures, arrivals and university messages ranged from 6.51% to 6.75%. The diary concentration persisted when we narrowed the comparison to cycling.')
para('A more gradual pattern appeared in bike-share data. In Chicago, rides ended 5.27% more often in the five minutes before the hour than in the first five minutes of the hour. This is a relative count difference between two windows, independent of whether a single minute shows a spike.')
sub('Figure 1    /    Events recorded at minutes 00, 15, 30 or 45')
for name,src in [('All diary changes','ATUS'),('Diary cycling starts','Diary bike start'),('Diary cycling ends','Diary bike end'),('Divvy starts','Divvy start'),('Divvy ends','Divvy end'),('Citi Bike starts','Citi start'),('Citi Bike ends','Citi end'),('Messages','Messages')]:
    v=result(src).share
    line(name,44,y,10,'Helvetica-Bold')
    c.setFillColor(ink if src.startswith(('Diary','ATUS')) else teal);c.rect(179,842-y-3,v*525,12,stroke=0,fill=1)
    line(f'{100*v:.2f}%',186+v*525,y,10,'Helvetica-Bold')
    y+=23
y+=8
para('Bars start at zero. Four minutes out of sixty occupy 6.67% of an hour. That is a reference for a uniform distribution, not an assumption about how people should behave.')
para('These sources describe different populations and events. They support a caution about interpreting diary times literally. They cannot assign a percentage of the diary spike to reporting error.')
end()
page(2,'Study design and data')
sub('1   /   What we counted')
table([['Source','Period','Records analysed'],['US time diaries','2021-2025','567,345 changes'],['Cycling subset of diaries','2021-2025','342 trips'],['Divvy, Chicago area','Sep-Oct 2024','1,437,113 rides'],['Citi Bike, JC files','Sep-Oct 2024','233,850 rides'],['CollegeMsg','193 observed UTC dates','59,835 messages']],[51,235,404])
para('In American Time Use Survey diaries, we merged consecutive activities in the same broad category and excluded transitions touching unclassified time. We used each respondent’s final survey weight. The subset of 39,581 diaries with eligible changes contributes multiple observations per person (BLS, 2026).')
para('The bike-share systems provide operational timestamps (Citi Bike, n.d., Divvy, n.d.). We retained unique rides starting in the two selected months with an end strictly after the start. These checks removed 444 Divvy and 15 Citi Bike rows. Each ride supplies a start and an end. We use the clock as recorded.')
para('The CollegeMsg network records a timestamp for each message on a university platform (Panzarasa et al., 2009, SNAP, n.d.). We converted Unix timestamps to UTC and used no message content. The data offer a comparison with a different activity, outside transportation.')
sub('2   /   Measurement')
para('We counted an event at 08:15:42 in minute 15. Our primary ratio compares the count in the four quarter-hour minutes against the average count at offsets of one and two minutes on either side. A value of one means that the boundary minutes look like their neighbours. A second ratio uses offsets of five and ten minutes.')
para('We also compared minutes -5 to -1 against 0 to +4 at each boundary. For a ratio of totals X/Y, the estimated variance sums squared cluster residuals (Xg minus ratio times Yg), divided by Y squared. We report approximate 95% normal intervals.')
sub('3   /   Scope of inference')
para('Clusters are diaries, message dates or ride start dates. Ride starts and ends stay paired. These intervals omit full ATUS survey-design effects, dependence across days and platform selection. The internal plan preceded these estimates. The diary cycling subset and five-minute origin exclusions were later checks.')
end()
page(3,'The spike is concentrated in diaries')
sub('4   /   Local comparison at a quarter-hour')
def summary(src):
    a=result(src)
    return [src,f'{100*a.share:.2f}%',f'{a.ratio:.3f}',interval(a),f"{result(src,metric='five').ratio:.3f}"]
table([['Source','Share','Local ratio','95% interval','5/10 ratio']]+[summary(src) for src in ['ATUS','Divvy start','Divvy end','Citi start','Citi end','Messages']],[51,166,250,339,475])
para('With near neighbours as the baseline, diary changes were 38.35 times as frequent at the boundary. Using other multiples of five minutes reduces that ratio to 3.29. The choice of comparison matters because the diary distribution also clusters at other round times.')
para('All five digital estimates were within 0.7% of a local ratio of one. Their intervals included one. This limits the case for a large, precisely timed spike of the kind seen in diaries. Smaller changes or broader movements across several minutes can still occur.')
sub('5   /   A closer comparison within cycling')
para('We identified travel activities with the location or transport code TEWHERE = 17, bicycle, and joined contiguous cycling records. We excluded trips already in progress at the diary boundary or extending to its end. The result was 342 stretches from 162 people.')
table([['Record source','Starts at quarter','Ends at quarter'],['ATUS bicycle travel','56.55%','33.57%'],['Divvy trips','6.58%','6.65%'],['Citi Bike trips','6.51%','6.75%']],[51,254,411])
para('Restricting the diary to cycling reduces one obvious difference between the sources. It still leaves national versus urban coverage, private versus shared bicycles, seasons and self-selection. Unlocking a bike is also different from deciding that a journey has begun.')
sub('6   /   What a paired study could resolve')
para('With consent, compare a rider’s diary and trip log for the same ride. Measure signed timestamp error and the probability that a reported start lands on a round minute when the recorded unlock does not. The present datasets have no such linkage.')
end()
page(4,'Arriving before the hour')
sub('7   /   A five-minute window reveals a different pattern')
para('An event need not happen precisely at 9 am to reflect a schedule. Someone heading to a meeting might dock a bicycle at 8:56. To capture that possibility, we compare counts during minutes 55-59 with counts during minutes 00-04 across the recorded hours.')
def before(src):
    v=result(src,'hour','before')
    return [src,f'{v.ratio:.3f}',interval(v),*[f"{result(src,'hour','before',m).ratio:.3f}" for m in ['Sep','Oct']]]
table([['Record','Before / after','95% interval','September','October']]+[before(src) for src in ['Divvy start','Divvy end','Citi start','Citi end']],[51,158,260,383,478])
para('In Chicago, the before-to-after ratio for ride endings was 1.053 in each month after rounding. The departure ratio was near one across the two months. The paired difference between the two ratios was +0.052 (95% interval +0.037 to +0.067).')
para('Citi Bike endings were also more frequent before the hour. The difference between arrival and departure ratios was smaller at +0.014, with an interval from -0.022 to +0.051. The endpoint contrast was clear only in the Divvy data.')
sub('8   /   Do other boundaries behave the same way?')
table([['Ride endings','Hour','Half hour','15 and 45','All quarters']]+[[src]+[f"{result(src,c,'before').ratio:.3f}" for c in ['hour','half','odd','quarter']] for src in ['Divvy end','Citi end']],[51,189,265,356,454])
para('The ratio was above one at the hour and half hour in both systems. At 15 and 45 minutes combined it was slightly below one. Pooling the four boundaries can hide these different patterns. A universal response to every quarter hour would be a poor description of these data.')
sub('9   /   Interpretation')
para('The published trip files do not reveal the rider’s intended arrival time. Work schedules, train connections, pricing, demand cycles or operating conditions could shape the pattern. The analysis covers only two months and does not adjust for multiple comparisons.')
end()
page(5,'Four hours later, even off the clock grid')
sub('10   /   Does elapsed duration leave a separate signature?')
para('We returned to Study 09’s 324,037 eligible sequences. For each starting activity, three hours had already passed without a return and the diary covered another full hour. We counted the first recorded return to the original category at exactly 240 elapsed minutes. Every eligible sequence remains in the denominator.')
para('If an activity ends at 10:07, a return at 14:07 is four hours later but misses every five-minute clock boundary. We used these off-grid cases to test whether a preference for quarter-hour clock times could fully describe the four-hour spike.')
e=pd.read_csv('elapsed.csv');lags=pd.read_csv('lags.csv')
def lagrow(k,name):
    a=e[(e.group==k)&(e.lag==240)].iloc[0];b=lags[(lags.group==k)&(lags.baseline=='235 230')].iloc[0]
    return [name,f'{a.eligible:,}',f'{a.returns:,}',f'{100*a.rate:.3f}%',f'{b.ratio:.2f}',f'{b.low:.2f} to {b.high:.2f}']
table([['Original end','Eligible','Returns','Rate','Ratio','95% interval']]+[lagrow(k,v) for k,v in [('all','Any minute'),('on','On quarter'),('off','Off quarter'),('off5','Off five minutes')]],[51,171,251,320,389,439])
para('Counts are unweighted. Rates use survey weights. Ratios compare minute 240 with the average of minutes 230 and 235. The last row is a subset of the off-quarter row. Its 259 returns occurred at clock minutes that were themselves off the five-minute grid.')
sub('11   /   How sensitive is the comparison?')
para('For off-five-minute starts, the ratio was 3.98 against minutes 230 and 235. It fell to 1.61 (95% interval 1.26 to 1.96) against the average of minutes 195, 210 and 225. Those alternatives are also multiples of 15 elapsed minutes. The comparisons are one-sided in time because Study 09’s follow-up stops at 240 minutes.')
sub('12   /   What follows')
para('A rule based only on returning at a round clock reading misses the off-grid result. A four-hour commitment, a rounded estimate of elapsed duration, or adding reported activity lengths could produce it. The digital data do not track returns to the same goal and cannot independently verify this four-hour effect.')
end()
page(6,'What ten studies have established')
sub('13   /   Three results worth carrying forward')
para('First, timing and totals answer different questions. In Study 08 the seven-spell and one-spell groups had similar overall return rates through four hours. In the later US diaries, Study 09 found a 1.70 percentage point advantage for seven spells. More frequent later returns persisted across both periods. The historical near-tie failed the replication test.')
para('Second, knowing more history need not improve a forecast by much. Study 09 evaluated 324,037 sequences from later years. After accounting for current duration and context, adding activity count reduced multiclass log loss by about 0.32%. This was a small exploratory gain.')
para('Third, the measurement method matters. Automatic records show little exact quarter-hour clustering in the activities studied here. The bike-share data do show a broader pattern before the hour. Within the diary, round elapsed durations remain visible even for off-grid clock times.')
sub('14   /   The remaining scientific question')
para('The project has yet to identify a universal behavioural law. A stronger study would pair logs with diaries for the same people, distinguish a task from its broad category and record intended deadlines before a task begins. It could then separate actual clock synchronisation from errors in recalled start times and durations.')
sub('References and data')
refs=[
('Bureau of Labor Statistics (2026). American Time Use Survey, 2003-2025 multi-year files and public interview data dictionary. Activity and respondent files, 2021-2025 subset.','www.bls.gov/tus/data/datafiles-0325.htm'),
('Citi Bike (n.d.). System data. JC trip histories for September and October 2024.','citibikenyc.com/system-data'),
('Divvy (n.d.). Divvy data. Chicago-area trip histories for September and October 2024.','divvybikes.com/system-data'),
('Panzarasa, P., Opsahl, T. and Carley, K. M. (2009). Patterns and dynamics of users’ behavior and interaction: Network analysis of an online community. Journal of the American Society for Information Science and Technology, 60, 911-932.','doi.org/10.1002/asi.21015'),
('Stanford Network Analysis Project (SNAP, n.d.). CollegeMsg temporal network.','snap.stanford.edu/data/CollegeMsg.html')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,9,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,298,853-y));y+=20
end()
c.save()
