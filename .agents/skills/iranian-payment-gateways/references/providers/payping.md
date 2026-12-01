# PayPing (پی‌پینگ) · v3

Select `PAYMENTS_PROVIDER=payping`, configure the backend bearer token and fixed
callback `/payments/callback/payping/`, and map the [offline example](../../assets/templates/django/providers/examples/payping/.env.example)
into Django. This adapter implements the Iranian `.ir` v3 endpoint. Its source does
not specify a sandbox host; automated tests replace the HTTP transport.

1. POST JSON to `https://api.payping.ir/v3/pay` with integer tomans, the return URL
   and merchant `ClientRefId`. Require HTTP 200 and a payment code. Redirect to
   `/v3/pay/start/{paymentCode}`. Prices must convert from stored IRR without rounding.
2. Parse the documented form/query `data` JSON or raw JSON POST. Require the issued
   payment code and local merchant reference. For verification, check the callback
   amount against the frozen amount and pass the supplied `paymentRefId` to PayPing.
   A cancellation is advisory. The public callback discloses no order details.
3. POST `PaymentCode`, `PaymentRefId` and the frozen `Amount` to `/v3/pay/verify`.
   Require HTTP 200 and a response with matching `code` and `amount`. The reference
   used in that successful request becomes the receipt. PayPing documents 409 with
   metadata code 110 for a repeat. Without a local success or matching proof, leave
   the order unresolved for reconciliation.

Sources reviewed 2026-12-01: [PayPing's WooCommerce v3 request, callback, and currency handling](https://github.com/payping/plugins-woocommerce/blob/f2f93ff3adab7d5e63d6cc25d698de00c9f1da90/class-wc-gateway-payping.php)
and its [v3 HTTP response handling](https://github.com/payping/plugins-woocommerce/blob/f2f93ff3adab7d5e63d6cc25d698de00c9f1da90/src/class-payping-api.php).
These contracts are covered with mocked traffic. Confirm terminal-specific limits
and return settings with PayPing before merchant acceptance.
