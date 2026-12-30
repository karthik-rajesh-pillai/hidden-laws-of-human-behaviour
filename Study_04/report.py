from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
g=pd.read_csv('groups.csv').set_index('group')
d=pd.read_csv('comparisons.csv').query('metric=="bits"').set_index('contrast')
a=pd.read_csv('adjusted.csv')
f=pd.read_csv('flexibility.csv').query('metric=="bits"').set_index('group')
c=Canvas('Behaviour_Study_04.pdf',pagesize=(595,842))
c.setTitle('Work schedules and everyday predictability | Study 04')
ink='#162E42';teal='#006E67';gold='#B95B2F'
def line(s,x,y,size=11,font='Helvetica',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,str(s))
def page(i,h):
    global y
    line('HUMAN BEHAVIOUR     /     WORKING PAPER  04',44,43,10,'Helvetica-Bold',teal)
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
page(1,'Are weekends harder to predict?')
para('Work schedules and daily activity sequences in the United States, 2016-2019')
sub('Abstract')
para('Among employed respondents, forecasts of the next activity were correct 51.22% of the time on non-holiday weekdays and 47.60% on non-holiday weekends. The difference in probability forecast error was substantial before balancing the observations. It nearly disappeared when the two groups were compared across a common mix of current activities, times, settings and durations.')
para('A separate comparison used responses about control over working hours from 10,067 linked diaries. After balancing the groups on four observed characteristics, forecasts for workers with flexible hours incurred 0.0527 more bits of log loss per activity boundary. The difference in unadjusted first-choice accuracy was small and uncertain. The data support a difference in model performance across working arrangements. They cannot establish why individuals selected particular activities.')
sub('1   From calendar days to reported flexibility')
para('The same person may follow a regular work routine from Monday to Friday and spend weekends on household errands. A model can be more accurate on weekdays if work transitions are easier to recognise. That explanation does not require people to make more spontaneous decisions at weekends.')
para('Raux, Ma and Cornelis (2016) used a one-week diary to distinguish variation within a person from variation between people. The American Time Use Survey supplies one diary day per respondent. We therefore compare different groups of people. We cannot observe the same person moving between their own working and non-working days.')
sub('1.1   Two questions')
para('First, how much does the weekend difference change when the mix of activities and settings is balanced? Second, among workers who reported whether they could vary their hours, is schedule flexibility associated with forecast error? The second question draws on a direct report of schedule control, although the reason for any particular action remains unknown.')
para('This is a private, AI-assisted working paper. Validation outcomes were previously examined in Studies 01-03. The results are exploratory. Outcomes from 2021-2025 remain reserved.')
end()
page(2,'2   Data and research design')
sub('2.1   What was predicted?')
para('The activity and respondent files were joined by diary identifier (US Bureau of Labor Statistics, 2026a). Consecutive episodes sharing a broad activity category were combined. We predicted the next distinct category at a known boundary. The current, preceding and following categories had to be classifiable. Unclassified records broke the sequence.')
table([['Period','Use','Activity boundaries'],['2003-2012','Estimate historical probabilities','2,033,855'],['2013-2015','Fit models on a fixed random sample','100,000'],['2016-2019','Evaluate on 39,732 later diaries','566,332']],[52,160,427])
para('We retrained the Study 03 gradient boosting model. At each boundary it scored 16 possible next activities. The model used the time, day, current activity and duration, earlier activity counts and minutes, diary position, recent activity identity, settings and historical probabilities. Scores were normalised across candidates. Employment and schedule flexibility were withheld from the model and used only for evaluation.')
sub('2.2   Measuring model error')
para('A forecast assigning 50% probability to the observed activity incurs one bit of log loss. Assigning 25% incurs two bits. Smaller values mean better probability forecasts. Accuracy records only whether the most likely category was correct. A change in the probability of the observed outcome can affect log loss even if the top choice stays the same.')
para('Each boundary inherited its respondent’s survey weight. We also averaged losses inside each diary before survey weighting. The main comparisons used 1,000 bootstrap draws of whole diaries. These intervals condition on the fitted model and do not reproduce the full sample design. The separate flexibility analysis used survey replicate weights.')
sub('2.3   Group definitions')
para('Weekends were Saturday and Sunday. Day-type contrasts excluded flagged holidays. Employed includes respondents temporarily absent from work. Retired requires being outside the labour force and reporting retirement in at least one of four employment questions. Neither classification identifies a scheduled workday. Details and variable codes accompany the Python scripts.')
end()
page(3,'3   A weekend gap with opposite signs')
rows=[['Group','Weekday','Weekend','Gap in bits','95% range']]
for tag,label in [('E','Employed'),('U','Unemployed'),('R','Retired'),('alone','Living alone'),('child','Own child under 18')]:
    r=d.loc[tag+' weekend gap']
    rows.append([label,f"{g.loc[tag+' weekday','accuracy']:.2%}",f"{g.loc[tag+' weekend','accuracy']:.2%}",f'{r.estimate:+.3f}',f'{r.low:+.3f} to {r.high:+.3f}'])
table(rows,[51,184,259,339,416])
para('Table 1. Weekday and weekend columns show first-choice accuracy. The last two columns show log loss on weekends minus weekdays and diary bootstrap percentiles. Positive values indicate poorer weekend forecasts. Household and employment groups overlap.')
sub('3.1   Sensitivity to day type')
para('Among employed respondents, weighted log loss increased by 0.1034 bits at weekends. All four annual gaps were positive, ranging from 0.0891 to 0.1175 bits. Averaging within diaries first gave a gap of 0.1128 bits. Retired respondents showed the opposite pattern, with weekend loss lower by 0.1102 bits. The difference between these two gaps was 0.2136 bits (bootstrap range 0.1837 to 0.2403).')
para('The comparison for unemployed respondents was inconclusive. So was the pooled contrast between the 547 holiday diaries and other days, at +0.0223 bits with a range from -0.0253 to +0.0722. The household figures are descriptive. They cannot separate age, work arrangements and caring responsibilities.')
sub('3.2   Compare similar situations')
table([['Employed respondents','Events retained','Weekend gap','95% range'],['All non-holidays','347,173','+0.1034','+0.088 to +0.119'],['Same hour and activity','347,144','+0.0787','+0.063 to +0.095'],['Add setting and duration','337,379','+0.0013','-0.013 to +0.015'],['Add year and prior activity','284,081','+0.0077','-0.005 to +0.020']],[51,230,339,425])
para('Table 2. The raw gap was still +0.1015 bits on the 337,379 retained observations in row three. Balancing their contexts brought it close to zero. Later rows use approximate intervals conditional on the observed matching groups. Sparse groups may understate uncertainty.')
end()
page(4,'4   Direct evidence on schedule flexibility')
para('The 2017-2018 Leave and Job Flexibilities Module asked eligible workers if they could vary when they started and finished work (US Bureau of Labor Statistics, 2019). Of 10,071 module records, 10,067 linked to eligible forecasts. Of these, 5,694 reported flexibility and 4,373 did not. Together they supplied 145,485 forecasts.')
rows=[['Sample','Flexible','Inflexible','Difference','95% range']]
for key,label in [('all','All days'),('weekday','Weekdays'),('weekend','Weekends'),('2017','2017'),('2018','2018')]:
    r=f.loc[key]
    rows.append([label,f'{r["first"]:.4f}',f'{r["second"]:.4f}',f'{r["diff"]:+.4f}',f'{r.low:+.4f} to {r.high:+.4f}'])
table(rows,[52,156,229,310,399])
para('Table 3. Mean log loss in bits per forecast. Positive differences indicate larger errors for the flexible group. Weekdays and weekends exclude holidays. The other rows include them. We used the module weight LUFINLWGT and 160 replicate weights to estimate uncertainty (US Bureau of Labor Statistics, 2026b).')
sub('4.1   Could occupational differences explain the gap?')
para('The full comparison balanced occupational group, full-time or part-time status, presence of the respondent’s own child under 18 in the household and weekend status. Both schedule groups were required in each retained combination. We averaged within-group differences using the harmonic mean of the two weighted event counts, recomputing the estimate for every replicate.')
r=a.iloc[1]
para(f'The retained sample included {int(r.diaries):,} diaries across {int(r.strata)} groups. The gap was {r.same_sample_raw:.4f} bits on those observations before balancing and {r["diff"]:.4f} bits afterwards (95% range {r.low:.4f} to {r.high:.4f}). Broad occupational groups can conceal differences in shift patterns and job duties.')
sub('4.2   Why the outcome measure matters')
para('First-choice accuracy was 50.40% for flexible workers and 51.16% for other workers. The unadjusted difference was -0.76 percentage points, with a range of -1.55 to +0.04. Evidence for a gap is clearer for probability forecasts than for the number of correct first choices.')
end()
page(5,'5   What this evidence can support')
sub('5.1   Could the model itself produce the pattern?')
para('A sensitivity model removed day of week from the classifier and rebuilt its historical probabilities without weekend labels. The employed weekend gap remained +0.1051 bits and fell to +0.0048 bits after balancing activity, hour, setting and duration. The retired gap narrowed from -0.1102 to -0.0492 bits. Day information therefore matters for how we interpret errors for retirees.')
para('A single model was fitted across population groups. It may make systematic mistakes where its training examples are sparse. Forecast error combines variation in the activities people report with limitations of the model. It cannot quantify free will or psychological spontaneity.')
sub('5.2   Implications for the next experiment')
para('The calendar comparison and schedule comparison address different questions. Adjusting the mix of activities leaves little weekend gap among employed respondents. Workers who report greater control over working hours still show a difference in probability forecasts after occupational balancing. Self-selection into flexible jobs, commuting and work location could contribute.')
para('Before evaluating later US diaries, freeze the calendar comparison, subgroup definitions, model and treatment of missing settings. Check the proportion of events retained by matching. The 2017-2018 schedule questions cannot be replicated from the core diary alone. An independent sample with comparable questions is needed for that claim.')
para('For a psychological test, collect repeated diaries with separate reports of perceived choice, obligation and intention to resume an interrupted activity. The ATUS well-being questions cover feelings and meaning. They cannot establish whether the person was free to choose the activity (US Bureau of Labor Statistics, 2022).')
sub('References')
refs=[('Raux, C., Ma, T.-Y. and Cornelis, E. (2016) Variability in daily activity-travel patterns: the case of a one-week travel diary. European Transport Research Review, 8, 26.','doi.org/10.1007/s12544-016-0213-9'),('US Bureau of Labor Statistics (2019) Leave and Job Flexibilities Module, 2017-18.','www.bls.gov/tus/data/lvdatafiles-1718.htm'),('US Bureau of Labor Statistics (2022) ATUS Well-Being Module questionnaire.','www.bls.gov/tus/questionnaires/wbmquestionnaire.pdf'),('US Bureau of Labor Statistics (2026a) ATUS multi-year microdata and interview dictionary, 2003-2025.','www.bls.gov/tus/data/datafiles-0325.htm'),('US Bureau of Labor Statistics (2026b) American Time Use Survey user’s guide.','www.bls.gov/tus/atususersguide.pdf')]
for j,(s,url) in enumerate(refs,1):
    for ln in simpleSplit(str(j)+'. '+s,'Helvetica',9,504):
        line(ln,44,y,9);y+=11
    line('https://'+url,55,y,9,'Helvetica',teal);c.linkURL('https://'+url,(53,838-y,445,852-y));y+=15
line('Web resources accessed 28 December 2026. All study estimates are original calculations from survey files.',44,y,9)
end();c.save()
