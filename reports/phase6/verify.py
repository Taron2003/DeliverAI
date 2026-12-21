"""Read archived outputs and check all exported containers. Never fit or score a model."""
from pathlib import Path as P
from zipfile import ZipFile
from statistics import mean,median,stdev
from xml.etree import ElementTree as ET
import csv,json,hashlib,re,math,subprocess
from docx import Document
from PIL import Image
from io import BytesIO
import pypdfium2 as pdf

def data(path):return json.loads(P(path).read_text(encoding='utf8'))
def rows(path):return list(csv.DictReader(open('outputs/tables/'+path+'.csv',encoding='utf8')))
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def num(x):return f'{float(x):.5f}'.lstrip('0')
def check(yes,what):
 if not yes:raise ValueError(what)
 print('PASS',what)
hashes=data('reports/phase4_sha256.json')
check(len(hashes)==29 and all(sha(k)==v for k,v in hashes.items()),'29 original frozen file hashes')
for f in sorted(P('notebooks').glob('0*.ipynb')):
 c=[v for v in data(f)['cells'] if v['cell_type']=='code']
 check([v['execution_count'] for v in c]==list(range(1,len(c)+1)) and not any(o['output_type']=='error' for v in c for o in v['outputs']),f'{f.name}, {len(c)} executed cells')
doc=Document('reports/technical_report.docx')
brief=P('reports/briefs/ML.md').read_text(encoding='utf8').split('at minimum:')[-1].split('**6.3')[0]
heads=re.findall(r'^\d+\. (.+)$',brief,re.M)
check(len(heads)==17 and heads==[x.text for x in doc.paragraphs if x.style.name=='Heading 1'],'all 17 instructor headings in order')
check(len(doc.tables)==4 and len(doc.inline_shapes)==5,'4 editable tables and 5 embedded figures')
for name,total in [('reports/technical_report',17),('Tools used',2)]:
 with ZipFile(name+'.docx') as z:assert z.testzip() is None
 d=pdf.PdfDocument(name+'.pdf')
 pages=[p.get_textpage().get_text_bounded() for p in d]
 check(len(d)==total and all(len(p)>80 for p in pages),name+' PDF, '+str(total)+' nonempty pages')
 if total==17:assert all(h in '\n'.join(pages) for h in heads)
with ZipFile('reports/technical_report.docx') as z:
 images=[hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')]
 assert all(sha('outputs/figures/'+p+'.png') in images for p in ['02_trends','05_interaction','phase4/02_curves','phase4/03_decisions','phase4/04_importance'])
check([int(x['after']) for x in rows('eligibility')]==[53125,53123,53123,53014,49791] and len(rows('joins'))==10,'development inclusion and join count')
d=rows('delay_distribution')
late=[int(r['days']) for r in d if int(r['days'])>0 for _ in range(int(r['count']))]
check(len(late)==2487 and median(late)==7 and sum(int(r['count']) for r in d)==49791,'development outcomes')
months={r['period']:r for r in rows('by_period')}
assert [(int(months['2017-'+m]['late']),int(months['2017-'+m]['orders'])) for m in ['10','11','12']]==[(187,4475),(892,7274),(383,5475)]
assert all(int(x['fn'])==2026 and int(x['tp'])==0 for x in rows('phase3/confusion_totals'))
cv=rows('phase4/cv')
search=rows('phase4/search')
for i,r in enumerate(search,1):
 g=[x for x in cv if x['code']==r['code']]
 assert len(g)==3
 for k in ['ap','auc','precision','recall','f1','fit_s']:
  assert math.isclose(mean(float(x['roc_auc' if k=='auc' else k]) for x in g),float(r[k]))
 assert math.isclose(stdev(float(x['ap']) for x in g),float(r['ap_sd']))
 assert [c.text for c in doc.tables[2].rows[i].cells]==[r['code']]+[num(r[k]) for k in ['ap','ap_sd','auc','precision','recall','f1']]+[f"{float(r['fit_s']):.3f}"]
check(len(cv)==42 and max(search,key=lambda r:float(r['ap']))['code']=='lr1','14 comparison table rows including fold means, variability and times')
assert [(int(x['train_n']),int(x['n']),int(x['late'])) for x in cv if x['code']=='lr1']==[(6728,10177,301),(15908,12182,586),(27225,15710,1139)]
F=data('outputs/tables/phase4/final.json')
h=F['locked']
tn,fp,fn,tp=[h[k] for k in ['tn','fp','fn','tp']]
assert (tn,fp,fn,tp)==(8742,12606,671,2155)
for k,val in dict(precision=tp/(tp+fp),recall=tp/(tp+fn),accuracy=(tp+tn)/h['n'],f1=2*tp/(2*tp+fp+fn),alerts=tp+fp,prevalence=(tp+fn)/h['n']).items():assert math.isclose(h[k],val)
for i,key in enumerate(['ap','roc_auc','precision','recall','f1','accuracy','brier','alerts'],1):
 for j,k in enumerate(['locked','reference','prior'],1):
  x=F[k]
  assert doc.tables[3].cell(i,j).text==('Undefined' if key=='precision' and not x['alerts'] else f"{x[key]:,}" if key=='alerts' else num(x[key]))
check(all(float(x['mean_score'])<float(x['observed']) for x in rows('phase4/calibration')),'final table values, confusion arithmetic and calibration direction')
with ZipFile('reports/presentation.pptx') as z:
 assert z.testzip() is None
 for i in range(1,16):
  n=''.join(ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml')).itertext())
  assert 'Evidence:' in n and len(n)>140
  ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
 imgs=[Image.open(BytesIO(z.read(p))).convert('RGB').tobytes() for p in z.namelist() if p.startswith('ppt/media/')]
 assert all(Image.open('7. Prototype/screenshots/'+f+'.png').convert('RGB').tobytes() in imgs for f in ('overview','assessment'))
 vals=[[round(100*float(x['rate']),1) for k,x in months.items() if k.startswith('2017')],[round(max(float(r['ap']) for r in search if r['family']==n),4) for n in ['Dummy','Tree','Boosting','Forest','Logistic']],[tp,fp,fn,tn],[round(float(r['mean']),5) for r in rows('phase4/importance')]]
 for i,v in enumerate(vals,1):
  ch=ET.fromstring(z.read(f'ppt/slides/charts/chart{i}.xml'))
  assert [float(x.text) for x in ch.findall('.//{*}val//{*}pt/{*}v')]==v
check(True,'15 slide notes, 4 chart series, 2 matching prototype screenshots')
assert len(re.findall('^### [0-9]+',P('reports/oral_defense.md').read_text(encoding='utf8'),re.M))==44
ff=next(P('.venv/media/imageio_ffmpeg/binaries').glob('*.exe'))
mp4='8. Pitch video/DeliverAI.mp4'
log=subprocess.run([ff,'-hide_banner','-i',mp4,'-af','volumedetect','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
assert all(x in log for x in ['Video: h264','Audio: aac','Subtitle: mov_text','Duration: 00:02:33'])
assert float(re.search(r'mean_volume: ([-.0-9]+)',log).group(1))>-55
check(True,'44 defense questions and 2:33 decoded video with non-silent audio and captions')

