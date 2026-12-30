from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
c=Canvas('Behaviour_Study_08.pdf',pagesize=(595,842))
c.setTitle('One activity or seven?')
ink='#162E42';teal='#007E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  08',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     ATUS 2003-19                                         '+str(i)+'   /   5',44,813,10,'Helvetica',teal)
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
p=pd.read_csv('paths.csv').set_index(['test','outcome'])
e=pd.read_csv('effects.csv').set_index(['lag','test'])
def fmt(r):return [f'{100*r.low:.2f}%',f'{100*r.high:.2f}%',f'{100*r["diff"]:+.2f}',f'{100*r.lower:+.2f} to {100*r.upper:+.2f}']
def tab(items,hi='Seven',lo='One'):
    table([['Comparison',lo,hi,'Difference','95% interval']]+[[label,*fmt(r)] for label,r in items],[50,213,281,350,431])
def methods():
    page(2,'Comparing the same three hours')
    sub('1   /   From memory experiments to time diaries')
    para('Hintzman (2004) separated elapsed time from intervening items in judgments of recency. The question here is behavioural. After equal time away, does the number of intervening activities predict a return? Following Alexander et al. (2011), we treat the count of episodes as one dimension of fragmentation. The same number can describe very different schedules.')
    sub('2   /   Eligibility before looking ahead')
    para('We linked the Activity and Respondent files of the American Time Use Survey (BLS, 2026). The 2003-2019 sample contains 4,121,283 activity records from 210,586 person-days. We checked that each diary covered 1,440 minutes, removed zero-duration rows and merged consecutive records in the same broad category. This left 3,619,949 spells, including unclassified time.')
    para('Start at the end of a classified activity. Look exactly 180 minutes ahead. Keep the sequence if that category has not returned by then, no unclassified spell occurs through follow-up and the diary continues past the next hour. A return right at the three-hour mark excludes the sequence. A return 60 minutes later counts.')
    para('The count includes the spell in progress. Reading, cooking and reading can contribute three spells if they fall in different consecutive categories. Repeated spells need not be distinct activities. We observe the first later start of the original category, which may represent a different task.')
    sub('3   /   Making the two groups comparable')
    para('We match on original category, category under way at three hours, clock hour and weekend status. Within each combination, the two groups receive the same total weight. Where their survey-weighted event totals are A and B, the combination contributes in proportion to A times B divided by A plus B. Combinations missing a group contribute nothing.')
    para('The survey weight attaches to each eligible event. People can contribute several, so these are event rates. Approximate 95% intervals aggregate weighted residuals within diaries, holding the matched cells and weights fixed. They omit full survey-design uncertainty and may be too narrow in sparse cells.')
    sub('4   /   Analysis status')
    para('We specified the main contrast and exact-seven check internally before computing results. The split into first and later returns and the backward reading of diaries followed inspection. There was no public registration or multiplicity adjustment. The reserved years remain unused.')
    end()
page(1,'One activity or seven?')
sub('How people return after three hours away')
para('Two people finish work at noon. By 3 pm neither has worked again. One has spent the entire interval on household tasks. The other has moved through seven stretches of activity. Who is more likely to work again by 4 pm?')
para('Across broad activity categories in US time diaries, the answer was almost a tie. The difference appeared when we looked at which switch brought people back.')
sub('Figure 1   /   Returns within the next hour')
line('At the first switch',45,y,10,'Helvetica-Bold',teal);line('After another switch',211,y,10,'Helvetica-Bold',gold)
y+=31
for name,col in [('One spell','low'),('Seven spells','high')]:
    line(name,45,y,11,'Helvetica-Bold')
    xx=145
    for what,color in [('first',teal),('later',gold)]:
        v=p.loc[('forward_seven',what),col];width=v*3300
        c.setFillColor(color);c.rect(xx,842-y-7,width,24,stroke=0,fill=1)
        line(f'{100*v:.2f}%',xx+7,y,10,'Helvetica-Bold','#FFFFFF');xx+=width
    line(f"{100*p.loc[('forward_seven','y'),col]:.2f}%",xx+9,y,11,'Helvetica-Bold')
    y+=37
para('Both bars begin at zero. Each percentage uses all eligible sequences in its matched group, including those with no switch. The two coloured parts add to the total before rounding.')
sub('Abstract')
para('We analysed 210,586 American Time Use Survey diaries from 2003 to 2019. After three hours without a return, the planned comparison of seven or more activity spells against one showed a small increase in next-hour recurrence of 0.47 percentage points (approximate 95% interval 0.15 to 0.79).')
para('For exactly seven versus one, the difference was -0.08 points (-0.47 to +0.30). The seven-spell group returned less often at the first switch (-1.93 points) and more often after a further switch (+1.85 points). Both patterns appeared in both historical periods. Their near cancellation depended on how the comparison was defined.')
sub('Interpretation')
para('A busy sequence can offer more opportunities to change activity. Counting returns alone obscures when they occur. The diaries identify categories, so a return to work could involve a new assignment. They cannot reveal what a person remembered or intended.')
end()
methods()
page(3,'What changes when we count switches?')
sub('5   /   The planned comparison')
para('There were 1,827,147 eligible three-hour sequences. Of these, 390,365 involved one spell and 155,859 involved seven or more. Matching retained 495,624 of those 546,224 sequences across 3,624 combinations of activity and time. The table compares seven or more with one. Differences and intervals are in percentage points.')
tab([(name,e.loc[(180,key)]) for name,key in [('Before matching','raw'),('After matching','balanced'),('Any switch in hour','opportunity'),('Return given switch*','destination')]],'Seven +')
para('* The last row restricts the analysis to sequences with a switch and matches them again. It asks whether the first switch led back to the origin. Its weights differ from the rows above, so multiplying these rows cannot recover an overall rate.')
sub('6   /   Exactly seven versus one')
para('Here we hold the comparison sample and weights fixed across all rows. The 414,061 matched sequences came from 202,128 diaries. A return at the first change and a first return later in the hour are mutually exclusive. Their probabilities add exactly to the overall return rate.')
tab([(name,p.loc[('forward_seven',key)]) for name,key in [('Any switch','move'),('First switch return','first'),('Later return','later'),('Any return','y')]])
para('For every 1,000 comparable sequences, the seven-spell group had about 19 fewer direct returns and 18 more later returns. The net difference was less than one return per 1,000. A small net estimate alone would miss the change in timing.')
sub('7   /   Why seven or more differs from exactly seven')
para('The open-ended group includes 91,532 sequences with eight or more spells. Their unadjusted return rate was 9.97%, compared with 9.01% for exactly seven. Changing the definition also changes which comparisons receive weight. The findings give no basis for a special threshold at seven.')
end()
page(4,'How far does the pattern extend?')
sub('8   /   Different lengths of time away')
para('For each waiting time we rebuilt the eligible sample. The outcome always covers the following 60 minutes. Differences below compare seven or more spells with one.')
tab([(str(t)+' minutes',e.loc[(t,'balanced')]) for t in [60,120,180]],'Seven +')
para('The gap narrows as the waiting time increases. Seven spells in one hour select unusually short activities. People who already returned cannot enter a later comparison. These rows cannot be interpreted as the decay of memory within a person.')
sub('9   /   Do the two routes recur across periods?')
table([['Seven minus one','First switch','Later return','Total','95% interval, total']]+[[label,*[f"{100*p.loc[(key,t),'diff']:+.2f}" for t in ['first','later','y']],fmt(p.loc[(key,'y')])[-1]] for label,key in [('2003-2015','early'),('2016-2019','late'),('Exclude travel*','noTravel'),('Exclude personal care*','noPersonal'),('Reversed diaries','reverse_seven')]],[51,186,265,352,408])
para('* Exclusions apply to the origin and the activity under way at three hours. All entries are percentage points. Both periods were used in earlier project work. This checks consistency within one survey rather than providing external replication.')
sub('10   /   Two alternative explanations')
para('Current duration matters. The one-spell activity is already three hours old, while the seventh must be younger. We therefore compared four or more with two or three spells, matching time spent in the current spell in 15-minute bands. The first-switch difference was -0.57 points and the later difference +0.85. The signs persisted at smaller magnitudes.')
para('Schedules also matter. Reading each diary backwards retained a later-return difference of +1.40 points, but the first-switch difference shrank to -0.39. The reversed sample starts from different events and faces the opposite diary boundary. This diagnostic shows how part of the pattern can arise from the structure of the day without any claim about forward intention.')
end()
page(5,'What the evidence supports')
sub('11   /   No single rule for all activities')
para('The planned seven-or-more comparison differed by starting category. The matched next-hour difference was +2.32 points for household activities, +1.97 for eating and drinking, -1.36 for personal care and -0.37 for work. These exploratory estimates are not a ranking. Sparse groups and multiple comparisons make extremes unreliable.')
para('The strongest observation is that the route back changes even when total recurrence barely moves. The data do not establish that intervening activities matter more than elapsed time. A useful prediction test would compare models with and without event counts on the same unseen observations, allowing for time of day, task duration and switching pace.')
sub('12   /   What would challenge this result?')
para('Freeze the three-hour design and both count definitions before opening another sample. Estimate the first-switch and later-return components separately. Failure to reproduce their opposite signs would weaken the central finding. A different overall rate would challenge the near cancellation, which is already sensitive to the count definition.')
para('A causal study would assign equal periods away from an identifiable unfinished task, vary the number of intervening tasks, then give all participants the same opportunities to resume. Record the first choice and later choices separately. This would distinguish an effect on choice from simply having more occasions to choose.')
sub('References')
refs=[
('Alexander, B., Hubers, C., Schwanen, T., Dijst, M. and Ettema, D. (2011). Anything, anywhere, anytime? Developing indicators to assess the spatial and temporal fragmentation of activities. Environment and Planning B: Planning and Design, 38, 678-705.','doi.org/10.1068/b35132'),
('Bureau of Labor Statistics (BLS, 2026). American Time Use Survey, 2003-2025 multi-year microdata files. Activity and Respondent files, coding lexicon and data dictionaries. US Department of Labor.','www.bls.gov/tus/data/datafiles-0325.htm'),
('Hintzman, D. L. (2004). Time versus items in judgment of recency. Memory & Cognition, 32, 1298-1304.','doi.org/10.3758/BF03206320')]
for i,(s,url) in enumerate(refs,1):
    line(str(i),44,y,10,'Helvetica-Bold',teal)
    for t in simpleSplit(s,'Times-Roman',10.5,475):
        line(t,65,y,10.5,'Times-Roman');y+=12
    line(url,65,y,9,'Helvetica',teal);c.linkURL('https://'+url,(64,840-y,298,853-y));y+=20
end()
c.save()
