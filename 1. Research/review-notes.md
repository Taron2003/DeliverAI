# Review reading record

## O1 • Selection and boundaries

The early purchase window 1 January through 31 March 2017 is permanently development-only. Apply the same upper boundary to answer dates and require answer day at or after purchase day. This limits spillover but underrepresents slow resolutions and later March purchases. No final split has been selected. Future test dates must start on or after 1 April 2017 and have zero overlap with this window. If incompatible, stop and revisit eligibility before using any test data.

Run the integrity audit then src/research.py. CSV parsing traverses the files locally. Review text is accessed by the analysis only after matching allowed order ID and answer day. No ratings, status, promised or actual delivery fields are analyzed. Nothing from reviews feeds the ML pipeline. No raw comments, names or IDs are exported.

Unit is one nonblank message. [Counts](review-counts.md) use case and accent normalization and overlapping Portuguese stems defined in [code](../src/research.py). For close reading, sort by SHA-256 of 42:order_id:review_id. Take the first eight per first matching rule in order Timing, Information, Nonreceipt, Condition, then unmatched Other. The first timing sample leaned positive. To look for counterexamples, add a separate eight matching atras* or demor* across all messages using the same rank. The resulting 48 texts were distinct. This was purposive and adaptive. No inference about theme proportions or saturation is justified.

## Reading ledger

Each cell below summarizes consecutive sample positions using English paraphrase of Portuguese text. Numbers indicate rank within group. These are AI interpretations of public writing. No interviews or translations presented as quotations. Allegations are unverified.

Group | 1–2 | 3–4 | 5–6 | 7–8
---|---|---|---|---
T Timing | Speed praised without context / faster delivery than expected | Fast seller and quality / punctual and intact | Early arrival and product praise / early arrival and satisfaction | Early arrival and workmanship / early arrival and product praise
I Information | Expectations exceeded / authenticity concern and reply pending | Delivery disputed and proof requested / good service | Plans contact about defect / rejects stock explanation | Missing goods and urgent follow-up / praises service and price
N Nonreceipt | Frustration at absence / cancellation after buying elsewhere | Reports no receipt / asks for help | Disputes delivered status / challenges freight charge | Distrust after nonreceipt / unsuccessful pickup despite listing
C Condition | Damaged item / perceived disrespect | Broken handle and reluctance to exchange / second purchase pending | Protective packaging praised / finish disliked and exchange sought | Wrong color / defect reported by email
O Other | Packaging praised / minimal acknowledgment | Missed attempt and absent call / partial quantity and refund request | Quality concern / manual language barrier | Delivery and seller praised / positive service and quality
D Delay | Wait considered worthwhile / deadline passed and item needed | Long wait with eventual receipt / late but still recommends | No explanation for wait / seeks help for prolonged wait | Long wait without context / cancellation and refund uncertainty

**Negative cases.** C5 mentions possible damage positively. C2 uses falta in a complaint about respect. I1 refers to meeting expectations. O3 concerns communication but missed the information rule. D4 still recommends the purchase. These examples rule out treating stem matches as sentiment, service failures or labels. A second Portuguese-speaking coder has not checked these interpretations.

## M1 • External merchant reviews

Read the first four individual entries displayed on the [CWILL listing](https://apps.shopify.com/parcelpanel/reviews) on 20 December 2026. Exclude the automated summary and vendor replies. Dates identify the entries as displayed. This small convenience sample reflects paying or trial users, with no verified identities.

- 12 November 2026 — a renewal and refund complaint. Exclude from evidence on delivery timing.
- 24 November 2026 — incorrect carrier assignment reportedly stalled updates until corrected. A missing update may signal an information problem.
- 11 October 2026 — support clarified a storefront performance issue and its relationship to tracking. Staff may need to understand which system is affected.
- 30 September 2026 — merchant valued on-site progress information and integration. This suggests an existing workflow worth asking about.

**Synthesis.** I3, N5, N8 and the carrier assignment account show different ways records and perceived experience can diverge. Neither source tells us whether early prediction would help. Verify an order before acting and test how a human interprets uncertainty. No existing review was counted as a survey response or participant.
