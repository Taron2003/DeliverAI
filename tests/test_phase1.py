from datetime import date, timedelta
import re
from urllib.parse import unquote
from zipfile import ZipFile

from src import research as r


def test_window_filters_before_message_access(monkeypatch):
    # Boundary fixtures have no review text. Accessing any would raise KeyError.
    orders = [{"order_id": d, "order_purchase_timestamp": d}
              for d in ("2016-12-31", r.FIRST, r.STOP)]
    orders.extend({"order_id": str(i), "order_purchase_timestamp": str(day)}
                  for i, day in enumerate(date(2018, 1, 1)
                  + timedelta(days=j) for j in range(401)))
    reviews = [{"order_id": "2016-12-31"}, {"order_id": r.STOP},
               {"order_id": r.FIRST, "review_answer_timestamp": r.STOP},
               {"order_id": r.FIRST, "review_answer_timestamp": "2016-12-31"}]
    monkeypatch.setattr(r, "rows", {"orders": orders, "order_reviews": reviews}.__getitem__)
    assert r.sample()[:3] == (1, 0, 0)


def test_research_snapshot():
    assert (r.FIRST, r.STOP) == ("2017-01-01", "2017-04-01")
    n, total, size, counts, groups = r.sample()
    assert (n, total, size) == (5262, 3886, 1694)
    assert list(counts[k] for k in [*r.RULES, "Delay"]) == [599, 145, 116, 122, 42]
    assert all(len(group) == 8 for group in groups.values())
    assert len(set(sum(groups.values(), []))) == 48
    assert r.report() == (r.ROOT / "1. Research/review-counts.md").read_text(encoding="utf8")


def test_deliverables():
    for i in range(1, 7):
        folder = next(r.ROOT.glob(f"{i}. *"))
        files = list(folder.glob("*.md"))
        assert files
        for path in files:
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
                if not target.startswith("https://"):
                    assert (folder / unquote(target)).is_file()
    with ZipFile(r.ROOT / "Tools used.docx") as doc:
        assert doc.testzip() is None
        assert b"No participant interviews" in doc.read("word/document.xml")

