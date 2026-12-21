"""Read-only structural check. Never derive labels or print records."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
# First group is the proposed row key, except for repeated geo prefixes.
KEYS = {
    "customers": ["customer_id", "customer_unique_id", "customer_zip_code_prefix"],
    "orders": ["order_id", "customer_id"],
    "order_items": ["order_id order_item_id", "order_id", "product_id", "seller_id"],
    "order_payments": ["order_id payment_sequential", "order_id"],
    "order_reviews": ["order_id review_id", "order_id", "review_id"],
    "products": ["product_id", "product_category_name"],
    "sellers": ["seller_id", "seller_zip_code_prefix"],
    "geolocation": ["geolocation_zip_code_prefix"],
    "translation": ["product_category_name"],
}
# child table, field, parent lookup, optional different parent field
LINKS = [
    ("orders", "customer_id", "customers"),
    ("order_items", "order_id", "orders"),
    ("order_payments", "order_id", "orders"),
    ("order_reviews", "order_id", "orders"),
    ("order_items", "product_id", "products"),
    ("order_items", "seller_id", "sellers"),
    ("products", "product_category_name", "translation"),
    ("customers", "customer_zip_code_prefix", "geolocation", "geolocation_zip_code_prefix"),
    ("sellers", "seller_zip_code_prefix", "geolocation", "geolocation_zip_code_prefix"),
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit():
    manifest = json.loads((DATA / "manifest.json").read_text())
    files = manifest["files"]
    raw = DATA / "raw"
    require({p.name for p in raw.glob("*.csv")} == set(files), "CSV inventory changed")
    archive = DATA / "olist.zip"
    if archive.exists():
        with archive.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == manifest["archive_sha256"], "Archive changed")
        with ZipFile(archive) as z:
            require(sorted(z.namelist()) == sorted(files), "Unexpected archive entries")
            for name, spec in files.items():
                with z.open(name) as f:
                    require(hashlib.file_digest(f, "sha256").hexdigest() == spec["sha256"], name)
    counts = {}
    lines = ["# Olist structural audit", "", "CSV hashes, headers and record widths passed.",
             "", "Table | Rows | Columns | Key | Distinct populated | Blank rows | Extra occurrences | Max frequency",
             "---|---:|---:|---|---:|---:|---:|---:"]
    for table, groups in KEYS.items():
        name = "product_category_name_translation.csv" if table == "translation" else f"olist_{table}_dataset.csv"
        path = raw / name
        with path.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == files[name]["sha256"], name)
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, strict=True)
            header = next(reader)
            require(header == files[name]["columns"], name)
            indexes = [[header.index(k) for k in g.split()] for g in groups]
            buckets = [Counter() for g in groups]
            n = 0
            for n, row in enumerate(reader, 1):
                require(len(row) == len(header), name)
                for idx, bucket in zip(indexes, buckets):
                    key = row[idx[0]] if len(idx) == 1 else tuple(row[i] for i in idx)
                    if key and (len(idx) == 1 or all(key)):
                        bucket[key] += 1
        for group, bucket in zip(groups, buckets):
            counts[table, group] = bucket
            size = bucket.total()
            lines.append(f"{table} | {n} | {len(header)} | {group} | {len(bucket)} | {n-size} | {size-len(bucket)} | {max(bucket.values())}")
            if group == groups[0] and table not in ("geolocation", "order_reviews"):
                require(len(bucket) == n, table)
    lines += ["", "Child → lookup | Field | Matched child rows | Unmatched nonblank rows | Unmatched distinct keys | Unused lookup keys | Max child rows per matched key | Max lookup rows per matched key",
              "---|---|---:|---:|---:|---:|---:|---:"]
    for child, field, parent, *other in LINKS:
        left = counts[child, field]
        right = counts[parent, other[0] if other else field]
        common = left.keys() & right.keys()
        matched = sum(left[k] for k in common)
        lines.append(f"{child} → {parent} | {field} | {matched} | {left.total()-matched} | {len(left)-len(common)} | {len(right)-len(common)} | {max(left[k] for k in common)} | {max(right[k] for k in common)}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (ROOT / "reports/schema_audit.md").write_text(audit(), encoding="utf-8")
