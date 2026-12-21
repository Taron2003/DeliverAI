# DeliverAI data dictionary

All CSVs are ingested as strings to preserve prefixes and original spelling. Dtypes below follow explicit conversion. Currency is interpreted as BRL. Timestamp fields have no timezone offset. Counts refer to development-linked records before eligibility screening, except that reviews must be answered before the cutoff. Geography and translation are reference tables. See schema_audit.md for full raw dimensions.

A blocked field may be inspected retrospectively but must never enter prediction. Conditional fields need independent as-of evidence. Keys align records only. Missing counts are before learned preprocessing.

## orders

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
order_id | Order key | key | string | 55121 | 0 | 0 | 55121 | join only
customer_id | Order-specific customer key | key | string | 55121 | 0 | 0 | 55121 | join only
order_status | Snapshot status | categorical | string | 55121 | 0 | 0 | 8 | blocked
order_purchase_timestamp | Checkout proxy | timestamp | datetime64[us] | 55121 | 0 | 0 | 54822 | calendar only
order_approved_at | Payment approval | timestamp | datetime64[us] | 55121 | 81 | 0 | 51880 | blocked
order_delivered_carrier_date | Carrier handoff | timestamp | datetime64[us] | 55121 | 1319 | 0 | 50236 | blocked
order_delivered_customer_date | Customer delivery | timestamp | datetime64[us] | 55121 | 1993 | 0 | 52657 | blocked
order_estimated_delivery_date | Promised delivery | timestamp | datetime64[us] | 55121 | 0 | 0 | 335 | label and conditional lead time

## customers

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
customer_id | Order-specific customer key | key | string | 55121 | 0 | 0 | 55121 | join only
customer_unique_id | Persistent buyer key | key | string | 55121 | 0 | 0 | 53386 | join only
customer_zip_code_prefix | Destination postal prefix | key | string | 55121 | 0 | 0 | 13031 | join only
customer_city | Destination city | categorical | string | 55121 | 0 | 0 | 3521 | conditional reference or basket
customer_state | Destination state | categorical | string | 55121 | 0 | 0 | 27 | conditional reference or basket

## order_items

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
order_id | Parent order | key | string | 62159 | 0 | 0 | 54519 | join only
order_item_id | Line sequence within order | numeric | float64 | 62159 | 0 | 0 | 21 | conditional reference or basket
product_id | Catalog key | key | string | 62159 | 0 | 0 | 20103 | join only
seller_id | Merchant key | key | string | 62159 | 0 | 0 | 1993 | join only
shipping_limit_date | Seller dispatch deadline | timestamp | datetime64[us] | 62159 | 0 | 0 | 52263 | blocked
price | Line price (BRL) | numeric | float64 | 62159 | 0 | 0 | 4038 | conditional reference or basket
freight_value | Allocated line freight (BRL) | numeric | float64 | 62159 | 0 | 0 | 5120 | conditional reference or basket

## products

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
product_id | Catalog key | key | string | 20103 | 0 | 0 | 20103 | join only
product_category_name | Portuguese category | categorical | string | 20103 | 464 | 0 | 72 | conditional reference or basket
product_name_lenght | Name length (characters) | numeric | float64 | 20103 | 464 | 0 | 63 | conditional reference or basket
product_description_lenght | Description length (characters) | numeric | float64 | 20103 | 464 | 0 | 2585 | conditional reference or basket
product_photos_qty | Photo count | numeric | float64 | 20103 | 464 | 0 | 18 | conditional reference or basket
product_weight_g | Weight (g) | numeric | float64 | 20103 | 2 | 0 | 1687 | conditional reference or basket
product_length_cm | Length (cm) | numeric | float64 | 20103 | 2 | 0 | 99 | conditional reference or basket
product_height_cm | Height (cm) | numeric | float64 | 20103 | 2 | 0 | 99 | conditional reference or basket
product_width_cm | Width (cm) | numeric | float64 | 20103 | 2 | 0 | 90 | conditional reference or basket

## sellers

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
seller_id | Merchant key | key | string | 1993 | 0 | 0 | 1993 | join only
seller_zip_code_prefix | Origin postal prefix | key | string | 1993 | 0 | 0 | 1572 | join only
seller_city | Origin city | categorical | string | 1993 | 0 | 0 | 467 | conditional reference or basket
seller_state | Origin state | categorical | string | 1993 | 0 | 0 | 23 | conditional reference or basket

## geolocation

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
geolocation_zip_code_prefix | Postal prefix | key | string | 1000163 | 0 | 0 | 19015 | join only
geolocation_lat | Latitude (degrees) | numeric | float64 | 1000163 | 0 | 0 | 717372 | conditional reference or basket
geolocation_lng | Longitude (degrees) | numeric | float64 | 1000163 | 0 | 0 | 717615 | conditional reference or basket
geolocation_city | City | categorical | string | 1000163 | 0 | 0 | 8011 | conditional reference or basket
geolocation_state | State | categorical | string | 1000163 | 0 | 0 | 27 | conditional reference or basket

## order_payments

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
order_id | Parent order | key | string | 57954 | 0 | 0 | 55120 | join only
payment_sequential | Payment sequence | numeric | float64 | 57954 | 0 | 0 | 29 | blocked
payment_type | Method | categorical | string | 57954 | 0 | 0 | 4 | blocked
payment_installments | Installment count | numeric | float64 | 57954 | 0 | 0 | 22 | blocked
payment_value | Payment amount (BRL) | numeric | float64 | 57954 | 0 | 0 | 19393 | blocked

## order_reviews

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
review_id | Review identifier, may repeat | key | string | 51107 | 0 | 0 | 50597 | join only
order_id | Parent order | key | string | 51107 | 0 | 0 | 50751 | join only
review_score | Score (1–5) | numeric | float64 | 51107 | 0 | 0 | 5 | blocked
review_comment_title | Free-text heading | text | string | 51107 | 51107 | 0 | 0 | blocked
review_comment_message | Free-text comment | text | string | 51107 | 29705 | 0 | 19107 | blocked
review_creation_date | Survey creation | timestamp | datetime64[us] | 51107 | 0 | 0 | 436 | blocked
review_answer_timestamp | Response time | timestamp | datetime64[us] | 51107 | 0 | 0 | 50524 | blocked

## translation

field | definition | role | dtype | rows | blank | parse_errors | distinct | availability
--- | --- | --- | --- | --- | --- | --- | --- | ---
product_category_name | Portuguese category | categorical | string | 71 | 0 | 0 | 71 | conditional reference or basket
product_category_name_english | English category | categorical | string | 71 | 0 | 0 | 71 | conditional reference or basket

## Development order records

field | dtype | availability | definition | missing
--- | --- | --- | --- | ---
order_id | string | key | Alignment and duplicate checks only | 0
day | datetime64[us] | split | Purchase date as recorded, local calendar assumed | 0
actual_day | datetime64[us] | blocked | Receipt date for eligibility and maturity only | 0
promised_days | int64 | ETA | Promised date minus purchase date, calendar days | 0
delivery_days | float64 | blocked | Receipt minus purchase date in calendar days | 0
delay_days | float64 | blocked | Receipt minus promised date in signed calendar days | 0
late | int64 | target | 1 if actual day exceeds promise day, otherwise 0 | 0
customer_state | string | destination | Two-letter destination state | 0
item_count | int64 | basket | Count of item rows, including repeated products | 0
product_count | int64 | basket | Distinct products in order | 0
seller_count | int64 | seller | Distinct sellers in order | 0
distance_mean_km | float64 | geography | Item-weighted mean among located lines, km | 597
distance_max_km | float64 | geography | Largest located line distance, km | 597
located_items | int64 | audit | Number of lines with both endpoints | 0
same_state_share | float64 | seller | Fraction of lines with seller state equal to destination | 0
origin_states | int64 | seller | Distinct seller states | 0
price_brl | float64 | basket | Total line prices, excluding freight, BRL | 0
freight_brl | float64 | basket | Total allocated freight on all lines, BRL | 0
weight_g | float64 | catalog | Sum of line weights in grams, missing if incomplete | 16
volume_cm3 | float64 | catalog | Sum of length × height × width in cubic cm, missing if incomplete | 16
freight_ratio | float64 | basket | Freight divided by positive price, unitless | 0
category | string | catalog | Modal known line category, alphabetical tie break, English when mapped | 904
origin_state | string | seller | Modal seller state by line, alphabetical tie break | 0
month | int32 | calendar | Purchase month 1–12 | 0
weekday | int32 | calendar | Purchase weekday, Monday 0 through Sunday 6 | 0
period | str | audit | Purchase year-month for trend summaries | 0
distance_coverage | float64 | audit | Located lines divided by item count | 0

Calendar is the only enabled predictor group. Destination, ETA, basket, seller, catalog and geography are conditional. No dated catalog or coordinate history establishes their availability. Audit, key, split, target and blocked columns cannot become direct predictors. Membership contains order key, purchase day and partition. Fold indices contain order key, fold number and train or validation role.
