# Source and integrity

Olist. (2021, October 1). *Brazilian E-Commerce Public Dataset by Olist* [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Retrieved 2026-12-20 (Yerevan) from the [official download](https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce). [Kaggle metadata](https://www.kaggle.com/api/v1/datasets/view/olistbr/brazilian-ecommerce) saved locally as metadata.json lists owner Olist, creator Francisco Magioli, license CC BY-NC-SA 4.0, currentVersionNumber 2, updated 2021-10-01. History also lists older versions through 7 and another 2. Use the update date and hashes to identify this snapshot. Avoid relying on the version integer alone. Keep raw data local and review attribution, noncommercial and share-alike terms before redistribution.

The source has order purchase, estimated delivery and customer delivery fields alongside basket, seller and customer records. These support a retrospective delivery study. The snapshot alone cannot establish when fields became visible, whether estimates changed or when observation ended.

## Reproduce from the repository root

On a fresh checkout, download the original ZIP from the link above or Kaggle’s Download button. Save as data/olist.zip. Compare Get-FileHash data/olist.zip -Algorithm SHA256 to [manifest.json](manifest.json). After a match, run the following in PowerShell with an empty raw directory.

~~~powershell
Expand-Archive -LiteralPath data/olist.zip -DestinationPath data/raw
.\.venv\Scripts\python.exe src/data.py
~~~

Never overwrite existing raw files. Investigate mismatches in a separate directory. A repackaged ZIP may differ even when CSVs match. With the archive absent the verifier checks CSVs only. The manifest records the first official download locally, with ordered headers including original spelling. These hashes detect drift and are not independent provider signatures.

[Structural audit](../reports/schema_audit.md) checks UTF-8 CSV records with quoted multiline text, field counts, keys as strings (preserving leading zeroes), relationship coverage and multiplicity. Only key fields are analyzed. Max counts refer to observed data. Blank keys are separate from unmatched populated keys. Type inference, chronology, completeness of non-key fields and outcome semantics await Part I.
