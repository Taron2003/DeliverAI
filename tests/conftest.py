"""Explicit receipt of optional source inputs in the distribution only."""
from pathlib import Path
import pytest

ROOT=Path(__file__).resolve().parents[1]


def pytest_collection_modifyitems(items):
    raw={'test_snapshot','test_research_snapshot','test_raw_labels_and_basket_reconciliation'}
    for item in items:
        if item.name in raw and not any((ROOT/'data/raw').glob('*.csv')):
            item.add_marker(pytest.mark.skip(reason='Restore the nine Olist CSV files for raw reconciliation.'))
        if item.name=='test_private_score_digest':
            item.add_marker(pytest.mark.skipif(
                not (ROOT/'data/processed/phase4/heldout_scores.parquet').exists(),
                reason='Private per-order test predictions intentionally excluded. Do not recreate.'))

