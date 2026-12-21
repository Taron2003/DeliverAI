"""Local smoke and prediction tests. Uses no holdout examples or training."""
from pathlib import Path
import sys
import pytest
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import evidence
from src.predict import load_pipeline


def screen(name):
    app = AppTest.from_file(str(ROOT / "app/app.py"), default_timeout=45)
    app.query_params["page"] = name
    app.run()
    assert not app.exception and not app.error
    return app


def content(app):
    return " ".join(x.proto.body for x in app.get("html"))


def test_filters():
    app = screen("Overview")
    assert "43,335" in content(app)
    app.selectbox[0].select("All dates").run()
    assert "49,791" in content(app)
    app.selectbox[1].select("RJ").run()
    assert "6,633" in content(app)
    app.selectbox[2].select("Bed bath table").run()
    assert "6,633" not in content(app) and not app.error
    app.button[0].click().run()
    assert "43,335" in content(app)


def test_input_flow():
    app = screen("Assess order")
    app.button[0].click().run()
    assert app.warning and 'class="score"' not in content(app)
    model, meta = load_pipeline()
    for day in [4, 1]:
        app.selectbox[0].select("SP")
        app.selectbox[1].select(day)
        app.text_input[0].input("20")
        app.button[0].click().run()
        frame = pd.DataFrame([[20, "SP", day]], columns=meta["features"])
        expected = model.predict_proba(frame)[0, 1]
        assert f"{expected:.6f}" in content(app)
        assert ("Flagged for review" in content(app)) == (expected >= meta["threshold"])
        app.text_input[0].input("66").run()
        assert 'class="score"' not in content(app)
        app.button[0].click().run()
        assert app.warning and not app.error


@pytest.mark.parametrize("args", [(None, 2, "20"), ("XX", 1, "20"), ("SP", 7, "20"),
                                  ("SP", None, "20"), ("SP", 0, "1.5"), ("SP", 0, "-1"),
                                  ("SP", 0, ""), ("SP", 0, "66"), ("SP", 0, "abc")])
def test_rejected(args):
    with pytest.raises(ValueError):
        evidence.assess(*args)


def test_missing_model(monkeypatch, tmp_path):
    monkeypatch.setattr(evidence, "MODEL", tmp_path)
    monkeypatch.setattr(evidence, "manifest", lambda: load_pipeline()[1])
    with pytest.raises(FileNotFoundError):
        evidence.assess("SP", 4, "20")


def test_pages():
    assert "12,606" in content(screen("Model analytics"))
    assert "Methodology" in content(screen("Methodology"))

