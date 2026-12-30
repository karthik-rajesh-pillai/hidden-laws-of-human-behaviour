from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
m=pd.read_csv('models.csv').query("weights=='weighted' and coding=='original'").set_index('model')
p=pd.read_csv('parts.csv')
c=Canvas('Behaviour_Pilot.pdf',pagesize=(595,842))
c.setTitle('How much does the preceding activity tell us? | Working paper 01')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  01',44,43,10,'Helvetica-Bold',teal)
    line('28 DEC 2026',474,43,10,'Helvetica-Bold',teal)
    line(h,44,94,25,'Times-Bold')
    line('EXPLORATORY ANALYSIS     /     US TIME DIARIES                                      '+str(i)+'   /   5',44,813,10,'Helvetica',teal)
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
page(1,'How much does the preceding activity tell us?')
para('An exploratory study of daily activity sequences in the American Time Use Survey, 2003-2019')
sub('Abstract')
para('Someone has just finished lunch. Does knowing what they did before lunch help us predict their next activity, even after accounting for the time and duration of lunch? This study compares probability forecasts for 17 activity categories. Models were fitted on 2003-2015 diaries and evaluated on 667,991 eligible transitions in 39,739 different diaries from 2016-2019.')
para('Adding the preceding activity raised weighted top-choice accuracy from 38.84% to 42.90%. Average log loss fell by 0.1352 bits per transition. An exploratory decomposition attributed 66.8% of this reduction to forecasting whether the next category would match the preceding one. After adjacent identical categories were merged, the corresponding share was 65.9%.')
sub('1   Research question')
para('Daily life has a schedule. If breakfast frequently occurs in the morning, a model can appear to understand routines simply by reading the clock. The question here is how much predictive information remains in the order of activities after controlling for broad scheduling patterns.')
para('Consider work, lunch, work. The forecast is made at the end of lunch. The model knows the previous category was work. An alternative sequence might be shopping, lunch, shopping. In both examples the category returns, but the diary cannot tell us whether the person resumed the same task, acted intentionally or followed a schedule imposed by somebody else.')
sub('1.1   Scope')
para('The unit of prediction is a recorded activity boundary in a one-day diary. Respondents do not provide a longitudinal record of their habits. A pooled statistical relationship can arise from differences between people and from constraints within a day. It cannot establish a cognitive mechanism or a universal behavioural law.')
para('This private, AI-assisted working paper reports the development stage. The decomposition was devised after inspecting validation outcomes. No model was evaluated on 2021-2025 diaries.')
end()
page(2,'2   Previous work and data')
sub('2.1   What earlier studies establish')
para('Vagni and Cornwell (2018) investigated recurring patterns in everyday activity sequences across social contexts. Their work motivates studying the order in which activities occur alongside the total minutes spent on each activity. It also makes a broad claim that daily routines are structured insufficient as a new contribution.')
para('Wang and Osaragi (2024) studied time-varying Markov models of daily sequences in metropolitan Tokyo. Transition probabilities can vary with the hour. This motivates a baseline that changes throughout the day before attributing forecasting gains to earlier activities.')
para('Dube et al. (2026) developed a duration-aware semi-Markov approach using US time diaries at ten-minute resolution. They modelled both activity transitions and timing. Here, the narrower aim is to measure the incremental value of a preceding category at observed boundaries and to separate returns from other choices.')
para('These studies establish close precedents. The search was targeted and did not establish novelty. The proposed contribution still needs a systematic comparison against studies of activity resumption, travel chains and higher-order models.')
sub('2.2   Sample construction')
para('The source was the 2003-2025 multi-year Activity and Respondent files (US Bureau of Labor Statistics, 2026a). The development window contained 4,121,283 episodes in 210,586 diaries through 2019. Each diary totalled 1,440 minutes. The script checked unique episode numbers within respondents and matched diaries using TUCASEID.')
table([['Period','Role','Eligible diaries','Forecasts'],['2003-2015','Training','170,810','2,917,637'],['2016-2019','Validation','39,739','667,991'],['2020','Excluded','-','-'],['2021-2025','Reserved','-','-']],[53,180,308,439])
para('Table 1. Original episode coding. Thirty-seven development diaries had no eligible triple. The 2020 collection interruption would require separate treatment (US Bureau of Labor Statistics, n.d.).')
end()
page(3,'3   Forecast design')
sub('3.1   Define a forecast before fitting the models')
para('Order each diary by TUACTIVITY_N. For each interior episode B, identify the immediately preceding category A and the next category C. Predict C at the end of B. The first and last episodes cannot be forecast origins under this design. Drop triples containing tier 50 data codes without joining their neighbours. Retain travel at tier 18 without destination detail (US Bureau of Labor Statistics, 2026b).')
para('The end hour comes from elapsed minutes since 04:00, including the duration of B. Sunday and Saturday form the weekend group. Duration bins end at 5, 15, 30, 60 and 120 minutes, with a final bin above 120. The clock and duration are known at the boundary. Neither the remaining diary length nor future activities are features.')
sub('3.2   Fit a sequence of increasingly specific forecasts')
para('Start with overall frequencies. Add hour crossed with day type, current category, current duration bin and finally the preceding category. At each stage the estimate for outcome j in a context is smoothed towards the previous, less specific distribution.')
para('P(j | context) = [weighted count(j) + 50 x parent probability(j)] / [weighted total + 50].')
para('The first parent is uniform over 17 classes. The fixed smoothing strength of 50 is a pilot choice. Each transition inherits the diary weight TUFNWGTP, divided by its training-event mean (US Bureau of Labor Statistics, 2026c). People with more boundaries contribute more forecasts. This is an event-weighted comparison.')
sub('3.3   Score forecasts on later diaries')
para('Top-choice accuracy counts the proportion whose most likely category is correct. Log loss is the weighted mean of minus log base two of the probability assigned to the actual category. Lower scores are better. A positive gain equals baseline loss minus history loss. This difference depends on the models and their smoothing.')
para('The descriptive interval uses 1,000 paired bootstrap draws of entire validation diaries with replacement, keeping each diary’s transitions together. It does not capture model refitting uncertainty or the full survey sampling design.')
end()
page(4,'4   Results on later diaries')
sub('4.1   How much does each feature add?')
rows=[['Inputs, added cumulatively','Bits per forecast','Accuracy']]
for k,s in [('base','Overall frequencies'),('clock','Hour and day type'),('current','Current category'),('duration','Current duration'),('history','Preceding category')]:
    r=m.loc[k];rows.append([s,f'{r.bits:.4f}',f'{r.accuracy:.2%}'])
table(rows,[53,326,465])
para('Table 2. Weighted validation forecasts. History reduced log loss by 0.1352 bits, with a diary bootstrap interval of 0.1322 to 0.1381 (2.5th and 97.5th percentiles). The unweighted gain was 0.1258 bits. Accuracy increased by 4.06 percentage points.')
sub('4.2   Where the gain comes from')
para('A diagnostic forecast takes the full model’s probability that C equals A and distributes the remaining probability across all other categories in the baseline proportions. Its loss was 2.4586 bits. Moving from the baseline to this forecast saved 0.0903 bits. Moving from this forecast to the full model saved another 0.0448 bits.')
line('Return decision',45,y,10,'Helvetica-Bold',teal);line('Choice among alternatives',275,y,10,'Helvetica-Bold',gold);y+=23
for _,r in p[(p.coding=='original')&(p.year!='all')].iterrows():
    line(r.year,46,y,10);x=93
    for value,col in [(r.return_decision,teal),(r.other_choice,gold)]:
        c.setFillColor(col);c.rect(x,842-y-2,value*2600,13,fill=1,stroke=0);x+=value*2600
    line(f'{r.return_fraction:.1%}',485,y,10);y+=21
y+=9
para('Figure 1. Each bar shows the total reduction in bits for a validation year on the same scale. The percentage is the share attributable to predicting return versus non-return.')
para('In the original coding a match also includes three identical broad categories. Merging identical neighbours forces the middle category to differ. The gain persisted at 0.1399 bits over 566,332 merged transitions. The return share changed from 66.8% to 65.9%.')
end()
page(5,'5   Interpretation and replication plan')
sub('5.1   Alternative explanations')
para('A control shuffled preceding categories within validation groups sharing hour, day type, current activity and duration bin. Loss rose to 2.7081 bits. This single shuffle is a diagnostic for reliance on correct ordering. It supplies no significance test. When travel was absent from all three positions, the gain was 0.1892 bits. That subset uses the realised outcome to select cases, so it cannot be selected in advance for live prediction.')
para('A category match occurred in 27.1% of weighted triples. This frequency differs from the 66.8% share of log-loss improvement. One measures what happened. The other measures how much better the forecasts became. Neither statistic measures free will or individual predictability across days.')
sub('5.2   What could overturn this finding?')
para('Before opening the later years, fix the primary test and uncertainty method. Require a positive gain and test whether the return component exceeds half the total. Vary clock resolution, smoothing and diary weighting on development data. Compare with a model that knows diary position and earlier category frequencies. If the effect vanishes, scheduling or category prevalence may explain the apparent importance of order.')
para('A cross-country claim requires a separate replication using comparable activity categories and diary conventions. The later US sample alone cannot answer that question.')
sub('References')
refs=[
('Dube, R., Gautam, N., Banerjee, A. and Nagarajan, H. (2026) Hierarchical semi-Markov models with duration-aware dynamics for activity sequences. Energy and Buildings, 360, 117338.','10.1016/j.enbuild.2026.117338'),
('US Bureau of Labor Statistics (2026a) ATUS 2003-2025 Multi-Year Microdata Files.','www.bls.gov/tus/data/datafiles-0325.htm'),
('US Bureau of Labor Statistics (2026b) ATUS Coding Lexicon, 2003-2025.','www.bls.gov/tus/lexicons/lexiconnoex0325.pdf'),
('US Bureau of Labor Statistics (2026c) ATUS Interview Data Dictionary, 2003-2025.','www.bls.gov/tus/dictionaries/atusintcodebk0325.pdf'),
('US Bureau of Labor Statistics (n.d.) American Time Use Survey database.','www.bls.gov/tus/database.htm'),
('Vagni, G. and Cornwell, B. (2018) Patterns of everyday activities across social contexts. PNAS, 115(24), 6183-6188.','10.1073/pnas.1718020115'),
('Wang, W. and Osaragi, T. (2024) Generating and understanding human daily activity sequences using Time-Varying Markov Chain models. Travel Behaviour and Society, 34, 100711.','10.1016/j.tbs.2023.100711')]
for i,(s,url) in enumerate(refs,1):
    for t in simpleSplit(str(i)+'. '+s,'Helvetica',9,506):
        line(t,44,y,9);y+=11
    link='https://'+('doi.org/' if url.startswith('10.') else '')+url
    line(link,55,y,9,'Helvetica',teal);c.linkURL(link,(55,839-y,398,851-y));y+=16
line('Web resources accessed 28 December 2026. BLS 2026 labels identify the access year.',44,y,9)
end();c.save()
