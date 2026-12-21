"""Generate the phase-specific disclosure using the bundled documents runtime."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn

doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Inches(8.5), Inches(11)
section.left_margin = section.right_margin = Inches(1)
section.top_margin = section.bottom_margin = Inches(1)
for name, size in [('Normal', 12), ('Title', 18), ('Heading 1', 15)]:
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.bold = name != 'Normal'
    for attr in ['asciiTheme', 'hAnsiTheme']:
        style.element.rPr.rFonts.attrib.pop(qn('w:' + attr), None)
    fmt = style.paragraph_format
    fmt.space_before = Pt(10 if name == 'Heading 1' else 0)
    fmt.space_after = Pt(6)
    fmt.line_spacing = 1.1
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
    border.set(qn('w:val'), 'nil')
doc.add_heading('DeliverAI tools and AI contributions', 0)
doc.add_paragraph('Academic working record through Phase 7 • 20 December 2026')
def section(title,items):
    doc.add_heading(title,1)
    for tool,body in items:
        a=doc.add_paragraph()
        a.add_run(tool+'. ').bold=True
        a.add_run(body)
section('Research and academic responsibility',[
('Student','Supplied the professor materials, proposed the combined project and authorized the stages. Student review, independent explanation and the oral defense remain necessary.'),
('OpenAI Codex and web search','Codex compared published research, public merchant reviews and a development-only sample of Portuguese Olist comments. It drafted the instruments, exploratory personas, empathy maps, 5 Whys and feature requirements. Interpretations need student review.'),
('Evidence limits','No participant interviews, survey responses or operational validation were obtained. The professor has yet to confirm the combined submission, secondary substitution and scope of AI assistance. The generated pitch uses a computer voice.'),
('Kaggle and Olist','Kaggle hosted the original CSV archive and metadata. Olist supplied the historical records. Reviews informed the design separately from the predictive pipeline.')])
section('Data and model development',[
('Git, PowerShell and Python 3.12.4','Git initialized the local repository. PowerShell ran project commands. Python checked file hashes, audited joins and implemented reproducible analysis scripts.'),
('pandas, NumPy and PyArrow','Loaded and validated tables, computed calendar intervals, prepared features and preserved development data and split membership in Parquet.'),
('JupyterLab, IPython kernel and nbconvert','Executed both analytical notebooks and exported HTML reading copies. Codex wrote and ran the analysis, investigated errors and documented the results.'),
('Scikit-learn and joblib','Codex implemented the pipelines, compared five baseline families and 14 configurations, selected logistic regression and locked the threshold. The single holdout evaluation produced the saved metrics. Joblib stored the fitted pipeline. No fitting took place during document preparation.')])
doc.add_page_break()
section('Application and verification',[
('Streamlit and Plotly','Rendered interactive historical views, a checkout form, model evidence and methodology. The application calls the existing Python inference code.'),
('HTML, CSS and SVG','Provided semantic navigation, labeled tables, responsive styling and local graphical elements.'),
('Design assistance','Design Taste Frontend, Impeccable, Emil Design Engineering and Unslop guided the interface review. Unslop by Damir Sokolovsky is licensed under CC BY 4.0. Automated checks leave open design findings.'),
('pytest and Streamlit AppTest','Checked data rules, frozen model consistency, inputs, missing files and interaction states.'),
('Node.js, Playwright and Chrome','Exercised the working application, checked viewport sizes and captured real desktop and mobile screens. Browser automation cannot substitute for user research.')])
section('Communication and production',[
('Matplotlib and Markdown','Matplotlib plotted development and evaluation results. Markdown preserves editable research records, decision notes, traceability and defense preparation.'),
('python-docx and Microsoft Word','Codex drafted the report and this disclosure. Python assembled editable Word files. Word exported the PDFs. Pillow and PDFium supported visual inspection.'),
('OpenAI artifact-tool and PowerPoint','JavaScript generated editable slides, charts and speaker notes from archived evidence. PowerPoint rendered slide images for inspection and the pitch.'),
('Windows SAPI and FFmpeg','Microsoft Zira supplied synthetic English speech. FFmpeg from imageio-ffmpeg combined this speech with slide exports, prototype screenshots and timed captions. The draft does not represent the student’s voice.'),
('Final audit','Codex re-executed the notebooks in a separate copy, compared development predictions with archived scores, reviewed evidence and assembled the assessment files. No new holdout evaluation occurred.'),
('Final responsibility','Codex prepared the defense questions, checked archived results and updated the checklists. The student must verify and adapt all assisted writing under the individual-work policy before submission.')])
doc.save(Path(__file__).resolve().parents[1] / 'Tools used.docx')

