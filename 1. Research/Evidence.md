# DeliverAI research brief
20 December 2026 · Secondary research only

**Decision under study.** When a new order enters a store, should an operations specialist check its promised date before dispatch? A shopper needs an accurate account of what is known. An analyst would need a reason to spend scarce review time. The evidence supports investigating that distinction. It does not establish that anyone will use the proposed score.

## Findings and design consequences

1. **Time and promise have different meanings.** Some shoppers praised an early arrival. One accepted a late arrival and another sought help. Treat promise compliance as the narrow ML task and measure experience separately. Never convert a delay flag to a satisfaction score. See O1, P1 and P2.
2. **A customer can have a problem even when a system shows delivery.** Two nonreceipt examples describe a conflict with recorded status. A merchant reported a tracking failure caused by a carrier match. Preserve the distinction between predicted risk, confirmed delay and a service dispute. See O1 and M1.
3. **Other problems compete for attention.** Damaged goods, wrong items and returns also appear. A targeted delay model will miss these by design. Present limits prominently and keep resolution decisions with staff.
4. **The intervention is untested.** The strongest evidence here concerns past experiences. There is no observed capacity, preferred threshold, alert channel, willingness to act or preventable loss estimate. Test these before proposing automatic communication.

## Source register and critical appraisal

All web sources consulted 20 December 2026. This is a targeted narrative review. English and Portuguese searches combined delivery promises, late arrival, customer satisfaction, retailer loyalty, parcel surveys, Brazil, tracking and merchant reviews. Prioritize original survey publishers, research abstracts with methods, first-party product documentation and individual reviews. Exclude unattributed statistics, automated merchant summaries, rehosted Olist tables and studies exposing Olist test performance. Survey details are compared in [Published surveys](../2.%20Survey/Published-surveys.md).

ID | Source and locator | Evidence and boundary
---|---|---
O1 | Olist, [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), orders and reviews. See [counts](review-counts.md) and [reading notes](review-notes.md) | Public historical comments. Reviewer selection, early answer cutoff and language ambiguity limit inference.
S1 | Ofcom, [Measuring user experience of parcel delivery to residential addresses](https://www.ofcom.org.uk/siteassets/resources/documents/postal-services/monitoring-reports/2023-2024/pmr-2024-measuring-user-experience-of-parcel-delivery-to-residential-addresses.pdf?v=383937), 2024, methodology and summary | UK recipient experience across carriers. Composite delay/failure question cannot estimate Brazilian order lateness.
S2 | ACSI, [Retail and Consumer Shipping Study 2021–2022](https://www.theacsi.org/wp-content/uploads/2022/02/ACSI_RetailAndConsumerShippingStudy2021-22_PR_FINAL1.pdf), 1 March 2022, online retail and methodology | US industry satisfaction index. Many parts of shopping contribute.
S3 | NIC.br / Cetic.br, [TIC Domicílios 2024](https://cetic.br/media/docs/publicacoes/2/20250512120132/tic_domicilios_2024_livro_eletronico.pdf#page=86), p. 86 | Brazilian barriers to purchase. Includes nonbuyers, unlike Olist.
P1 | Nozari & Alavi (2026), [Please Arrive On Time](https://doi.org/10.1177/10591478261437451), Production and Operations Management, abstract | Over 11 million purchases on one marketplace. The authors report both early and delayed delivery associated with more rating activity and lower rating valence. Ratings may overrepresent unusual experiences. The early praise in O1 cautions against applying an average effect to individuals.
P2 | Rodrigues & Patah (2025), [Fidelização do cliente no e-commerce](https://doi.org/10.5585/2025.24492), Revista Brasileira de Marketing 24(3), [indexed abstract](https://openurl.ebsco.com/contentitem/doi%3A10.5585/2025.24492?id=ebsco%3Adoi%3A10.5585%2F2025.24492) | Logistic regression on 20 million Brazilian retail sales from 2020–21. Limited overall loyalty relevance with differences for deadlines over two days. Single pandemic-era case. Avoid retention claims.
C1 | Shopify, [Manual delivery dates](https://help.shopify.com/en/manual/fulfillment/setup/delivery-expectations/manual-delivery-dates) | Fulfillment plus transit estimates can form a checkout range. Olist availability must still be established separately.
C2 | AfterShip, [Global package tracking](https://www.aftership.com/track), status and notifications | Describes shipment events, exceptions and estimated arrival. No independent performance test here.
M1 | Shopify App Store, [CWILL tracking reviews](https://apps.shopify.com/parcelpanel/reviews), dated entries below | Merchant accounts of app use. Dynamic order and edits limit replication. No verified operator interviews.

## Competitive comparison

Product | Decision supported | What to borrow | What DeliverAI will leave out
---|---|---|---
Shopify manual dates (C1) | Promise a range at checkout | Show the reference promise clearly | Creating new promises
AfterShip (C2) | Follow an existing shipment | Distinguish status from estimates | Carrier feeds and live exceptions
CWILL (M1) | Let shoppers inspect tracking progress | Clear context and ability to verify information | Merchant system integration
DeliverAI proposal | Review one order before dispatch | Explain uncertain risk and the limitations of historical evidence | Automatic outreach, guarantees, autonomous intervention

This comparison covers documented features only. It does not establish a unique market gap.

## Stakeholders and validation priorities

Stakeholder | Decision and exposure | Missing evidence
---|---|---
Operations specialist, primary | Whether to review a case before release. False alarms consume capacity | Actual authority, queue size, safe actions and available fields
Support lead, primary | What staff can responsibly communicate | Escalation and evidence rules
Shopper, affected | Whether to wait or seek help. An incorrect warning could cause anxiety | Preferences and comprehension across contexts
Seller and carrier, indirect | May be blamed for a flag | Data accuracy and ability to correct records
Store owner and evaluator | Decide on deployment and academic validity | Costs, drift, fairness, independent execution and policy

**Next evidence that could reverse the design.** If staff cannot change anything before dispatch, drop the intervention framing and restrict the demo to historical risk analysis. If users interpret flags as facts, revise wording before expanding features.
![Language screen across 1,694 messages](review-language.png)
