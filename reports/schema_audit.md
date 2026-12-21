# Olist structural audit

CSV hashes, headers and record widths passed.

Table | Rows | Columns | Key | Distinct populated | Blank rows | Extra occurrences | Max frequency
---|---:|---:|---|---:|---:|---:|---:
customers | 99441 | 5 | customer_id | 99441 | 0 | 0 | 1
customers | 99441 | 5 | customer_unique_id | 96096 | 0 | 3345 | 17
customers | 99441 | 5 | customer_zip_code_prefix | 14994 | 0 | 84447 | 142
orders | 99441 | 8 | order_id | 99441 | 0 | 0 | 1
orders | 99441 | 8 | customer_id | 99441 | 0 | 0 | 1
order_items | 112650 | 7 | order_id order_item_id | 112650 | 0 | 0 | 1
order_items | 112650 | 7 | order_id | 98666 | 0 | 13984 | 21
order_items | 112650 | 7 | product_id | 32951 | 0 | 79699 | 527
order_items | 112650 | 7 | seller_id | 3095 | 0 | 109555 | 2033
order_payments | 103886 | 5 | order_id payment_sequential | 103886 | 0 | 0 | 1
order_payments | 103886 | 5 | order_id | 99440 | 0 | 4446 | 29
order_reviews | 99224 | 7 | order_id review_id | 99224 | 0 | 0 | 1
order_reviews | 99224 | 7 | order_id | 98673 | 0 | 551 | 3
order_reviews | 99224 | 7 | review_id | 98410 | 0 | 814 | 3
products | 32951 | 9 | product_id | 32951 | 0 | 0 | 1
products | 32951 | 9 | product_category_name | 73 | 610 | 32268 | 3029
sellers | 3095 | 4 | seller_id | 3095 | 0 | 0 | 1
sellers | 3095 | 4 | seller_zip_code_prefix | 2246 | 0 | 849 | 49
geolocation | 1000163 | 5 | geolocation_zip_code_prefix | 19015 | 0 | 981148 | 1146
translation | 71 | 2 | product_category_name | 71 | 0 | 0 | 1

Child → lookup | Field | Matched child rows | Unmatched nonblank rows | Unmatched distinct keys | Unused lookup keys | Max child rows per matched key | Max lookup rows per matched key
---|---|---:|---:|---:|---:|---:|---:
orders → customers | customer_id | 99441 | 0 | 0 | 0 | 1 | 1
order_items → orders | order_id | 112650 | 0 | 0 | 775 | 21 | 1
order_payments → orders | order_id | 103886 | 0 | 0 | 1 | 29 | 1
order_reviews → orders | order_id | 99224 | 0 | 0 | 768 | 3 | 1
order_items → products | product_id | 112650 | 0 | 0 | 0 | 527 | 1
order_items → sellers | seller_id | 112650 | 0 | 0 | 0 | 2033 | 1
products → translation | product_category_name | 32328 | 13 | 2 | 0 | 3029 | 1
customers → geolocation | customer_zip_code_prefix | 99163 | 278 | 157 | 4178 | 142 | 1146
sellers → geolocation | seller_zip_code_prefix | 3088 | 7 | 7 | 16776 | 49 | 965
