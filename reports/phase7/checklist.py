from pathlib import Path
from collections import Counter
src=Path('reports/requirements_traceability.md')
text=src.read_text(encoding='utf8')
rows=[]
def row(req,path,why,status='Verified'):
 rows.append((req,path,why,status))
partial='Partially completed'
approval='Requires professor approval'
missing='Missing'
row('§1 Individual authorship and permitted assistance','Tools used.docx','Substantial AI help disclosed. Only the professor can confirm compliance with the individual-work rule.',approval)
row('§1 Independent explanation and live defense','Defense/','Rehearsal materials exist. No student performance assessed.',partial)
row('§1 Written work and executed notebooks','reports/ and notebooks/','Content complete. Five title-page fields and individual review remain.',partial)
row('§2 Part I objective','Notebook I','Source records become an order-level analytical table before modeling.')
row('§4 Part II objective','Notebook II','Chronological supervised evaluation, comparison and interpretation.')
for l in text.splitlines():
 if ' | ' not in l or not l.startswith('§'):continue
 a,b,c,d=l.split(' | ')
 if a.startswith('§1'):continue
 if a.startswith('§6.2 APA'):
  row(a,'reports/technical_report.docx and PDF','17 headings, four tables, five figures, author and course. Fill department, university, course number, instructor and due date.',partial)
 elif a.startswith('§6.2 '):
  pages=[2,2,2,3,4,5,6,8,9,10,11,12,13,16,16,16,17]
  row(a,'Technical report, p. '+str(pages[int(a.split()[1].strip('.'))-1]),'Heading and content located in Word and PDF.')
 else:
  row(a,b.replace('README.md','REPRODUCE.md').replace('reports/decisions.md','FINAL_AUDIT.md'),c)
row('§3.3 Justification for each cleaning action','I and reports/phase2.md','Eligibility accounting, date correction, duplicate locations, missingness and tail sensitivity.')
row('§3.5 Appropriate visual evidence','outputs/figures/','Distributions, group contrasts, time series and correlation plots. Listed examples are alternatives.')
row('§5.4 Regularization, selection and class balancing','outputs/tables/phase4/','L2 settings, constrained tree complexity, ablations and inverse-frequency comparisons.')
row('§6.1 Readable, structured and reproducible workflow','notebooks/ and src/','Fresh kernels executed 12 and 14 cells. Separate development replay verifies 57 historical validation fits.')
row('§6.3 Oral delivery by student','Defense/','The deck and notes support rehearsal. The live presentation has not taken place.',missing)
row('Combined submission for both assignments','Original ML brief §1 and Design Thinking screenshot','No documented agreement on sharing one project.',approval)
def save(items):
 return '\n'.join(['Requirement | Evidence | Assessment | Status','---|---|---|---']+[' | '.join(x) for x in items])
ml=save(rows)
n=len(rows)
row('1. Research','1. Research/','Evidence register, public reviews and synthesis. Secondary evidence only.')
row('2. Survey instrument and analysis protocol','2. Survey/','Questionnaire, published studies and administration plan.')
row('Original DeliverAI survey responses','2. Survey/','Zero responses. No participant data or invented results.',missing)
row('Secondary survey substitution','2. Survey/Published-surveys.md','Professor has not approved the alternative.',approval)
row('3. Interview instrument','3. Interviews/','Guide, session template and secondary alternative.')
row('Original participant interviews','3. Interviews/','Zero interviews. No transcripts or quotations.',missing)
row('Secondary interview substitution','3. Interviews/Secondary-alternative.md','Review analysis cannot establish operator needs.',approval)
row('4. Empathy maps','4. Canvases (Empathy Map, Persona)/','Two provisional maps based on indirect evidence. No participant validation.',partial)
row('4. Personas','4. Canvases (Empathy Map, Persona)/','Two role composites. Real user validation remains absent.',partial)
row('5. Five Whys','5. 5 Whys/','Two hypotheses and potential disconfirming evidence. No causal claim.')
row('6. Idea and features','6. Idea & Features/','Priorities and acceptance evidence. Batch upload deliberately deferred.')
row('7. Prototype','app/ and 7. Prototype/','Browser checks, real predictions and working screens.')
row('Operator usability evidence under the implementation plan','7. Prototype/Operator-study.md','Protocol available. No real sessions.',missing)
row('8. Pitch video','8. Pitch video/','2:33 narrated demonstration, script and captions. The student recording remains outstanding under the project plan.',partial)
row('Use of synthetic narration for assessment','8. Pitch video/Storyboard.md','Confirm acceptance or record the pitch personally.',approval)
row('Tools used.docx','Tools used.docx','Methods, technical tools and assistance disclosed through Phase 7.')
dt=save(rows[n:])
header="""# Final assessment checklist

I and II refer to the two executed notebooks. Evidence paths start at the submission root. The professor’s Machine Learning brief and the Design Thinking screenshot govern. The screenshot lists artifacts without specifying counts or a research method. Separate rows identify project-plan expectations, missing primary evidence and unresolved approvals. The status count covers these audit rows and is not a grade.

Verified means that evidence exists and passed the stated check. Partially completed identifies unfinished work. Missing means no evidence of that activity. Requires professor approval marks an unresolved policy or substitution decision. Examples of algorithms, plot types and regression metrics do not create separate requirements for this classification task.

"""
summary=' • '.join(f'{k} {v}' for k,v in Counter(r[-1] for r in rows).items())
output=header+summary+'\n\n## Machine Learning\n\n'+ml+'\n\n## Design Thinking\n\n'+dt+'\n'
print(n,len(rows)-n,summary)
Path('FINAL_SUBMISSION/FINAL_CHECKLIST.md').write_text(output,encoding='utf8')
src.write_text(output.replace('FINAL_AUDIT.md','../FINAL_SUBMISSION/FINAL_AUDIT.md'),encoding='utf8')

