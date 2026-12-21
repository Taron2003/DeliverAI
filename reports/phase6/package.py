"""Build a local reading pack from an explicit allowlist. Run at the project root."""
from pathlib import Path as P
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
docs=['technical_report.docx','technical_report.pdf','presentation.pptx','oral_defense.docx','oral_defense.pdf','oral_defense.md','decisions.md','requirements_traceability.md','phase1.md','phase6.md','phase6-checks.txt']
paths=[P('reports')/f for f in docs]+[P('Tools used.docx'),P('Tools used.pdf')]
for name in ['01_data_preprocessing_eda','02_machine_learning']:
 paths.append(P('notebooks')/(name+'.ipynb'))
for i in range(1,9):
 root=next(P('.').glob(f'{i}. *'))
 if i==2:paths.extend(root/p for p in ['Questionnaire.md','Fieldwork.md','Published-surveys.md'])
 elif i==3:paths.extend(root/p for p in ['Guide.md','Session-sheet.md','Secondary-alternative.md'])
 else:paths.extend(p for p in root.rglob('*') if p.suffix in {'.md','.png','.srt','.mp4','.txt'})
out=P('DeliverAI-Phase6-review.zip')
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for p in paths:z.write(p)
 z.writestr('START-HERE.txt','Open reports/phase6.md first. Individual academic review required. The pitch is synthetic. The ZIP contains reading materials only. Evidence links to source code, briefs and local outputs require the full project workspace.')
with ZipFile(out) as z:
 assert z.testzip() is None
 print(len(z.namelist()),'verified entries',out.stat().st_size,'bytes')

