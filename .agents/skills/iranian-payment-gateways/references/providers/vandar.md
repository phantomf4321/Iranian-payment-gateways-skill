# Vandar (وندار) · IPG v3

Select `PAYMENTS_PROVIDER=vandar` and map the [offline example](../../assets/templates/django/providers/examples/vandar/.env.example)
to Django settings. Register the callback domain and use `/payments/callback/vandar/`.
Vandar provisions sandbox keys separately. The API host is the same in both
environments. `VANDAR_SANDBOX` records which key the merchant supplied.

1. POST `api_key`, integer IRR, `callback_url` and the attempt's `factorNumber`
   to `https://ipg.vandar.io/api/v3/send`. A successful response supplies a token.
   Send the browser to `https://ipg.vandar.io/v3/{token}`. The link is single-use.
2. On GET, identify the token and inspect `payment_status`. Only `OK` requests
   server verification. The optional transaction information endpoint does not by
   itself constitute verification.
3. POST the stored token and key to `/api/v3/verify`. Require status 1, the
   matching factor number, a positive `transId`, and the frozen amount. For a
   payer-funded fee, check both the wallet credit (`realAmount`) and gross minus
   `wage` against the price. Fractional rials are rejected.
4. Vandar documents one successful verify response and a 20-minute verification
   window. An already-announced result without matching proof, timeout or lost
   response needs reconciliation; repeating a local successful callback is safe.

Reviewed 2026-12-01 against [Vandar's IPG reference and example responses](https://github.com/vandarpay/docs/blob/805d83c40c3941507e4fdf1118232d70708b8de5/ipg/index.html)
and its [published Postman collection](https://github.com/vandarpay/docs/blob/805d83c40c3941507e4fdf1118232d70708b8de5/VandarAPI_last_update_2023_01_23.postman_collection.json).
Tests use the documented wire shapes and both fee arrangements. Check the
merchant's actual fee arrangement and registered callback domain before acceptance.
