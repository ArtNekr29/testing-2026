GET {{base_url}}/api/health
HTTP 200

GET {{base_url}}/api/books
[QueryStringParams]
q: Мастер
HTTP 200
[Asserts]
jsonpath "$[0].author" == "Михаил Булгаков"

GET {{base_url}}/api/books/1
HTTP 200
[Asserts]
jsonpath "$.author" == "Михаил Булгаков"

POST {{base_url}}/api/quote
{"items": [{"book_id": 1, "qty": 1}], "loyalty": "none", "promo_code": "", "delivery": "pickup"}
HTTP 200
[Asserts]
jsonpath "$.total" == 549.5

GET {{base_url}}/api/variant
HTTP 200
[Asserts]
jsonpath "$.variant" == 6

GET {{base_url}}/api/books/9999
HTTP 404
