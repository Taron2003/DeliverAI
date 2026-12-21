"""Build a new submission tree, without overwriting an existing delivery."""
from pathlib import Path
import shutil,json
root=Path('FINAL_SUBMISSION')
root.mkdir()
def copy(path,src=None):
    dest=root/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src or path,dest)
for path in ['requirements.txt','.streamlit/config.toml','data/README.md','data/manifest.json','Tools used.docx','7. Prototype/README.md','7. Prototype/Operator-study.md','7. Prototype/DESIGN.md','7. Prototype/design-review.txt','2. Survey/Published-surveys.md','2. Survey/Fieldwork.md','2. Survey/Questionnaire.md','3. Interviews/Guide.md','3. Interviews/Secondary-alternative.md','3. Interviews/Session-sheet.md']:
    copy(path)
for patt in ['src/*.py','tests/*.py','tests/*.cjs','app/*.py','app/*.css','outputs/figures/**/*.png','outputs/figures/**/*.svg','outputs/tables/**/*.csv','outputs/tables/**/*.json','outputs/models/deliverai_v1/*.joblib','outputs/models/deliverai_v1/*.json','data/processed/**/*.parquet','data/processed/split.json','1. Research/*.md','1. Research/*.png','4. Canvases*/*.md','5. 5 Whys/*.md','6. Idea & Features/*.md','7. Prototype/screenshots/*.png','8. Pitch video/*.mp4','8. Pitch video/*.srt','8. Pitch video/*.txt','8. Pitch video/*.md']:
    for p in Path('.').glob(patt):
        if p.name!='heldout_scores.parquet':copy(p)
for p in Path('notebooks').glob('*.ipynb'):
    copy(p,Path('.venv/audit7')/p)
for n in ['technical_report.docx','technical_report.pdf','presentation.pptx','schema_audit.md','data_dictionary.md','phase4_sha256.json','phase2.md','phase3.md','phase4.md']:
    copy('reports/'+n)
for file in (root/'reports').glob('phase*.md'):
    import re
    t=re.sub(r' · \[Reading copy\]\(.*?\.html\)| · \[HTML reader\]\(.*?\.html\)','',file.read_text(encoding='utf8'))
    t=t.replace('](../README.md)','](../REPRODUCE.md)').replace('](decisions.md)','](../FINAL_AUDIT.md)')
    file.write_text(t,encoding='utf8')
print('Staged',sum(p.is_file() for p in root.rglob('*')),'files')

