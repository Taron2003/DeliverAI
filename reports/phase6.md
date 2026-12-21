# DeliverAI academic review pack

**Phase 6 • 20 December 2026.** The report, deck and prototype pitch are drafts for individual review. No submission or messaging has taken place. The archive contains reading copies and both executed notebooks. It excludes raw data, model binaries, local environments and holdout records. Reproduction requires the trusted project workspace. The archive alone cannot run the app.

## Reading order

- [Technical report](technical_report.pdf) and [editable original](technical_report.docx). All 17 sections in the professor’s order. Five numbered figures and four tables. Student-paper layout with page numbers, one-inch margins, double-spaced narrative and hanging references. Replace the five bracketed fields on the title page, review all writing and export the final PDF again.
- [Presentation](presentation.pptx). Fifteen slides, with speaker notes and evidence references. Use Presenter View to rehearse. [Defense practice](oral_defense.pdf) contains 44 questions. Start with the definition of late, reconstruct the confusion matrix, and explain what evidence could invalidate the proposed workflow.
- [Executed Part I](../notebooks/01_data_preprocessing_eda.ipynb) and [Part II](../notebooks/02_machine_learning.ipynb). Preserve the single-use test boundary. No rerun, model training, calibration or holdout evaluation took place in Phase 6.
- [Research synthesis](../1.%20Research/Synthesis.md) and [separate assignment checklists](requirements_traceability.md). The eight numbered folders contain secondary evidence, unused instruments, provisional analyses, technical prototype checks and pitch materials.
- [Pitch](../8.%20Pitch%20video/DeliverAI.mp4) and [storyboard](../8.%20Pitch%20video/Storyboard.md). The synthetic voice is Microsoft Zira. This is a narrated sequence of slides and captured application states. Use the recording guide for your own screen and voice.
- [Technology and AI disclosure](../Tools%20used.docx). Review it against your own contributions. Confirm the university policy and the individual-work requirement before presenting any assisted material as coursework.

## Evidence audit

Subject | Record and check
---|---
Data and target | Data manifest, Phase 2 eligibility, join audit, day boundary, order distributions and missingness. The historical view and the final fit have different denominators.
Exploration | by_period.csv, by_customer_state.csv, by_category.csv, spearman.csv and distance interaction figure. Development data only.
Research | Review-counts and reading ledger. No surveys or interviews were conducted. Neither the absence of required fieldwork nor consent to an alternative can be inferred from the folder screenshot.
Training | Archived Phase 3 baseline confusion counts. Phase 4 cv.csv reconciled with all 14 search.csv rows and the report table. Each candidate has three chronological folds.
Final evidence | final.json arithmetic, reliability bins, model_terms.csv, groups.csv and importance.csv. The 29 Phase 4 checksums match the original register. All five report figures match source image hashes.
Media | Word rendered 17 report pages, two disclosure pages and six defense pages. PowerPoint opened and exported all 15 slides. Four native chart series match saved values. The two embedded screenshots match original pixels. The MP4 decoded with non-silent AAC audio, H.264 video and English subtitles. Frame samples show both order decisions.
References | Olist’s Kaggle landing page and archived source metadata, the Ofcom report, JMLR author and publication information and the PLOS citation were checked. Secondary articles in the research register were checked at publisher or index level. No claim of full-text replication or verification of individual reviewer identities.
Residual limitations | Desktop rendering and code checks do not guarantee platform-independent pagination, live screen reader access or usability. The prior design check still lists open items. The individual presentation and defense remain student work.

[Decision history](decisions.md) and [prior clarification draft](phase1.md) document outstanding academic approvals. Stop before Phase 7.

## Rebuilding production files in the original workspace

Run from the project root. No production script requires a new experiment. Use a copy when editing to preserve the reviewed artifacts. In particular, the report builder resets the title page to its blank template.

1. Use the bundled Python environment with python-docx, Pillow and pypdfium2 to run reports/phase6/report.py, reports/build_tools.py and reports/phase6/defense.py. Export the Word files using installed Office. The render.ps1 word command exports the report and disclosure. Export the defense separately from Word.
2. Point NODE_PATH at the bundled node_modules containing @oai/artifact-tool and Playwright. Run node reports/phase6/deck.mjs, then run reports/phase6/render.ps1 slides with PowerPoint installed. The slide exports go to .venv/review6.
3. Launch the application on port 8502. Run node reports/phase6/demo.cjs with Chrome installed, then reports/phase6/voice.ps1 with Microsoft Zira installed as the second SAPI voice. The Windows build used imageio-ffmpeg 0.8.2 in .venv/media. Run reports/phase6/video.py to encode the timed demonstration. A different system voice can change timings.
4. Run reports/phase6/proof.py for report and disclosure page images, then reports/phase6/verify.py using the bundled Python runtime for artifact checks. These checks expect the reviewed versions, including the recorded duration. The verification log is in phase6-checks.txt.

