from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
d=Document()
s=d.sections[0]
s.left_margin=s.right_margin=Inches(.9)
s.top_margin=s.bottom_margin=Inches(.85)
normal=d.styles['Normal']
normal.font.name='Calibri'
normal.font.size=Pt(12)
normal.font.color.rgb=RGBColor.from_string('172740')
normal.paragraph_format.line_spacing=1.14
normal.paragraph_format.space_after=Pt(8)
f=s.footer.paragraphs[0]
f.alignment=WD_ALIGN_PARAGRAPH.RIGHT
f.add_run('DeliverAI     /     Defense practice     •     ')
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
for l in Path('reports/oral_defense.md').read_text(encoding='utf8').splitlines():
 if not l:continue
 if l.startswith('# '):d.add_heading(l[2:],0)
 elif l.startswith('## '):
  a=d.add_heading(l[3:],1)
  a.paragraph_format.page_break_before=l[3:]=='Preparation and time'
 elif l.startswith('### '):
  a=d.add_paragraph()
  a.paragraph_format.keep_with_next=True
  a.paragraph_format.space_before=Pt(7)
  a.paragraph_format.space_after=Pt(3)
  t=a.add_run(l[4:]);t.bold=True;t.font.color.rgb=RGBColor.from_string('1545AD')
 else:
  a=d.add_paragraph(l);a.paragraph_format.keep_together=True
d.save('reports/oral_defense.docx')

