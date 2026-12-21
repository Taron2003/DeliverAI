"""Accessible reader copy of the executed notebook. Does not run any analysis."""
from pathlib import Path
import nbformat
from nbconvert import HTMLExporter

notebook = Path(__file__).resolve().parents[1]/'notebooks/01_data_preprocessing_eda.ipynb'
nb = nbformat.read(notebook,as_version=4)
descriptions = [
    'Time to delivery and signed delay have long right tails. The late class contains 2,487 of 49,791 orders.',
    'The late share rises from 4.18% in October 2017 to 12.26% in November. Recent months have shorter follow-up.',
    'Among high-volume destinations, Rio de Janeiro has a higher late share than São Paulo. Category differences are smaller.',
    'Late shares generally rise with freight and distance. Most orders contain one item.',
    'For distances above 2,000 km the late share is 20.1% with 22–28 promised days versus 6.5% with 29–65 days.',
    'Spearman correlations of mean distance with duration and the late indicator are 0.525 and 0.052 respectively.',
    'Price, freight and weight have long upper tails in both late and on-time groups.'
]
images=[o for c in nb.cells for o in c.get('outputs',[]) if 'image/png' in o.get('data',{})]
for o,desc in zip(images,descriptions,strict=True):
    o.metadata['image/png']={'alt':desc,'width':980}
exporter=HTMLExporter()
exporter.exclude_input=True
html,_=exporter.from_notebook_node(nb)
for desc in descriptions:
    if desc not in html:
        html=html.replace('No description has been provided for this image',desc,1)
assert all(d in html for d in descriptions) and html.count('data:image/png;base64,')>=7
notebook.with_suffix('.html').write_text(html,encoding='utf8')
