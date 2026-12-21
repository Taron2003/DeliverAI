"""Produce APA student paper from the archived summaries. Run at repository root."""
from pathlib import Path
import json,csv
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_TABLE_ALIGNMENT as T
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5)
sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
sec.header_distance=Inches(.5)
for n in ['Normal','Heading 1','Header']:
 s=doc.styles[n]
 s.font.name='Times New Roman'
 s.font.size=Pt(12)
 s.font.color.rgb=RGBColor.from_string('000000')
 for key in ('asciiTheme','hAnsiTheme'):
  s.element.rPr.rFonts.attrib.pop(qn('w:'+key),None)
 f=s.paragraph_format
 f.line_spacing=2
 f.space_before=f.space_after=Pt(0)
 f.widow_control=True
h=sec.header.paragraphs[0]
h.alignment=A.RIGHT
h.paragraph_format.line_spacing=1
field=E('w:fldSimple');field.set(qn('w:instr'),'PAGE');h._p.append(field)
def p(t='',center=False,b=False,i=False,indent=True):
 a=doc.add_paragraph()
 if center:a.alignment=A.CENTER
 elif indent:a.paragraph_format.first_line_indent=Inches(.5)
 run=a.add_run(t);run.bold=b;run.italic=i
 return a
def head(t,new=True):
 sub=t in ['Geography and Basket Characteristics','Reliability and Unequal Error Rates','Predictive Associations and the Prototype']
 a=doc.add_heading(t,1)
 if sub:
  a.style='Heading 2'
  for run in a.runs:
   run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=True;run.italic=False;run.font.color.rgb=RGBColor.from_string('000000')
  a.paragraph_format.space_after=a.paragraph_format.space_before=Pt(0);a.paragraph_format.line_spacing=2
 a.alignment=A.LEFT if sub else A.CENTER;a.paragraph_format.page_break_before=new
def caption(id,title):
 p(id,b=True,indent=False)
 p(title,i=True,indent=False)
def note(t):
 a=p(indent=False);a.add_run('Note. ').italic=True;a.add_run(t)
def fig(id,title,file,desc):
 caption('Figure '+str(id),title)
 a=p(center=True);a.paragraph_format.line_spacing=1
 a.add_run().add_picture('outputs/figures/'+file+'.png',width=Inches(6.46))._inline.docPr.set('descr',desc)
 note(desc)
def table(num,title,rows,widths):
 caption('Table '+str(num),title)
 tb=doc.add_table(rows=0,cols=len(widths));tb.alignment=T.CENTER;tb.autofit=False
 for c,w in zip(tb.columns,widths):c.width=Inches(w)
 for j,row in enumerate(rows):
  cells=tb.add_row().cells
  for k,(c,value) in enumerate(zip(cells,row)):
   c.width=Inches(widths[k])
   a=c.paragraphs[0];a.paragraph_format.line_spacing=1.18
   a.paragraph_format.space_after=a.paragraph_format.space_before=Pt(2)
   if k:a.alignment=A.RIGHT
   rr=a.add_run(str(value));rr.bold=j==0;rr.font.size=Pt(10)
   borders=E('w:tcBorders')
   for pos in (['top','bottom'] if j==0 else ['bottom'] if j==len(rows)-1 else []):
    ln=E('w:'+pos);ln.set(qn('w:val'),'single');ln.set(qn('w:sz'),'6');borders.append(ln)
   c._tc.get_or_add_tcPr().append(borders)
def read(name):return list(csv.DictReader(open('outputs/tables/'+name+'.csv',encoding='utf8')))
def fm(x):return f'{float(x):.5f}'.lstrip('0')
title='Predicting E-commerce Delivery Delays Using Machine Learning and Explainable Data Analytics'
doc.core_properties.title=title
doc.core_properties.author='Taron Avagyan'
p();p();p()
p(title,True,True)
p()
for x in ['Taron Avagyan','[Department name], [University name]','[Course number]: Machine Learning',"[Instructor\u2019s full name]",'[Assignment due date]']:p(x,True)
p(title,True,True).paragraph_format.page_break_before=True
head('Introduction',False)
p('An online retailer makes a measurable commitment when it displays an estimated delivery date. If an order takes twelve days to arrive, a customer promised ten days has a different experience from one promised two weeks. DeliverAI studies whether information available at checkout helps distinguish completed orders that miss this commitment.')
p('The practical decision is whether a support specialist should verify a promise before dispatch. A useful warning must arrive in time to act. It also has a cost. Every incorrect warning competes with genuine delays for staff attention. This report evaluates both the ranking of orders and the consequences of a particular alert rule.')
head('Problem Statement',False)
p('For order i, let Aᵢ be the recorded receipt date and Eᵢ the original estimated date. Define delay Dᵢ = Aᵢ − Eᵢ in calendar days and label yᵢ = 1 if Dᵢ > 0, otherwise 0. Delivery on the promised date counts as on time. The population consists of completed historical orders with usable dates. Outcomes of canceled or unresolved orders require a separate study.')
head('Objectives',False)
p('The analysis asks whether a model can rank late deliveries above a constant baseline on future purchases, how often a fixed rule detects delays, and which cases it gets wrong. A local prototype then tests whether the saved pipeline can reproduce the decision using only checkout inputs. Evidence of reduced delays or improved customer satisfaction would require a separate intervention study.')
head('Data Sources')
p('Olist (2021) released anonymized Brazilian marketplace records through Kaggle. The project retained the original nine CSV files and recorded the archive and file checksums. The order identifiers permit relational checks, and the two delivery dates support a directly observable outcome. A cross-sectional satisfaction survey alone could not supply this order history.')
p('Secondary research helped define the proposed task. Ofcom (2024) measured residential recipients’ delivery experiences in the United Kingdom. Its survey concerns people and includes experiences beyond lateness. Its responses cannot estimate the probability that a Brazilian order will miss a particular promise.')
p('The project separately screened public Olist comments. It restricted purchases and answers to January through March 2017 and excluded answers preceding purchase. Of 3,886 review records, 1,694 contained text. Overlapping Portuguese word patterns matched timing in 599 messages and delay language in 42. A purposive review of 48 distinct texts included praise for early delivery. The narrower delay screen followed initial reading. These counts measure language, with selection effects from participation and the answer cutoff.')
p('No participant completed a DeliverAI questionnaire or interview. Public comments cannot test whether an operator understands the flag or has time to act. The personas and proposed workflow remain hypotheses. The professor has yet to approve a secondary alternative. No ratings, review text or inferred themes entered the model.')
head('Dataset Description')
p('The order table has 99,441 distinct orders. An order links to a customer record and can have multiple item, payment or review records. Each item links to a product and a seller. Product category translations and postal coordinates provide lookup information. A customer can return under a different order-specific customer key. An analysis of orders therefore does not estimate the number of distinct shoppers.')
p('Order dates support elapsed times. Price and freight use Brazilian reais. Item counts are discrete, and states and product categories are nominal. The analytical table assigns one dominant category per order by item frequency. An order with many products still contributes one outcome. Table 1 distinguishes purchase eligibility from final inclusion.')
table(1,'Cohort Construction by Purchase Period',[['Sequential criterion','Development','Holdout'],['Purchases in window','55,121','24,764'],['Delivered status','53,125','24,183'],['Known dates and valid chronology','53,123','24,183'],['Original promise of 0–65 days','53,014','24,176'],['Receipt observed by boundary','49,791','24,174']],[3.55,1.5,1.4])
note('Development purchases ran from September 4, 2016, to February 11, 2018, with receipt before February 12. Test purchases ran from February 12 to May 27, 2018, with receipt through August 31. Later purchases fall outside both windows.')
head('Data Preprocessing')
p('The workflow checked table keys before joining, aggregated repeated records to the order level and verified row counts after each join. All 56,798 eligible item lines matched product, seller and destination records. Ten checked left joins preserved 49,791 development orders. A direct join of multiple item and payment rows would multiply records and give some baskets disproportionate influence.')
p('The procedure removed 261,831 duplicate geographic rows and 27 further invalid rows. Median coordinates by prefix and state reduced sensitivity to extreme points. Great-circle distance approximates separation rather than a courier route. Of the eligible orders, 597 had no distance estimate. Geographic summaries use available observations. The final model does not require coordinates.')
p('The pipeline retained plausible extremes. A conventional upper fence flagged 2,023 delivery times above 29.5 days. Removing these cases would exclude many of the events the project seeks to understand. Similarly, 904 orders lacked a dominant category. No fabricated category or receipt date replaced a missing observation.')
p('Calendar normalization prevented 450 same-day receipts from becoming false late labels because scheduled times were midnight. The 65-day promise bound came from the early purchase distribution. Allowing an additional 31 days for late arrivals set a 96-day follow-up horizon. The August boundary is provisional. Some orders can still take longer, so the restriction reduces censoring without eliminating it.')
head('Exploratory Data Analysis')
p('Among 49,791 development orders, 2,487 arrived late (4.99%). Median delivery took 11 days and the median promise allowed 25 days. The median late order missed the promise by seven days. Figure 1 shows why a single historical rate hides changes relevant to validation.')
fig(1,'Delivery Performance by Purchase Month','02_trends','Development deliveries only. The last months favor orders already complete at the cutoff. The apparent decline can reflect incomplete follow-up.')
p('The late share rose from 4.18% in October 2017 (187 of 4,475) to 12.26% in November (892 of 7,274), then fell to 7.00% in December (383 of 5,475). November also had more orders. These observations cannot isolate the effect of demand, staffing or holidays.')
head('Geography and Basket Characteristics')
p('Rio de Janeiro state recorded 621 delays in 6,633 development orders (9.36%). São Paulo recorded 687 in 20,137 (3.41%). Furniture décor had a late rate of 6.15% and computers and accessories 3.73%. Differences in route mix, product handling or promised time could account for these comparisons.')
fig(2,'Delivery Distance and the Original Promise','05_interaction','The joint distribution separates long travel from short promises. Sparse combinations provide little evidence about what would happen under a different promise.')
p('Beyond 2,000 km, 75 of 374 orders with 22–28 days allowed arrived late, compared with 162 of 2,492 with 29–65 days. Spearman correlations of distance with freight and lateness were .586 and .052, respectively. The stronger cost association does not establish a mechanism for delay. The delivery promise also enters the definition of the outcome.')
head('Machine Learning Methodology')
p('A chronological split simulates predicting later purchases from earlier records. A random split could mix service conditions across time and let future outcomes inform the past. The first calendar-only study required receipt before each training boundary. A recent purchase can qualify under this rule only if it arrives quickly. The second study additionally required purchase more than 45 days before each boundary, slightly above the development 99th percentile of 43 days. This trades current information for less selection of fast deliveries.')
table(2,'Expanding Training Sets and Subsequent Validation Purchases',[['Validation period','Train','Validation','Late'],['Jun 7–Aug 29, 2017','6,728','10,177','301'],['Aug 30–Nov 20, 2017','15,908','12,182','586'],['Nov 21, 2017–Feb 8, 2018','27,225','15,710','1,139']],[3.25,1,1.25,.95])
note('Training counts include the maturity gap. Validation dates cover observed eligible purchases. The third period has incomplete follow-up.')
p('Table 2 shows the common comparison windows. Each pipeline fit its transformations on the corresponding training rows. Median imputation and standardization of promised days supported logistic regression. Trees used unscaled numeric values. Modal imputation and one-hot indicators represented state and weekday. Scikit-learn implemented the pipelines (Pedregosa et al., 2011). The prototype requires all inputs to avoid silent substitutions.')
head('Model Development')
p('The dummy model gives each order the training prevalence. Its constant score establishes the expected average precision of an uninformative ranking. Logistic regression computes z = β₀ + Σⱼ βⱼxⱼ and s = 1/(1 + exp(−z)). It minimizes binary log loss with a penalty on squared coefficients. The penalty discourages unstable estimates. Standardization makes a one-unit change in promised time correspond to one training standard deviation. An additive model can miss interactions.')
p('A classification tree splits observations to reduce impurity. For two classes, Gini impurity equals 2p(1 − p) at a node whose late fraction is p. A shallow tree gives interpretable rules but can change across periods. A random forest averages trees trained with sampling and feature randomness. Averaging reduces variance when trees make different errors. Gradient boosting instead adds small trees sequentially to reduce loss. Successive corrections can fit nonlinear patterns and temporary fluctuations.')
p('All five initial calendar models missed all 2,026 validation delays at a .50 cutoff. The next experiment dropped month and added state and original promised days to weekday. This assumes the recorded values match checkout. The archive cannot verify revisions. The design excluded actual receipt, dispatch, status, reviews, identifiers and retrospectively aggregated basket information from prediction.')
p('The common search used 14 configurations across three periods. It compared L2 strengths of 1 and 30, tree depths of 3 and 6, forest leaf minima of 40 and 150, and boosting depth and stage settings. Selected balanced runs weighted class c by n/(2 × count of class c), where n is the training size. Validation retained natural prevalence.')
head('Model Evaluation')
p('True positives (TP) are correct alerts, false positives (FP) are false alerts, and false negatives (FN) are missed delays. Precision equals TP/(TP + FP), the share of alerts that were late. Recall equals TP/(TP + FN), the share of delays detected. F1 = 2TP/(2TP + FP + FN) gives both types of error weight. Accuracy counts correct decisions across classes. The dummy achieved 94.99% mean validation accuracy at the default threshold while missing every delay. Accuracy alone would obscure the failure.')
p('Average precision (AP) sums precision at successive score cutoffs weighted by the increase in recall, AP = Σₖ (Rₖ − Rₖ₋₁)Pₖ. This emphasizes performance among flagged cases when delays are uncommon (Saito & Rehmsmeier, 2015). ROC AUC measures the probability that a randomly selected late case outranks an on-time case, allowing half credit for ties. Both evaluate ranking across thresholds.')
p('The Brier score is the mean of (sᵢ − yᵢ)². It measures squared error of scores against binary outcomes. Comparing mean scores with observed late fractions in groups gives a more direct check on calibration. A useful ranking alone does not establish reliable probabilities.')
p('For each candidate the project pooled validation predictions, evaluated distinct cutoffs and maximized F1, preferring the higher cutoff in ties. Metrics at this threshold reuse selection data and can be optimistic. Fold means weight periods equally. Sample standard deviations describe variation across three overlapping training histories and cannot establish statistical significance.')
head('Model Comparison')
p('Table 3 compares the 42 fold fits. Each candidate used the same checkout features and eligibility rules. The calendar baseline differs on both inputs and timing. Performance changes between experiments therefore cannot be attributed to tuning alone.')
data=read('phase4/search')
table(3,'Mean Chronological Validation Performance',[['Run','AP','AP SD','AUC','Precision','Recall','F1','Fit (s)']]+[[r['code']]+[fm(r[k]) for k in ['ap','ap_sd','auc','precision','recall','f1']]+[f"{float(r['fit_s']):.3f}"] for r in data],[1.02,.74,.8,.74,.9,.75,.75,.78])
note('Prior denotes the dummy. The lr, tree, rf and gb prefixes denote logistic regression, decision tree, random forest and gradient boosting. The suffix w denotes weighting. AP SD measures variation across folds. Times include preprocessing and fitting on one thread.')
p('The weighted forest achieved a slightly higher F1 than lr1, but a lower AP and longer fit. The initial forest also showed a training to validation ROC AUC gap of about .341 in the last fold. Increased flexibility did not overcome temporal variation.')
head('Best Model Selection')
p('Unweighted logistic regression with L2 strength 1 led on mean AP (.08523) and ROC AUC (.63119). Its fold AP values were .05545, .09183 and .10841. The weighted alternative nearly tied on AP (.08522), with lower recall and higher mean Brier error (.25391 versus .04757). A no-gap sensitivity run yielded AP .08648. The analysis retained the gap for its protection against short follow-up.')
p('The selected cutoff was 0.04068013550187844. The project locked the features, pipeline, parameters and cutoff before evaluating the final period. It refit the model on 43,289 eligible development purchases. Table 4 gives the single archived evaluation of 24,174 completed orders. The model and threshold remained unchanged afterward.')
f=json.load(open('outputs/tables/phase4/final.json'))
table(4,'Final Holdout Performance by Decision Rule',[['Measure','Frozen rule','Score ≥ .50','Prior ≥ .50']]+[[label]+[('Undefined' if k=='precision' and not f[j]['alerts'] else f"{f[j][k]:,}" if k=='alerts' else fm(f[j][k])) for j in ['locked','reference','prior']] for label,k in zip(['AP','ROC AUC','Precision','Recall','F1','Accuracy','Brier score','Alerts'],['ap','roc_auc','precision','recall','f1','accuracy','brier','alerts'])],[2.15,1.42,1.46,1.43])
note('Precision is undefined without alerts. AP and ROC AUC use continuous scores. The prior gives every order the same training prevalence.')
head('Model Interpretation')
p('The model ranked cases better than the constant baseline on the holdout (Figure 3). Its AP of .22140 was 1.89 times the test late fraction of .11690. Comparing this value directly with development AP would conflate a different class mix with a change in ranking performance.')
fig(3,'Ranking Performance on the Chronological Holdout','phase4/02_curves','The receiver operating characteristic (ROC) curve compares true and false positive rates. The precision–recall curve reveals how many positive predictions are correct as recall increases.')
p('The fixed rule identified 2,155 of 2,826 late orders and missed 671. Among on-time orders it correctly left 8,742 unflagged but flagged 12,606. It would send 61.06% of eligible orders to review. The median false alarm arrived ten days early. The median missed delay arrived six days late. An operator would need time to check many unnecessary warnings.')
head('Reliability and Unequal Error Rates')
fig(4,'Alert Decisions and Calibration by Score Group','phase4/03_decisions','The diagonal represents agreement. All ten groups have a higher observed late fraction than their mean score.')
p('The mean score was .05677 and the observed fraction was .11690 (Figure 4). Even the highest group averaged .13616 against .29788 observed. The modest Brier advantage over the prior does not justify reporting the score as a calibrated probability. Figure 4 shows why the application displays scores. The study made no calibration adjustment on the test sample.')
p('In Rio de Janeiro state, the rule flagged 2,916 of 3,009 orders and detected 644 of 646 delays. In Minas Gerais it flagged 230 of 2,790 orders and detected 33 of 310 delays. Categories also differed. Recall was 75.49% for health and beauty and 70.33% for bed, bath and table. These descriptive audits do not justify geographic penalties.')
head('Predictive Associations and the Prototype')
p('Within each validation fold, the study shuffled one feature eight times and measured the reduction in AP. Figure 5 summarizes model dependence. Correlated features can produce implausible combinations under shuffling. A large loss does not identify a cause.')
fig(5,'Validation Ranking Loss After Feature Permutation','phase4/04_importance','Mean AP fell by .03421 for destination, .00833 for promised days and .00110 for weekday. The weekday contribution varied across folds.')
p('Holding the other inputs fixed, the coefficient of −0.363 for standardized promised days corresponds to exp(−0.363) ≈ 0.70 times the modeled odds per standard deviation. A longer promise changes the lateness boundary itself. This observation cannot show that extending the promise speeds up shipping.')
p('The Streamlit application invokes the exported pipeline. For São Paulo with 20 days allowed, Friday produced 0.047150 and Tuesday 0.039552. Only the first triggered review. Both combinations occur in development data. They illustrate a rule, without implying that changing a purchase day prevents a delay.')
head('Conclusions')
p('Checkout inputs carried information about future delays in this historical population. The selected model improved on the constant ranking benchmark and detected 76.26% of late deliveries. Its 14.60% precision means most warnings were false. The evidence supports a reproducible classroom demonstration of ranking and decision costs. It does not establish that alerting customers improves service.')
head('Limitations',False)
p('The study conditions on completion, assumes archived checkout information is original and uses an estimated observation boundary. These choices can distort both the event rate and the types of deliveries represented. The data describe an earlier Brazilian marketplace. Service changes and regional differences limit transfer. Only three chronological validation windows inform selection. Neither the calibration shortfall nor unequal regional error rates has an established cause.')
p('Secondary sources informed the interface. Automated browser checks verify software behavior, but no operators assessed whether the workflow is understandable or useful. Codex assisted with implementation, analysis and drafting. The accompanying tools disclosure records its role. Individual academic review and confirmation of permitted assistance remain necessary.')
head('Future Work',False)
p('Collect timestamped checkout snapshots and follow all orders, including cancellations. Evaluate on a new period after fitting any calibration or capacity rule on separate development data. With consent, ask operators to interpret the same two examples and explain their actions. Measure review time and false alarms before designing a controlled trial of customer outcomes.')
head('References')
for ref in [
'Ofcom. (2024). *Measuring user experience of parcel delivery to residential addresses*. https://www.ofcom.org.uk/siteassets/resources/documents/postal-services/monitoring-reports/2023-2024/pmr-2024-measuring-user-experience-of-parcel-delivery-to-residential-addresses.pdf?v=383937',
'Olist. (2021, October 1). *Brazilian e-commerce public dataset by Olist* [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce',
'Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html',
'Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), Article e0118432. https://doi.org/10.1371/journal.pone.0118432']:
 a=doc.add_paragraph();a.paragraph_format.left_indent=Inches(.5);a.paragraph_format.first_line_indent=Inches(-.5)
 for j,t in enumerate(ref.split('*')):a.add_run(t).italic=bool(j%2)
doc.save('reports/technical_report.docx')

