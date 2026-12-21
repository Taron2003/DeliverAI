"""Assemble the defense handbook and quick review. Run from the project root."""
from pathlib import Path
import runpy
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
out=Path('FINAL_SUBMISSION/Defense')
out.mkdir(exist_ok=True)
def new(footer):
 global d
 d=Document()
 s=d.sections[0]
 s.page_width,s.page_height=Inches(8.5),Inches(11)
 s.top_margin=s.bottom_margin=Inches(.84)
 s.left_margin=s.right_margin=Inches(.94)
 a=s.footer.paragraphs[0];a.alignment=A.RIGHT
 a.add_run('DeliverAI     /     '+footer+'      •      ')
 f=E('w:fldSimple');f.set(qn('w:instr'),'PAGE');a._p.append(f)
 normal=d.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(12);normal.font.color.rgb=RGBColor.from_string('192743')
 normal.paragraph_format.line_spacing=1.09;normal.paragraph_format.space_after=Pt(6)
def h(t,first=False):
 a=d.add_heading(t,1);a.paragraph_format.page_break_before=not first
 a.paragraph_format.space_before=Pt(0)
def item(title,body):
 a=d.add_paragraph()
 a.paragraph_format.keep_with_next=True;a.paragraph_format.space_before=Pt(4);a.paragraph_format.space_after=Pt(2)
 t=a.add_run(title);t.bold=True;t.font.size=Pt(13);t.font.color.rgb=RGBColor.from_string('1847AB')
 d.add_paragraph(body).paragraph_format.keep_together=True
def entries(block):
 for line in block.splitlines():item(*line.split('|',1))
new('Oral defense')
h('DeliverAI oral defense handbook',True)
d.add_paragraph('Taron Avagyan     /     Machine Learning')
entries("""The project in one minute|A long shipment can still arrive on time. DeliverAI asks whether a completed Olist order arrives after the date promised at checkout. The model uses the Brazilian destination state, weekday of purchase and original number of calendar days allowed. It ranks orders for possible human review.
What the test showed|On 24,174 eligible future orders, logistic regression achieved average precision of .22140 against .11690 for the constant baseline. At the frozen cutoff it detected 2,155 of 2,826 delays, but 12,606 on-time orders also triggered alerts. This is a serious workload problem. The result supports studying how to rank orders. It cannot establish an operational benefit.
What to demonstrate|Start with a historical filter. Reproduce the two São Paulo scores. Derive precision and recall from the confusion counts. Explain why the dashboard population differs from the final training cohort and why every score group understated actual lateness.
What to disclose|The project used secondary research, with no original survey or interview participants. Codex assisted with implementation, analysis and drafting. The pitch has a synthetic voice. Describe only the work you actually performed and the checks you can independently explain.
Using this handbook|Rehearse the slide script aloud, then try the live demonstration without notes. Explain the equations from memory using the actual counts. Use the 44 questions to test where your reasoning breaks down. Keep the report and both notebooks available during practice.""")
script="""The checkout promise|A parcel that takes two weeks can arrive early or late. The difference is the promise the customer saw. This study asks whether checkout information gives an operations team useful advance warning of a missed promise.
A decision worth testing|Timing appeared in 599 of 1,694 early messages. Some customers were praising early delivery. I therefore separate the measured outcome from the language people use. We have no original interview or survey results. The proposed staff workflow remains a hypothesis.
Orders and outcomes|Olist supplies 99,441 order records. Multiple basket rows can refer to the same order, so the workflow aggregates items first. A delivery on the promised day counts as on time. The development window contains 55,121 purchases. Eligibility and known receipts leave 49,791.
Seasonal variation|Read the bars as percentages of each purchase month. October was 4.18% late. November reached 12.26%. The archive cannot tell us why. The apparent decline near the observation boundary may reflect which deliveries have already finished.
An instructive failure|A dummy model that never warned anyone achieved 94.99% average validation accuracy. In fact every initial calendar model missed all 2,026 late cases at a .50 cutoff. That result changed the question. What if the original promise and destination really are available at checkout?
From order to score|Follow the diagram downward. The pipeline standardizes promised days and turns state and weekday into indicators. Logistic regression combines them into a score. The archive does not prove that the promise was never revised. An updated promise would compromise the interpretation.
Chronological validation|Training uses earlier orders with receipts already observed. The additional gap excludes the most recent 45 days because unusually quick orders become known first. Each of three validation windows follows its own training period. This reduces sample size and can sacrifice recent information.
Model comparison|The chart gives the highest mean average precision within each family. Logistic regression led with .08523, versus .05006 for the dummy. The weighted logistic run nearly tied but had worse Brier error and recall. The weighted forest had a slightly higher F1. Three periods do not establish statistical superiority.
The locked decision|Each candidate used pooled validation scores to find the cutoff maximizing F1. Higher cutoffs broke ties. The chosen logistic model used uniform weights. The project froze the rule and fit 43,289 eligible development orders before using the later test sample once.
The cost of an alert|Read the four bars as counts. The model caught 2,155 delays and missed 671. But it also flagged 12,606 orders that arrived on time. That produces 76.26% recall and only 14.60% precision. Most warnings would waste staff attention.
Ranking and calibration|Average precision reached .22140. The constant test reference was .11690. A stronger ranking does not mean accurate probabilities. The mean score was .05677 and all ten score groups underestimated actual lateness. The application therefore labels the output a risk score.
Geographic variation|Shuffling destination produced the largest average drop in validation AP. On the final test the model detected 644 of 646 delays in Rio de Janeiro state and only 33 of 310 in Minas Gerais. These differences deserve an audit. A state is not a causal explanation.
The historical dashboard|This screen opens on 2017, the complete calendar year. The all-dates view contains 49,791 orders. Filter to Rio de Janeiro state and Bed bath table. The 96 delays among 775 orders are historical observations. Switching dashboards does not refit the model.
Checking an order|With São Paulo, Friday and 20 promised days, the score is .047150 and crosses the review threshold. With Tuesday it is .039552 and falls below. These are observed input combinations. Neither score tells us whether an individual order actually arrived late.
Recommendation|The ranking contains information but the workload and unequal error rates are serious. Verify original checkout snapshots, test a new period and ask staff what action they can take. Any revised threshold needs new development work and an independent test. Automatic customer messages remain out of scope."""
lines=script.splitlines()
for start in [0,5,10]:
 h(f'Presentation script    /    Slides {start+1}–{start+5}')
 for i,line in enumerate(lines[start:start+5],start+1):
  title,copy=line.split('|');item(f'{i:02d}    {title}',copy)
h('Live application demonstration')
entries("""Before opening the deck|Use the installation guide in REPRODUCE.md. Run the app on the local computer and check that all artifacts are present. Open the saved screenshots in a separate window for a clearly labeled fallback. Never represent a saved image as live inference.
1    Establish the population|On Overview, show the 2017 default of 43,335 orders. Switch Orders to Late rate. Explain the November change. Select All dates, then RJ and Bed bath table. Expect 775 orders, 96 late and 12.39%. Reset to 2017.
2    Show validation|Open Assess order. Submit without fields, then enter SP, Friday and 66 days. Explain the supported range of 0–65. Neither attempt should produce a score. Only use the original checkout promise.
3    Cross the threshold|Enter 20, then Assess order. Read out .047150 and Flagged for review. Change Friday to Tuesday and submit again. Read .039552 and Below review threshold. The code compares the unrounded value with 0.04068013550187844. Neither decision sends a message.
4    Explain the tradeoff|Open Model analytics. Point to the false alarms in the confusion matrix. Show the dashed baseline in the precision–recall plot. Scroll to development validation and explain why selecting a model here differs from its final evaluation.
5    Finish with the boundary|Show Methodology. Explain the uncertainty about revised dates and historical completion. If a file is unavailable, report the failure, use the labeled recording and refer to the saved evidence. Do not change the model or launch the one-time evaluator.""")
h('Mathematics to explain at the board')
entries("""Outcome and representation|D = receipt date − promised date. The target is 1 only if D > 0. Standardization is (x − training mean) / training standard deviation. A one-hot indicator is 1 when its category applies. No fitted transformation may use future observations.
Logistic regression|z = intercept + Σ βⱼxⱼ. The score s = 1/(1 + exp(−z)). The log odds are ln[s/(1−s)] = z. A coefficient of −.363 multiplies modeled odds by exp(−.363) ≈ .70 per training standard deviation. This comparison holds other encoded inputs fixed.
Fitting and imbalance|The binary loss −[y ln(s) + (1−y) ln(1−s)] penalizes confident errors. The L2 term penalizes large squared coefficients. Balanced runs assign class c weight n/(2 × class count). Weighting changes the objective. Moving a cutoff changes the decision on an existing score.
Trees and ensembles|Binary Gini impurity is 1 − p² − (1−p)² = 2p(1−p). Minimize the weighted impurity of children. A forest averages predictions from randomized trees. Boosting updates an additive predictor by a small multiple of a tree fitted to the negative loss gradient.
Ranking and reliability|AP = Σ Δrecall × precision, accumulated as the threshold falls. AUC credits a correctly ordered positive–negative pair with 1 and a tie with ½. Brier error averages (s−y)². Reliability bins compare mean scores with observed late shares.
A worked calculation|Precision = 2,155/14,761. Recall = 2,155/2,826. F1 = 4,310/(4,310 + 12,606 + 671) ≈ .24507. Accuracy = (2,155 + 8,742)/24,174 ≈ .45077. The confusion matrix alone cannot reconstruct the full score ranking.""")
h('Method choices and credible alternatives')
entries("""One order, one label|Line-level analysis would overweight large baskets. Aggregate before joining. Matching calendar dates prevents midnight estimates from misclassifying later hours on the promised day.
Eligibility and censoring|The early 99th percentile motivated a 65-day promise cap. Another 31 days allow some overruns. The observation boundary is provisional. A time-to-event model is an alternative if partial histories and censoring can be represented reliably.
What counts as leakage?|A receipt date defines the outcome and label maturity. It cannot be a predictor. Revised promises, later tracking and retrospective ratings could reveal outcomes. State and promised days are conditional on faithful checkout records. The month feature belongs to the earlier baseline only.
Time order and maturity|Random splits mix historical regimes. An expanding window preserves direction. Requiring receipt before training and a purchase gap reduces selection of fast recent deliveries. It cannot guarantee that the latest validation outcomes represent all orders.
Selection and uncertainty|The project prioritized AP over accuracy. F1 trades precision against recall without a measured cost function. Capacity-based top-k review might suit a known staffing budget. Training overlap and few folds limit claims of statistical superiority.
Interpretation and evidence|A permutation loss quantifies how much the model relies on a field for ranking. It does not estimate the result of changing that field. Published surveys and selected comments motivate questions. Only new operator research can validate the proposed action.""")
h('Glossary for the defense')
entries("""Observation and cohort|An observation is one order. A cohort is a group satisfying a particular time and eligibility rule.
Prevalence and imbalance|Prevalence is the positive share. Imbalance means the two classes occur at substantially different frequencies.
Feature and label|A feature supplies information at prediction time. A label records the later outcome used to assess predictions.
Leakage and label maturity|Leakage uses information unavailable at the decision time. A mature label is an outcome already known at the training cutoff.
Censoring and selection bias|Censoring means follow-up ends before an outcome is observed. Analyzing only completed cases can favor faster orders.
Fold and out-of-fold score|A fold pairs earlier training records with later validation purchases. An out-of-fold score comes from a fit that excluded that observation.
Hyperparameter and threshold|A hyperparameter chooses a learning setting. The threshold converts an existing score into a yes-or-no decision.
Overfitting and drift|Overfitting captures training-specific patterns. Drift means the population or relationships change over time. Both can degrade later results.
Calibration and discrimination|Calibration measures agreement between predicted and observed frequencies. Discrimination measures separation between classes.
Holdout and model lock|The holdout is a later evaluation period excluded from selection. The lock records the rule and parameters before its use.
Serialization and parity|Serialization saves fitted transformations and model parameters. Parity means the same inputs give matching outputs after loading.""")
h('Practice questions and answers')
for l in Path('reports/oral_defense.md').read_text(encoding='utf8').splitlines():
 if l.startswith('## '):d.add_heading(l[3:],2)
 elif l.startswith('### '):q=l[4:]
 elif l and not l.startswith(('#','Use these')):item(q,l)
d.save(out/'Defense_handbook.docx')
new('30-minute review')
h('DeliverAI in 30 minutes',True)
entries("""00–03    Explain the question aloud|Will a completed order arrive after the date originally promised at checkout? One row represents one order. Later than the promised day counts as late. The goal is to identify cases for staff to check. No intervention benefit has been demonstrated.
03–07    Reconstruct the population|Olist provides 99,441 orders. The development window contains 55,121 purchases and 49,791 eligible completed orders. Of those, 2,487 were late (4.99%). The default dashboard shows only 2017. Never confuse these totals with the final fit of 43,289 orders.
07–10    Explain the timeline|Train on earlier purchases whose receipts are already known. Exclude the most recent 45 days from training. Compare candidates across three later validation periods. Freeze the rule, refit on eligible development data, then evaluate once on February 12 through May 27, 2018.
10–13    Name the inputs|Destination state and weekday become category indicators. Standardize calendar days to the original promise. The archive may contain revisions. Receipt, actual delay, status, tracking and reviews are excluded. The promise helps define the outcome, so always explain the timing assumption.
13–16    Defend the choice|All initial calendar models missed every validation delay at .50. With the checkout features, unweighted logistic regression led on mean validation AP (.08523 versus dummy .05006) and ROC AUC (.63119). The weighted forest had slightly higher F1. The selected model was simpler and faster.
Memory check|Close the notes. Name the three inputs, explain why a shipment can take two weeks and still arrive on time, and distinguish the development population from the training population.""")
h('Rehearse the difficult parts')
entries("""16–20    Draw the confusion matrix|Of 24,174 holdout orders, 2,155 were true positives, 12,606 false positives, 671 false negatives and 8,742 true negatives. Recall = 2,155/2,826 = 76.26%. Precision = 2,155/14,761 = 14.60%. Accuracy = 45.08%. F1 = .24507. State which denominator each question uses.
20–23    Interpret the scores|Holdout AP .22140 exceeded the constant baseline .11690. ROC AUC .67010 describes pairwise ranking. All ten reliability groups underestimated observed lateness. Use the word score. Never claim a confirmed delay or reliable individual probability.
23–26    Demonstrate the app|Select All dates, RJ and Bed bath table. Expect 775 orders and 96 delays. Assess SP, Friday, 20 days. The score .047150 triggers review. Tuesday gives .039552 and no flag. The frozen threshold is about .04068. Show Model analytics and explain the 12,606 false alerts.
26–28    Answer two objections|Does state cause delay? No. Permutation importance measures ranking dependence. Should this automate outreach? No. Precision is low and recall differs sharply by state. Interview staff and test newer data before changing a workflow.
28–30    Close honestly|The research used secondary evidence and no original participants. Codex helped with the analysis and writing. Explain what you personally verified. State one result, one limitation and the next defensible experiment. Preserve the historical test for audit only.
If you remember one sentence|The model found most observed delays, but most alerts concerned on-time orders. That distinction is the reason to keep human judgment in the loop.""")
d.save(out/'Study_30_minutes.docx')

