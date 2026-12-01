# IDPay (آیدی‌پی) · v1.1

Select `PAYMENTS_PROVIDER=idpay`, map `IDPAY_API_KEY` and an explicit
`IDPAY_SANDBOX` into Django, and set the fixed callback to
`/payments/callback/idpay/`. Validate the [offline example](../../assets/templates/django/providers/examples/idpay/.env.example)
with `scripts/validate_config.py --env-file PATH`. Apply the template migrations.

1. POST JSON to `https://api.idpay.ir/v1.1/payment` with integer rials, the durable
   attempt's merchant order ID and the callback. The API key and sandbox flag travel
   in `X-API-KEY` and `X-SANDBOX`. HTTP 201 supplies the ID and checkout link.
   The adapter keeps the returned HTTPS IDPay payment link for repeat visits.
2. On GET or form POST, look up the stored transaction ID. Match the merchant order
   and, if present, the amount. The browser's status only decides whether to verify.
3. POST the stored ID and merchant order to `/payment/verify`. Require the same
   ID, order and amount, a positive tracking ID and status 100 (verified),
   101 (already verified) or 200 (settled). An incomplete response needs reconciliation.

First-party sources reviewed 2026-12-01: [IDPay Python SDK, headers and status map](https://github.com/idpay/idpay-python-package/blob/b401f9f368b615c378ebcc07c5787174ae7b5008/idpay/api.py)
and [IDPay WooCommerce integration, callbacks, IRR and verification fields](https://github.com/idpay/idpay-woocommerce-plugin/blob/17a3b623952fc500a649fe02db793d443247813b/includes/wc-gateway-idpay-init.php).
The [merchant documentation](https://idpay.ir/web-service) is the place to confirm
terminal limits and approved checkout domains. Offline tests exercise the pinned
contract. Merchant activation and live availability require the merchant's own checks.
