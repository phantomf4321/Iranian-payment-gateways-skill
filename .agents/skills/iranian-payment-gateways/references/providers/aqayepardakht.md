# Aqaye Pardakht (آقای پرداخت) · v2 JSON API

Set `PAYMENTS_PROVIDER=aqayepardakht`, map `AQAYEPARDAKHT_PIN` and an explicit
`AQAYEPARDAKHT_SANDBOX` into Django, and configure the fixed callback
`/payments/callback/aqayepardakht/`. Validate the [offline example](../../assets/templates/django/providers/examples/aqayepardakht/.env.example)
using `scripts/validate_config.py --env-file PATH`. Apply the template migrations.

1. Keep prices as integer IRR. Convert to whole tomans at the API boundary, with
   no rounding. POST JSON containing `pin`, `amount`, `invoice_id`, `callback`
   and `description` to `https://panel.aqayepardakht.ir/api/v2/create`.
   Require `status=success` and a transaction ID. Preserve both the merchant
   invoice ID and the returned `transid`.
2. Redirect to `https://panel.aqayepardakht.ir/startpay/{transid}`. In sandbox mode
   the adapter sends the documented literal PIN `sandbox` and uses
   `/startpay/sandbox/{transid}`. Production configuration rejects that test PIN.
3. Accept form POST with `transid` and `status`. Resolve the transaction through
   the stored provider and environment. Status 1 requests server verification.
   Other statuses are advisory cancellation. Browser `tracking_number` and card
   fields are unused.
4. POST the stored transaction ID, PIN and frozen amount in tomans to
   `/api/v2/verify`. Require code 1. Reject inconsistent amount or transaction
   echoes if returned. As in the official plugin, the verified transaction ID
   is the receipt. An unexpected response or ambiguous timeout requires
   reconciliation. A repeat callback for a local success fulfils only once.

Reviewed 2026-12-01 against the [provider's WHMCS integration, v2 endpoints,
sandbox mode, toman conversion and success codes](https://github.com/aqayepardakht/whmcs/blob/89564bb3379882c7ed056814475931b0114ff998/modules/gateways/aqayepardakht.php).
The provider also publishes a [PHP SDK for v3](https://github.com/aqayepardakht/php-sdk/blob/72798a0bc5f434b12bfe3c88cdcae78694aee4f0/src/Helper.php),
which uses `tracking_code` and different endpoints. This branch's executable
contract targets v2. Confirm that the merchant account supports this API version
before acceptance. Mocked tests cover these wire contracts and sandbox routing.
