# Phase 1 handoff • 20 December 2026

**Secondary research and preparation completed. Original fieldwork and acceptance of substitutes remain open.** The screenshot lists Survey and Interviews folders with no minimum count, required method or express permission to replace primary collection. The master plan anticipates genuine participation. The ML brief requires individual work. The safest economical route is one written clarification before treating the alternative as sufficient.

## Suggested note to the professor, unsent

> May I use DeliverAI for both assignments, with separate evidence for each? For Design Thinking, would you accept a comparison of published surveys plus my unadministered questionnaire in the Survey folder, and a structured analysis of public shopper and merchant reviews plus an unused interview guide in the Interviews folder? I will clearly report zero original responses and interviews and label the personas as provisional. If original research is required, what minimum participants and roles do you expect? May I use disclosed Codex assistance for research, coding, testing, analysis, drafting and prototype development while independently checking, reproducing and defending the work?

Record the answer in decisions.md. If primary work is required, confirm consent and privacy arrangements, then collect actual responses and interviews. Revise the maps and product requirements with contrary evidence. If the alternative is approved, retain the zero counts and the lack of direct validation. The student remains responsible for independent understanding, later model approval, pitch recording and oral defense.

## Evidence and deliverables

- [Source appraisal, competitor comparison and stakeholders](../1.%20Research/Evidence.md), [screen results](../1.%20Research/review-counts.md), [visual](../1.%20Research/review-language.png) and [qualitative ledger](../1.%20Research/review-notes.md). Three survey sources, two academic abstracts, two product help pages, four merchant entries and early Olist reviews. Dynamic listings may change. No full-text claim for abstract-only sources.
- [Survey comparison](../2.%20Survey/Published-surveys.md) and [instrument](../2.%20Survey/Questionnaire.md). [Interview guide](../3.%20Interviews/Guide.md) and [evidence gaps](../3.%20Interviews/Secondary-alternative.md).
- [Personas and empathy maps](../4.%20Canvases%20%28Empathy%20Map%2C%20Persona%29/Canvases.md), [two 5 Whys paths](../5.%205%20Whys/Analysis.md) and [product requirements](../6.%20Idea%20%26%20Features/Requirements.md).
- Updated master plan, project guidance, two [traceability checklists](requirements_traceability.md), [decision log](decisions.md) and [tools disclosure](../Tools%20used.docx).

**Proposed scope.** A staff member checks a promise before dispatch. False alarms and actual authority remain unknown. Never interpret a review as a verified outcome. No production or satisfaction benefit has been demonstrated.

## Reproduce from repository root

~~~powershell
$env:MPLCONFIGDIR = "$PWD/.venv/mpl-cache"
.\.venv\Scripts\python.exe src/data.py
if ($LASTEXITCODE -ne 0) { throw "Verify snapshot first" }
.\.venv\Scripts\python.exe src/research.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_phase1.py
~~~

The audit verifies the original bytes. The research script regenerates counts and the figure. The tests check the date guard, observed counts, sample distinctness, local research links and disclosure structure. The reading ledger is a qualitative interpretation. To audit a position locally, import sample from src.research, then select sample()[-1][group][rank-1]. Keep raw text private. To regenerate the Word file, run reports/build_tools.py in the bundled document runtime with python-docx. A chart font-cache warning on first execution was addressed by setting the local cache above.

No notebook analysis, model fit, threshold, final split, prototype implementation, recruitment or external message. Phase 2 awaits authorization.
