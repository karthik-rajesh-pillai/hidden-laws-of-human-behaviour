from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_12.pdf',pagesize=(595,842))
c.setTitle('Recovering rounded trip times')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  12',44,43,10,'Helvetica-Bold',teal)
    line('29 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY STUDY        /     BIKE TRIPS                                           '+str(i)+'   /   6',44,813,10,'Helvetica',teal)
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
m=pd.read_csv('metrics.csv').set_index(['city','scenario','format']).sort_index()
x=pd.read_csv('extra.csv').set_index(['city','scenario'])
p=pd.read_csv('classification.csv').set_index(['city','scenario'])
def pct(v):return f'{100*v:.1f}%'
page(1,'Recovering rounded trip times')
sub('When better estimates of individual trips distort a population')
para('A trip reported as 15 minutes could have lasted exactly 15 minutes or been rounded from a shorter or longer ride. Choosing one plausible value is useful for estimating that ride. Repeating that choice across thousands of rides can leave a misleading picture of the population.')
sub('Abstract')
para('We applied simulated rounding to real bike-share logs and fitted a probability model using Chicago data. The test covered 387,209 later Chicago rides and 233,210 rides from Citi Bike’s JC files. The model reduced mean absolute duration error by 12.8% in Chicago and 24.1% in JC under the main simulation.')
para('In JC, replacing each duration with its estimated median worsened the distribution of trip lengths. Pooling all plausible durations with their probabilities instead cut distribution error by 74.4%. The model harmed individual estimates in both systems when rounding depended on trip length. These tests use artificial reporting errors. They do not validate corrections to real diaries.')
sub('Figure 1    /    Distribution error in the second system')
for label,val,color in [('Rounded observations',x.loc[('JC','main')].tv_raw,ink),('One median per trip',x.loc[('JC','main')].tv_median,gold),('Chicago history alone',x.loc[('JC','main')].tv_prior,ink),('Pooled probabilities',x.loc[('JC','main')].tv_posterior,teal)]:
    line(label,44,y,10,'Helvetica-Bold')
    c.setFillColor(color);c.rect(197,842-y-4,val*1120,14,fill=1,stroke=0)
    line(f'{val:.4f}',205+val*1120,y,10,'Helvetica-Bold',color);y+=28
para('Bars begin at zero. Total variation distance is half the sum of absolute differences between the estimated and recorded proportions at every duration. Zero means the distributions agree. A distance of 0.0633 means 6.33% of the probability mass would need to move to achieve agreement.')
sub('Scope')
para('The reference is elapsed time between recorded bike events, rounded to a whole minute. It cannot establish when a rider decided to begin or finish. No person’s diary was linked to a trip or modified.')
end()
page(2,'A benchmark with known answers')
sub('1   /   Why simulate the errors?')
para('Study 11 found that survey entries clustered around round clock times or round durations depending on how time was entered. Those diaries had no independent timestamps. We therefore start with logged trips and impose a known reporting process. This separates the question of whether a method can work from whether people actually report time this way.')
para('Earlier studies have treated rounded observations as incomplete information and modelled how values accumulate at preferred numbers (Heitjan and Rubin, 1990, Wang and Heitjan, 2008). We adapt that approach to two ways of recording a trip.')
sub('2   /   Data and separation of training from evaluation')
table([['System and dates, 2024','Trips','Purpose'],['Divvy, 1-30 September','661,775','Reference distributions'],['Divvy, 1-10 October','217,509','Estimate rounding frequencies'],['Divvy, 11-31 October','387,209','Later-period test'],['Citi Bike JC, September-October','233,210','Cross-system test']],[50,245,324])
para('The source files contained 1,437,557 Divvy and 233,865 JC records (Divvy, n.d., Citi Bike, n.d.). We deduplicated ride IDs, required classic or electric bikes and member or casual status, and retained rides with elapsed time rounding to 1-120 minutes. We excluded 171,064 Divvy and 655 JC records. Assignment uses ride start dates.')
para('Study 10 inspected the clock profiles of these sources. The split evaluates a new reconstruction task on separate records. It does not make these datasets wholly unseen. No JC trips enter training or calibration.')
sub('3   /   Main reporting experiment')
para('For each trip, randomly choose duration or stop-time entry with equal probability. Independently choose a grid of 1, 5 or 15 minutes with probabilities 40%, 35% and 25%. These are analyst-selected simulation inputs. A one-minute grid preserves the reference.')
para('A duration entry rounds elapsed minutes. A stop-time entry adds elapsed minutes to the starting clock minute, rounds the resulting time and subtracts the start. Both use the nearest grid point giving a positive duration. This minimum can inflate short rides, especially when 15 is the smallest permitted value.')
end()
page(3,'The model and its uncertainty')
sub('4   /   From a rounded report to possible durations')
para('Let T be the recorded whole-minute duration, R the simulated report, and H the starting minute for stop-time entry or zero for duration entry. Let G be the unobserved rounding grid and X the combination of bike type, membership and weekend status. The model knows the entry format and start minute. It never receives the true grid label during fitting.')
para('Within each of eight X groups we estimate a prior distribution from September Divvy counts, adding 0.5 to each minute bin. For every candidate duration and grid we calculate the report the rule would produce. A candidate gains weight only on grids consistent with the observed report.')
line('P(T = t | R, H, X)  proportional to  P(t | X) × sum over compatible grids of P(G)',49,y,12,'Times-Bold',teal);y+=23
para('Normalise over minutes 1 through 120. For calibration, expectation maximisation alternates between computing the probability of each grid for every report and averaging those probabilities across calibration trips. The largest absolute change in a mixing weight fell below 0.0000000001 after 32 iterations.')
table([['Reporting grid','Simulated share','Estimated share'],['One minute','40.00%','40.04%'],['Five minutes','35.00%','35.47%'],['Fifteen minutes','25.00%','24.49%']],[51,239,401])
sub('5   /   Three different outputs')
para('Detection flags a report when its probability of having changed numerically is at least 50%. A trip can be assigned a coarse grid and still retain its original value. Reconstruction uses the posterior median to minimise expected absolute error. Population estimation sums the full probability vectors, allocating each trip across plausible durations.')
para('The 5th and 95th percentiles form a nominal 90% range. Because whole-minute probabilities have large jumps, actual coverage can exceed 90%. With a different rounding rule it can also fall below target. These are model-based ranges for individual simulated trips.')
sub('6   /   Uncertainty in evaluation')
para('We compare absolute errors on identical rides. Approximate 95% intervals aggregate paired deviations from the average gain by ride start date. They condition on the fitted model and simulated reports. They exclude refitting, repeated riders across days and uncertainty in the assumed reporting process.')
end()
page(4,'Individual accuracy and population error')
sub('7   /   Main experiment on 620,419 test trips')
def entry(city,k):
    a=m.loc[(city,'main',k)]
    return [city+' / '+k,f'{a.raw:.3f}',f'{a.corrected:.3f}',f'{a.gain:.3f}',f'{a.lower:.3f} to {a.upper:.3f}']
table([['System / entry','Raw error','Median error','Gain','95% interval']]+[entry(city,k) for city in ['Chicago','JC'] for k in ['all','duration','stop']],[50,184,265,365,427])
para('Errors are mean absolute differences in minutes. Positive gain favours correction. The median improved 18.2% of Chicago rides and worsened 11.3%. In JC it improved 20.8% and worsened 7.2%. For the rest, absolute error was unchanged.')
para('The detection rule caught over 99.9% of altered reports in both systems. Only 76.2% of Chicago flags and 76.7% of JC flags were correct. This high sensitivity partly follows from generating errors on known grids. On trips lasting at least 30 minutes, correction increased mean error from 1.33 to 1.43 minutes in Chicago and 1.32 to 1.41 in JC.')
sub('8   /   Why keep the whole distribution?')
table([['System','Raw','Median','Prior alone','Pooled probabilities']]+[[city,*[f'{u:.4f}' for u in (v.tv_raw,v.tv_median,v.tv_prior,v.tv_posterior)]] for city,v in [(a,x.loc[(a,'main')]) for a in ['Chicago','JC']]],[50,148,221,310,401])
para('The table reports total variation distance. The prior-only baseline mixes Chicago duration profiles according to each test sample’s bike, user and weekend composition. Pooling probabilities beats that baseline in both main tests. The JC result shows that the model used information beyond simply reproducing Chicago history.')
para('The median selects a single duration even when several are plausible. Across similar reports it can repeatedly choose the same minute, creating peaks of its own. For example, among 34,086 JC trips reported as 15 minutes, the true mean was 8.20 minutes and the mean of the selected medians was 10.79 minutes.')
sub('9   /   How precise were the ranges?')
para('The nominal 90% ranges covered 97.4% of reference durations in Chicago and 97.5% in JC. Their mean upper-minus-lower widths were 6.08 and 5.82 minutes. This conservative coverage did not persist across rounding rules.')
end()
page(5,'Where correction fails')
sub('10   /   Change the reporting process, keep the model fixed')
def stress(k,name):
    row=[name]
    for city in ['Chicago','JC']:
        if k in ['unknown10','durationDependent']:
            a=x.loc[(city,k)];gain=a.raw-a['median']
        else:
            a=m.loc[(city,k,'all')];gain=a.gain
        row.extend([f'{gain:+.3f}',pct(a.coverage)])
    return row
table([['Scenario','Chicago gain','Coverage','JC gain','Coverage']]+[stress(k,name) for k,name in [('main','Main'),('light','Less rounding'),('clean','No rounding'),('ceiling','Upward only'),('unknown10','Unseen 10-minute grid'),('durationDependent','Depends on duration')]],[50,211,311,395,469])
para('Gain is the reduction in mean absolute error in minutes. Less rounding uses 80%, 15% and 5% for the one-, five- and fifteen-minute grids. Upward rounding retains the original mix. Its ranges miss more often because the fitted model expects nearest rounding. Ten upward-rounded reports outside model support used a fallback value of 120 minutes.')
para('In two added stress tests, we replaced the 15-minute grid with 10 minutes or made short trips more likely to remain unchanged. Both raised individual error in both systems. Two Chicago reports in the 10-minute test also required the fallback. Even with no rounding, the model altered 4.1% of Chicago trips and 3.1% of JC trips.')
sub('11   /   A separate behavioural classification task')
para('Among trips with both station identifiers, we estimated the chance of ending at the starting station. The reference table uses September Chicago rates by duration and context with one pseudocount per outcome. Station identifiers define the outcome only. This is a retrospective classification, since elapsed time is known only after a ride.')
table([['Test rides','Raw','Median','Pooled risk','Clean input']]+[[f'{city}  {int(a.n):,}',*[f'{v:.5f}' for v in [a.raw,a['median'],a.posterior,a.clean]]] for city,a in [(z,p.loc[(z,'main')]) for z in ['Chicago','JC']]],[50,204,277,355,463])
para('Lower log loss is better. Averaging risk across plausible durations reduced loss versus raw reports by 3.9% in Chicago and 3.6% in JC. Median-based risk did better than pooled risk in JC. With upward rounding, pooled risk worsened JC loss. Improving duration estimates does not guarantee better classification.')
end()
page(6,'Implications for human behaviour research')
sub('12   /   What this study adds')
para('The same correction can improve a typical individual estimate and make a population pattern less accurate. That matters when a research claim depends on a spike at a particular minute. A cleaned spreadsheet containing one number per episode can give a misleading impression of how often people return at that time.')
para('The experiment does not show that real diaries follow these rounding probabilities. We assigned entry format randomly, whereas respondents or interviewers may prefer a particular format for specific activities. We assumed an accurate start minute, ignored correlated errors and analysed isolated rides. Real diaries can carry an error from one activity into the next.')
sub('13   /   How to test the human question')
para('Pair a consenting participant’s next-day diary with timestamps for the same events. Randomly ask for a duration or a finish time after the event has happened. Record planned deadlines beforehand and distinguish scheduled from unscheduled activity. Compare error by assigned prompt, then evaluate any correction on participants withheld from model fitting.')
para('Until such validation, preserve the original diary records. Report how conclusions change under alternative reporting assumptions. The Study 11 four-hour finding remains a measurement question. A correction tested only on simulated errors cannot establish a human memory mechanism.')
sub('Reproducibility')
para('The archive includes the internal plan, Python model, source checksums, aggregate results and checks. The 10-minute and duration-dependent tests and prior-only baseline were added after the main run. The main tables were reproduced on rerun. No individual logs are bundled.')
sub('References')
refs=[('Citi Bike (n.d.). System data. JC trip history archives, September and October 2024.','citibikenyc.com/system-data'),('Divvy (n.d.). Divvy data. Chicago-area trip archives, September and October 2024.','divvybikes.com/system-data'),('Heitjan, D. F. and Rubin, D. B. (1990). Inference from coarse data via multiple imputation with application to age heaping. Journal of the American Statistical Association, 85(410).','doi.org/10.1080/01621459.1990.10476202'),('Wang, H. and Heitjan, D. F. (2008). Modeling heaping in self-reported cigarette counts. Statistics in Medicine, 27, 3789-3804.','doi.org/10.1002/sim.3281')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,8,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,533,853-y));y+=20
end()
c.save()
