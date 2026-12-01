# Iranian Payment Gateways Codex Skill — Installation and Usage

Integrate Iranian payment gateways into Python/Django applications, including a Django backend with a Next.js frontend. The skill guides repository discovery, order authorization, payment creation, callbacks, server verification, idempotent fulfillment and payment troubleshooting.

[راهنمای فارسی و جدول لوگوی درگاه‌ها](../README.fa.md)

## Choose a branch

| Provider | Branch | API | Provider settings | Callback under `/payments/` |
| --- | --- | --- | --- | --- |
| Zarinpal | `zarinpal` | v4 | `ZARINPAL_MERCHANT_ID`, `ZARINPAL_SANDBOX` | GET `callback/` |
| IDPay | `gateway/idpay` | v1.1 | `IDPAY_API_KEY`, `IDPAY_SANDBOX` | GET or POST `callback/idpay/` |
| Vandar | `gateway/vandar` | IPG v3 | `VANDAR_API_KEY`, `VANDAR_SANDBOX` | GET `callback/vandar/` |
| NextPay | `gateway/nextpay` | Classic HTTP | `NEXTPAY_API_KEY`, `NEXTPAY_SANDBOX=false` | POST `callback/nextpay/` |
| PayPing | `gateway/payping` | v3 | `PAYPING_TOKEN`, `PAYPING_SANDBOX=false` | GET or POST `callback/payping/` |
| Aqaye Pardakht | `gateway/aqayepardakht` | v2 JSON | `AQAYEPARDAKHT_PIN`, `AQAYEPARDAKHT_SANDBOX` | POST `callback/aqayepardakht/` |

`master` contains the overview and the baseline Zarinpal implementation. Each `gateway/*` branch includes Zarinpal plus one additional provider. It does not bundle all five additional adapters. The [Persian overview](../README.fa.md) links to each branch, its protocol evidence and its integration guide.

In gateway branches, set the backend Django setting `PAYMENTS_PROVIDER` to the branch suffix, such as `idpay`. It defaults to `zarinpal`. The baseline `master` and `zarinpal` implementations have no provider selector. Configure one active provider per URL mount. Retain the old configuration while outstanding transactions are completed or reconciled.

NextPay Classic HTTP and Aqaye Pardakht v2 target the protocol generations identified in their first-party samples. Confirm your merchant account supports those versions before acceptance testing.

## Install in Codex

With the official `skill-installer` available, request an explicit repository, ref and path. Separate arguments avoid ambiguity in branch names containing slashes.

```text
Use $skill-installer to install from repository
phantomf4321/Iranian-payment-gateways-skill
with ref gateway/idpay
and path .agents/skills/iranian-payment-gateways.
Preserve any existing installation and report conflicts before replacing it.
```

Follow the installer's session restart instructions after installation. Alternatively, clone the branch and copy the entire `.agents/skills/iranian-payment-gateways` directory into your project's `.agents/skills/`. Review existing files before replacing an installed skill. The root of the repository is not the installable skill directory.

```sh
git clone --branch gateway/idpay --single-branch \
  https://github.com/phantomf4321/Iranian-payment-gateways-skill.git \
  iranian-payment-gateways-idpay
```

All branches use the same skill name. Keep one selected installation under that name in a project. Copy references, scripts and assets together with `SKILL.md`.

## Invoke the skill

```text
Use $iranian-payment-gateways to integrate IDPay into this Django + Next.js project.
Inspect existing orders, payments, authentication and configuration first.
Use the gateway/idpay branch assets and test with mocked gateway HTTP.
```

```text
Use $iranian-payment-gateways to investigate UNKNOWN payment results and audit duplicate fulfillment risks.
```

Specify the provider, framework, expected behavior and whether the task is integration, repair, audit or documentation. Keep merchant secrets and card data out of prompts and logs.

## Integrate the Django assets

Use Python 3.12+ and the pinned development requirements. The reference targets Django 5.2 and httpx. Reuse the host application's existing order and payment components. If a new app is appropriate, adapt `assets/templates/django` as `payments`, register `payments.apps.PaymentsConfig` and mount `payments.urls` below `/payments/`.

Map the selected provider's environment variables to Django settings using the host application's settings loader. `.env` files are not loaded automatically. Use `parse_bool` from `payments.payment_adapter` for explicit boolean parsing. The string `"false"` must not be passed through Python's `bool()`.

Configure these shared settings:

| Setting | Purpose |
| --- | --- |
| `PAYMENT_CALLBACK_URL` | Fixed HTTPS callback matching the exact deployed route and registered merchant domain |
| `PAYMENT_CURRENCY` | `IRR` for internal persistence |
| `PAYMENT_MIN_AMOUNT_IRR`, `PAYMENT_MAX_AMOUNT_IRR` | Merchant-approved local integer limits |
| `PAYMENTS_ORDER_LOADER` | Required import path to an order authorization and locking hook |
| `PAYMENTS_FULFILL` | Optional import path to a same-database fulfillment hook |

In gateway branches the example is `assets/templates/django/providers/examples/<provider>/.env.example`. The baseline Zarinpal example is `assets/templates/django/.env.example`. All paths are relative to the installed skill directory.

The order loader must return a trusted `OrderSnapshot`, enforce ownership, lock the application's order and report payability. Keep business writes in the same database as payment finalization. External delivery uses the durable `FulfillmentEvent` and a consumer that deduplicates events. Inspect migrations before applying them to existing tables. Gateway branches include `0002_hosted_checkout` to preserve existing Zarinpal attempts and scope gateway identifiers by provider and environment.

## Currency, sandbox and callback behavior

Persist positive integer IRR from server-owned prices. Zarinpal, IDPay and Vandar use rials on the wire. NextPay, PayPing and Aqaye Pardakht use whole tomans; their adapters reject IRR prices that cannot convert exactly. Do not round a fractional toman price.

Vandar sandbox credentials use the same host as production. Aqaye Pardakht's documented v2 sandbox uses the literal PIN `sandbox` and a sandbox redirect path. The included NextPay and PayPing adapters reject sandbox mode because their pinned contracts do not establish it.

The authenticated frontend submits only `order_reference` to `POST /payments/initiate/`. Session authentication retains CSRF protection. Navigate to the returned checkout URL. The public provider callback resolves a stored transaction and verifies it server-to-server. It returns a receipt acknowledgement without revealing financial details. Retrieve the final result through authenticated `GET /payments/<payment_id>/`.

Next.js handles navigation and display. Keep merchant credentials in the backend. Configure exact CORS/CSRF origins and cookie policies when frontend and backend use different origins. An ambiguous timeout or incomplete response remains `UNKNOWN` for reconciliation. Never automatically repeat an ambiguous creation request.

## Verify your integration

Run the selected branch's tests, Ruff, Django checks and all three validators. [Development commands and PostgreSQL setup](DEVELOPMENT.md)

The default test suite uses SQLite and skips two PostgreSQL row-lock tests. Use PostgreSQL to exercise concurrent initiation and callbacks. Tests mock gateway HTTP and block the real transport. Passing tests do not establish merchant activation, live endpoint availability or production acceptance.

## Scope and license

The executable reference targets Django. Other backends require their own adapter work. Refunds, payouts, settlements, split payments and recurring billing are outside the current implementation. Production integration still needs the host application's order invariants, delivery worker, rate limiting, secure deployment settings and reconciliation process.

Code is licensed under [Apache-2.0](../LICENSE). [Third-party notices](../THIRD_PARTY_NOTICES.md) document validator provenance. [Logo sources](assets/SOURCES.md) identify provider-owned artwork.
