from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
m=pd.read_csv('scores.csv')
e=pd.read_csv('checks.csv')
t=pd.read_csv('travel.csv')
c=Canvas('Behaviour_Study_02.pdf',pagesize=(595,842))
c.setTitle('Recency, frequency and travel | Working paper 02')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  02',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     US TIME DIARIES                                      '+str(i)+'   /   4',44,813,10,'Helvetica',teal)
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
page(1,'Does activity order matter beyond frequency?')
para('Hidden Laws of Human Behaviour   /   Development study 02   /   United States, 2003-2019')
sub('Abstract')
para('An activity that fills most of a diary has many chances to recur. Does knowing which activity occurred just before the current one improve prediction once earlier frequencies and minutes are known? On 566,332 forecasts from 39,732 later diaries, adding that information improved accuracy from 45.45% to 47.22%. The gain in probability forecasting was positive in each validation year.')
para('A separate comparison of reversed sequences gave a cautionary result. The apparent preference for returning to the more recent of two equally frequent categories was strongest when travel was one of the alternatives. With no travel in the three observed activities, the pooled contrast changed sign. This suggests that order can improve forecasts even where there is little evidence for a general preference for recency.')
sub('1   Two different questions')
para('Imagine a diary that records shopping, travel and then eating. The next activity could be a trip home. Travel has come back, but that need not reflect a preference for repeating the last activity. The arrangement of the day can produce the same pattern.')
para('The first test asks whether knowledge of the last activity improves a model. The second asks whether the more recent category occurs next more often than the older one. A model may predict that a recent activity is unlikely to repeat. It can therefore improve on the first test without showing a positive effect on the second.')
sub('1.1   Research context')
para('Barbosa et al. (2015) studied how recency and frequency contribute to revisiting locations. This study examines activity categories, which can recur at different locations. Dube et al. (2026) modelled timing, duration and activity transitions in US diaries. Their findings motivate a strong time-aware benchmark. Neither comparison establishes novelty for the present study.')
para('This is an exploratory extension of the pilot. The same validation years were reused. Later US outcomes from 2021-2025 remain reserved for an independent evaluation.')
end()
page(2,'2   Comparing forecasts on the same diaries')
sub('2.1   Data and time split')
para('The American Time Use Survey records one diary day per respondent (US Bureau of Labor Statistics, 2026). Adjacent episodes of the same broad category were merged. Each forecast was made at the end of the current run, with a valid preceding and following category. Unclassifiable codes broke the sequence. Time spent in those episodes still counted toward the clock.')
table([['Years','Role','Transitions'],['2003-2012','Estimate coarse activity probabilities','2,033,855'],['2013-2015','Fit three models on the same random sample','100,000'],['2016-2019','Compare models on later diaries','566,332']],[52,146,455])
para('The model scored 16 possible next categories for each forecast. By construction, the current category could not immediately repeat. Each candidate received a binary probability from a histogram gradient boosting classifier. The 16 probabilities were then normalised to sum to one. The model therefore predicts changes between broad categories at known episode boundaries.')
sub('2.2   Results of adding information in stages')
table([['Model','Log loss in bits','Top-choice accuracy']]+[[label,f'{r.bits:.4f}',f'{r.accuracy:.2%}'] for label,r in zip(['Context','Context + frequency','Context + frequency + order'],m.itertuples())],[52,310,429])
para('Context includes the current category, candidate, weekday, minute of day, elapsed duration, diary position and a historical probability estimate. Frequency adds the candidate’s earlier count and minutes, plus the number of categories seen. Order adds the previous category and an indicator for whether it matches the candidate.')
para('Adding order saved 0.0575 bits per forecast. The middle 95% of 1,000 paired diary bootstrap estimates ranged from 0.0563 to 0.0587. Giving each diary equal influence yielded 0.0552 bits. Among 320,191 cases with an equally frequent alternative, the gain was 0.0695 bits.')
para('The pilot used different models and episode definitions. Its accuracy cannot be compared directly with these scores to measure progress.')
end()
page(3,'3   Testing the return explanation')
sub('3.1   Separating the sources of forecast improvement')
para('A diagnostic forecast replaced only the frequency model’s probability of returning to the preceding category. It used the order model’s return probability and retained the frequency model’s relative odds among other choices. The resulting gain was 0.0342 bits out of 0.0575, or 59.6% of the total. The diary bootstrap range was 58.5% to 60.7%. This is a share of model improvement, not the proportion of people who resumed an activity.')
table([['Year','Forecasts','Gain in bits','Return share']]+[[r.group,f'{r.events:,}',f'{r.gain:.4f}',f'{r.return_share:.1%}'] for r in e.iloc[-4:].itertuples()],[53,170,307,433])
sub('3.2   Compare the same activities in reverse order')
para('The exploratory follow-up compared A then B then C with B then A then C. A and B occurred equally often before C. Groups also shared the same pair, current category C, end hour, weekday or weekend status and duration band. Only 55,390 of 127,108 eligible observations had both orders represented in their group. The remaining sample is selective.')
para('For each order we subtracted the probability of returning to the older category from that of returning to the more recent one. We gave the two orders equal influence within each group. The table shows survey-weighted differences in percentage points, with positive numbers favouring the recent category.')
t1=t.query('period=="all" and weighted and not position')
table([['Travel in observed sequence','Events','Difference','Approx. interval']]+[[label,f'{r.events:,}',f'{100*r.diff:+.2f}',f'{100*r.low:+.2f} to {100*r.high:+.2f}'] for label,r in zip(['All matched cases','None of A, B or C','Current category C','One of A or B'],t1.itertuples())],[52,271,341,434])
para('The subgroup intervals hold matching groups fixed. Small cells can make them too narrow. They do not account for the full survey design or for exploring multiple comparisons.')
end()
page(4,'4   What the travel comparison changes')
sub('4.1   Sensitivity to period and diary position')
para('With travel among the earlier alternatives, the weighted contrast was +19.33 percentage points in 2016-2017 and +18.31 in 2018-2019. With no travel in the observed sequence, the estimates were -0.76 and -0.97 points. Both no-travel intervals included zero. Each time period was matched separately, so the pooled estimate need not equal their average.')
para('Matching on exact diary position as well reduced the pooled sample to 27,296 observations. The contrast remained positive when travel was an earlier alternative (+17.62 points) and negative without travel (-1.95 points). This check changes which diaries qualify and does not isolate a causal effect of travel.')
sub('4.2   What would change the interpretation?')
para('The immediate history improved prediction beyond the measured frequency controls. A general tendency to repeat the most recent activity is harder to defend. Travel may link visits to places, while work, household tasks and care may follow commitments we cannot observe. The diary records categories and cannot identify intention or whether the same task resumed.')
para('The next test should fix the model and define a travel contrast before evaluating 2021-2025. If order fails to improve log loss on those years, the main predictive result does not replicate. If the travel contrast disappears under alternative coding, a travel-based explanation would weaken. Independent diary surveys are required to assess transfer between countries.')
sub('References')
for s,url in [
('1. Barbosa, H., de Lima-Neto, F.B., Evsukoff, A. and Menezes, R. (2015) The effect of recency to human mobility. EPJ Data Science, 4, 21.','https://doi.org/10.1140/epjds/s13688-015-0059-8'),
('2. Dube, R., Gautam, N., Banerjee, A. and Nagarajan, H. (2026) Hierarchical semi-Markov models with duration-aware dynamics for activity sequences. Energy and Buildings, 360, 117338.','https://doi.org/10.1016/j.enbuild.2026.117338'),
('3. US Bureau of Labor Statistics (2026) American Time Use Survey, 2003-2025 multi-year microdata, interview dictionary and activity lexicon. Accessed 28 December 2026.','https://www.bls.gov/tus/data/datafiles-0325.htm')]:
    for ln in simpleSplit(s,'Helvetica',10,505):
        line(ln,44,y,10);y+=13
    line(url,55,y,10,'Helvetica',teal);c.linkURL(url,(54,840-y,455,854-y));y+=21
line('Private research draft. AI-assisted analysis and writing. Code and aggregate results accompany the paper.',44,y,9)
end();c.save()
