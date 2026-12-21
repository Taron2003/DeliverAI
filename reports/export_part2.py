"""Create the reader copy from the completed Part II notebook without refitting."""
from pathlib import Path
import nbformat
from nbconvert import HTMLExporter

path=Path(__file__).resolve().parents[1]/'notebooks/02_machine_learning.ipynb'
nb=nbformat.read(path,as_version=4)
descriptions=[
 'No learned model improves mean average precision over the prior. Fit times vary by complexity.',
 'Precision-recall curves show modest gains in the first two windows and weaker performance in the third.',
 'In fold three, all learned ROC curves have areas below 0.50.',
 'Every model has 36,043 true negatives, 2,026 false negatives and no positive alerts at 0.50.',
 'Training ROC AUC exceeds validation ROC AUC for all learned models, especially in fold three.',
 'Fourteen configurations and the development F1 cutoff of 0.04068.',
 'Holdout AP is 0.2214 and ROC AUC is 0.6701.',
 '2,155 positives were detected. Observed late rates exceed mean scores in all ten bins.',
 'Destination state has the greatest validation importance, followed by promised days.',
 'Recall varies from 10.65 percent in Minas Gerais to 99.69 percent in Rio de Janeiro state.'
]
images=[o for c in nb.cells for o in c.get('outputs',[]) if 'image/png' in o.get('data',{})]
for o,desc in zip(images,descriptions,strict=True):
    o.metadata['image/png']={'alt':desc,'width':1000}
exporter=HTMLExporter()
exporter.exclude_input=True
html,_=exporter.from_notebook_node(nb)
for desc in descriptions:
    if desc not in html:
        html=html.replace('No description has been provided for this image',desc,1)
assert all(d in html for d in descriptions) and html.count('data:image/png;base64,')>=5
path.with_suffix('.html').write_text(html,encoding='utf8')
