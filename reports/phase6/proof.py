import pypdfium2 as pdf
from pathlib import Path
r=Path('.venv/review6')
for name,key in [('reports/technical_report','p'),('Tools used','t')]:
 doc=pdf.PdfDocument(name+'.pdf')
 for i,page in enumerate(doc,1):
  text=page.get_textpage().get_text_bounded().splitlines()
  print(key,i,len(text),' '.join(text[1:2])[:36],text[-1][-28:])
  page.render(scale=1.6).to_pil().save(r/f'{key}{i}.png')

