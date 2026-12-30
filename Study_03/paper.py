from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
m=pd.read_csv('models.csv')
e=pd.read_csv('contrasts.csv')
t=pd.read_csv('routes.csv')
g=e.query('group=="all"').set_index('contrast')
h=e.query('contrast=="order2"').set_index('group')
c=Canvas('Behaviour_Study_03.pdf',pagesize=(595,842))
c.setTitle('Place, travel and the order of daily activities | Working paper 03')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  03',44,43,10,'Helvetica-Bold',teal)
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
page(1,'Place, travel and the order of daily activities')
para('Hidden Laws of Human Behaviour   /   Development study 03   /   United States, 2003-2019')
sub('Abstract')
x=g.loc['order2']
para(f'When people move between daily activities, does the preceding activity still improve forecasts after accounting for setting? Six gradient boosting models were evaluated at 566,332 activity boundaries from 39,732 later diaries. After including current and previous settings, the preceding activity reduced average log loss by {x.estimate:.4f} bits per forecast, compared with {g.loc["order0","estimate"]:.4f} bits without either setting.')
para('A second analysis revisited an apparent tendency to return to a recent activity when one of the alternatives was travel. A stricter comparison reduced the measured difference from 19.13 to 7.48 percentage points. Most of the reduction appeared when the set of comparable observations changed. Holding those observations fixed left a difference of only 0.21 percentage points between matching rules.')
sub('1   Why setting matters')
para('Consider two people finishing lunch. One ate in a restaurant after driving there. The other ate at home after doing household work. A forecast based on previous activity could partly reflect the setting. We can test this possibility by giving the model information about places and modes of transport.')
para('McBride, Davis and Goulias (2020) studied how daily activities and trips combine into distinct patterns in California. Their work shows why treating travel as interchangeable with other activities can obscure the organisation of a day. Barbosa et al. (2015) considered how recent and frequent visits relate to returning to locations. Here the outcome is a category of activity, such as work or eating. A repeated category can occur in different places.')
sub('1.1   Scope')
para('We observe one diary day per respondent. Frequency means repetition earlier on that day. Memory, habit and obligations are possible explanations, but this survey does not directly measure them. The time periods and models are part of an ongoing exploratory analysis.')
end()
page(2,'2   Forecasting the next activity')
sub('2.1   Data and leakage controls')
para('The American Time Use Survey records a place or travel mode in TEWHERE. Some activities, including sleep, have no recorded setting. Codes 1 to 21 and 30 to 32 were retained. Other values were grouped as unknown. A car is a mode of travel. Home or yard is a type of setting. Neither identifies an exact location (US Bureau of Labor Statistics, 2026a).')
para('Detailed travel purpose can be coded using an activity at the destination (US Bureau of Labor Statistics, 2026b). To avoid giving the model a clue from the future, we retained only the broad travel category. Current and preceding settings came from the final episode in each merged run. The next setting was excluded.')
sub('2.2   Comparing six models')
para('We combined adjacent episodes of the same broad category. Each model predicted the next distinct category at a known boundary. Historical probabilities were estimated from 2003-2012. A fixed random sample of 100,000 transitions from 2013-2015 trained each model. Validation used all eligible transitions from 2016-2019. The 2021-2025 outcomes remain reserved.')
para('The shared predictors were current activity, time, day, duration, diary position, past category counts and minutes, the number of categories already seen and historical transition probabilities. For each setting specification, one model also knew the previous category and whether each possible next activity matched it.')
table([['Setting information','Previous activity','Log loss (bits)','Accuracy']]+[[['None','Current','Current and previous'][r.places],'Yes' if r.order else 'No',f'{r.bits:.4f}',f'{r.accuracy:.2%}'] for r in m.itertuples()],[53,216,345,465])
para('Table 1. Lower log loss means that forecasts assigned more probability to the observed activity on a geometric-average basis. Accuracy counts correct first choices. Each transition inherits its respondent’s survey weight. Estimates describe activity boundaries, so longer sequences contribute more forecasts.')
end()
page(3,'3   Where does the predictive gain remain?')
sub('3.1   Adding the preceding activity')
rows=[['Setting information','Gain in bits','95% bootstrap range']]
for j,name in enumerate(['None','Current only','Current and previous']):
    a=g.loc['order'+str(j)]
    rows.append([name,f'{a.estimate:.4f}',f'{a.low:.4f} to {a.high:.4f}'])
table(rows,[54,269,369])
para(f'Table 2. We resampled whole diaries 1,000 times, pairing forecasts within each draw. Including both settings reduced the previous-activity gain by {100*g.loc["attenuation_share","estimate"]:.1f}% relative to the initial gain. The preceding setting may itself reveal the activity. This comparison measures overlapping predictive information and cannot tell us what caused the behaviour.')
sub('3.2   Checks by setting and year')
rows=[['Subset','Forecasts','Gain in bits','95% bootstrap range']]
for name,label in [('known settings','Both settings known'),('missing setting','Some setting missing'),('both home','Both home or yard'),('neither travel','Neither activity travel'),('2016','2016'),('2017','2017'),('2018','2018'),('2019','2019')]:
    a=h.loc[name];rows.append([label,f'{a.events:,}',f'{a.estimate:.4f}',f'{a.low:.4f} to {a.high:.4f}'])
table(rows,[52,218,306,389])
para('Table 3. Both settings are included in these models. The first four rows are overlapping checks. Both home or yard refers to the last records of the preceding and current runs. The outcome may still be a trip. Intervals condition on the fitted models and omit survey design and fitting uncertainty.')
para(f'With equal influence for each diary, the average gain was {x.equal_diary:.4f} bits. A second check replaced only the baseline probability of returning to the preceding category and preserved the relative odds for all alternatives. This saved 0.0143 bits. Reallocating probabilities among other choices cost 0.0008 bits, leaving a net gain of 0.0135. The simpler adjustment performed slightly better than the full update.')
end()
page(4,'4   Why the travel estimate changed')
sub('4.1   Holding the comparison sample fixed')
para('Compare A then B then C with B then A then C, where the earlier alternatives A and B occurred equally often and one was travel. We matched the pair, count, current activity C, hour, weekday or weekend status and duration band. The contrast is the chance of returning to the more recent alternative minus the chance of returning to the older one. Both orders get equal influence within each group.')
table([['Matching rule','Events','Recent minus older'],['Original comparison','13,386','+19.13 points'],['Same rule, restricted sample','7,100','+7.69 points'],['Also match current setting','7,100','+7.48 points']],[53,302,399])
para('Table 4. A group must contain both orders. Requiring comparison cases in the same setting removed nearly half the original observations. The last two rows contain the same diaries and observations, although the group weights differ. Comparing only the first and last rows would overstate how much the setting itself explains.')
para('Of the final 7.48 points, 3.93 came from outcomes that were travel and 3.55 from outcomes that were the other alternative. For a separate comparison with all three recorded settings at home or in the yard and no travel in those three activities, the difference was -2.10 points across 12,776 observations. This subgroup has different activities and a different selection rule.')
sub('4.2   Implications')
para('The next replication should specify the overlap rule before inspecting later years. Report how many cases have no counterpart and keep the sample fixed when adding controls. Separate diary days and reported settings cannot establish a universal law of habit or a causal effect of moving between places.')
sub('References')
for rn,(s,url) in enumerate([
('Barbosa, H. et al. (2015) The effect of recency to human mobility. EPJ Data Science, 4, 21.','https://doi.org/10.1140/epjds/s13688-015-0059-8'),
('McBride, E.C., Davis, A.W. and Goulias, K.G. (2020) Exploration of statewide fragmentation of activity and travel and a taxonomy of daily time use patterns using sequence analysis in California. Transportation Research Record, 2674(12).','https://doi.org/10.1177/0361198120946011'),
('US Bureau of Labor Statistics (2026a) ATUS multi-year interview data dictionary, 2003-2025.','https://www.bls.gov/tus/dictionaries/atusintcodebk0325.pdf'),
('US Bureau of Labor Statistics (2026b) American Time Use Survey user’s guide.','https://www.bls.gov/tus/atususersguide.pdf')],1):
    for ln in simpleSplit(str(rn)+'. '+s,'Helvetica',9,505):
        line(ln,44,y,9);y+=11
    line(url,55,y,9,'Helvetica',teal);c.linkURL(url,(54,840-y,455,854-y));y+=15
line('BLS sources accessed 28 December 2026. AI-assisted research draft. Code and aggregate results supplied.',44,y,9)
end();c.save()
