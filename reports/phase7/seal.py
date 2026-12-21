from pathlib import Path
import csv,json,re,hashlib,zipfile,nbformat
from urllib.parse import unquote
from xml.etree import ElementTree as ET
d=Path('FINAL_SUBMISSION')
f=d/'data/README.md'
f.write_text(f.read_text('utf8').replace('await Part I.', 'are discussed in [Part I](../reports/phase2.md).'),'utf8')
with (d/'outputs/tables/phase3/leakage_audit.csv').open(encoding='utf8') as a,(d/'reports/feature_audit.csv').open('w',newline='',encoding='utf8') as b:
 r=csv.reader(a); w=csv.writer(b)
 w.writerow(next(r)[:-1]+['baseline_fit','frozen_fit','restriction'])
 for row in r:
  k=row[0]
  use=k in ('promised_days','customer_state','weekday')
  w.writerow(row+[use, 'Original checkout values only' if use else 'Label or downstream information' if k in ('actual_day','late','delivery_days','delay_days') else 'Outside frozen schema. No identifier, time partition or auxiliary basket data at inference'])
for f in d.glob('notebooks/*.ipynb'):
 n=nbformat.read(f,4); nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code':
   assert c.execution_count and not any(o.output_type=='error' for o in c.outputs)
   for o in c.outputs:
    if o.get('name')=='stderr':
     o.text=re.sub(r'C:\\Users\\[^\\]+\\AppData\\Local\\Temp\\ipykernel_\d+\\','[local kernel]/',o.text,flags=re.I)
 nbformat.write(n,f);nbformat.validate(nbformat.read(f,4))
for f in d.rglob('*.md'):
 for url in re.findall(r'\]\(([^)\n]+)\)',f.read_text('utf8')):
  if ':' not in url and not (f.parent/unquote(url.split('#')[0].strip('<>'))).exists(): print('broken',f,url)
for f in d.rglob('*'):
 if f.suffix in ['.docx','.pptx']:
  with zipfile.ZipFile(f) as z:
   assert z.testzip() is None
   for p in z.namelist():
    if p.endswith('.xml'):ET.fromstring(z.read(p))
 if f.name in ['technical_report.pdf','technical_report.docx','presentation.pptx','Tools used.docx']:
  assert f.read_bytes()==f.relative_to(d).read_bytes()
 if f.suffix in ['.py','.ipynb','.json','.md','.txt','.csv'] and 'c:\\users\\' in f.read_text('utf8').lower().replace('\\\\','\\'):print('local',f)
inv=d/'INVENTORY.csv'
files=sorted(f for f in d.rglob('*') if f.is_file() and f!=inv)
sha=lambda data:hashlib.sha256(data).hexdigest()
with inv.open('w',newline='',encoding='utf8') as h:
 w=csv.writer(h);w.writerow(['path','bytes','sha256'])
 for f in files:
  assert f.suffix not in ['.pyc','.env','.pem','.zip'] and not f.name.startswith('~') and '__pycache__' not in f.parts
  w.writerow([f.relative_to(d).as_posix(),f.stat().st_size,sha(f.read_bytes())])
archive=Path('DeliverAI_FINAL_SUBMISSION.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files+[inv]:z.write(f)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==len(files)+1
 for f in files+[inv]:assert z.read(f.as_posix())==f.read_bytes()
 print(len(z.namelist()),archive.stat().st_size,sha(archive.read_bytes()))
