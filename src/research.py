"""Phase 1 only. No labels, ratings, order status, identifiers or text exported."""
import csv
import hashlib
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
FIRST, STOP = "2017-01-01", "2017-04-01"
RULES = {
    "Timing": r"\b(?:praz\w*|atras\w*|demor\w*|rapi\w*|adiant\w*|antes|previst\w*)\b",
    "Information": r"\b(?:rastre\w*|inform\w*|avis\w*|notific\w*|contat\w*|atend\w*|respond\w*|respost\w*|retorn\w*)\b",
    "Nonreceipt wording": r"\b(?:nao|nunca|nem)\s+(?:(?:me|foi|o|a|ainda)\s+){0,2}(?:receb\w*|cheg\w*|entreg\w*)\b",
    "Condition or mismatch": r"\b(?:defeit\w*|quebrad\w*|avari\w*|danific\w*|errad\w*|diferent\w*|troc\w*|falt\w*)\b",
}


def rows(table):
    with (RAW / f"olist_{table}_dataset.csv").open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def sample():
    dates = {r["order_id"]: r["order_purchase_timestamp"][:10] for r in rows("orders")}
    allowed = {k for k, d in dates.items() if FIRST <= d < STOP}
    future = {d for d in dates.values() if d >= STOP}
    if not allowed or len(future) < 400:
        raise ValueError("Unexpected development window")
    candidates = []
    total = 0
    for r in rows("order_reviews"):
        if r["order_id"] not in allowed:
            continue
        if not dates[r["order_id"]] <= r["review_answer_timestamp"][:10] < STOP:
            continue
        total += 1
        msg = r["review_comment_message"].strip()
        if not msg:
            continue
        plain = unicodedata.normalize("NFKD", msg.lower()).encode("ascii", "ignore").decode()
        tags = tuple(k for k, pattern in RULES.items() if re.search(pattern, plain))
        rank = hashlib.sha256(f"42:{r['order_id']}:{r['review_id']}".encode()).digest()
        candidates.append((rank, tags, msg))
    groups = {key: [] for key in [*RULES, "Other"]}
    counts = Counter()
    groups["Delay"] = []
    for rank, tags, msg in sorted(candidates):
        plain = unicodedata.normalize("NFKD", msg.lower()).encode("ascii", "ignore").decode()
        if re.search(r"\b(?:atras\w*|demor\w*)\b", plain):
            counts["Delay"] += 1
            if len(groups["Delay"]) < 8:
                groups["Delay"].append(msg)
        counts.update(tags)
        group = tags[0] if tags else "Other"
        if len(groups[group]) < 8:
            groups[group].append(msg)
    return len(allowed), total, len(candidates), counts, groups


def report():
    n, total, size, counts, groups = sample()
    lines = ["# Review language in early Olist orders", "",
             f"Purchases and answers from {FIRST} up to but excluding {STOP}.",
             f"{n:,} orders in the purchase window. {total:,} review records answered inside the window on or after purchase day. {size:,} nonblank messages.",
             "", "Language screen | Messages | Share of nonblank messages | Each block ≈ 2 percentage points",
             "---|---:|---:|---"]
    for name in [*RULES, "Delay"]:
        share = counts[name] / size
        lines.append(f"{name} | {counts[name]} | {share:.1%} | {'█' * round(50 * share)}")
    lines.extend(["", "Categories overlap. Delay is a narrower timing screen added after reading the first sample. These are word matches, not rates of events, sentiment or satisfaction.",
                  "", "Reading groups in rank order (see review-notes.md)"])
    for k, messages in groups.items():
        lines.append(f"- {k} — {len(messages)}")
    return "\n".join(lines) + "\n"


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, _, size, counts, _ = sample()
    names = sorted(counts, key=counts.get)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    fig.subplots_adjust(left=.29, right=.92, top=.76, bottom=.21)
    bars = ax.barh(names, [counts[k] for k in names], height=.58,
                   color=["#a94d29" if k == "Delay" else "#116660" for k in names])
    ax.bar_label(bars, labels=[f"{counts[k]}   ({counts[k]/size:.1%})" for k in names],
                 padding=6, fontsize=11)
    ax.set_xlim(0, max(counts.values()) * 1.22)
    ax.set_xticks([])
    ax.tick_params(length=0, labelsize=11)
    ax.spines[:].set_visible(False)
    fig.text(.055, .88, "What shoppers mentioned in early Olist reviews",
             fontsize=18, weight="bold", color="#15344b")
    fig.text(.055, .81, f"{size:,} nonblank messages  /  January–March 2017  /  overlapping word matches", fontsize=11)
    fig.text(.055, .12, "Delay terms are a subset of timing terms. Counts measure language, not verified late deliveries.", fontsize=10)
    fig.text(.055, .055, "Source: Olist public review messages. Selection and Portuguese rules in src/research.py.", color="#425665", fontsize=9)
    fig.savefig(ROOT / "1. Research/review-language.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    (ROOT / "1. Research/review-counts.md").write_text(report(), encoding="utf-8")
    figure()
