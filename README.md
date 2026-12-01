# Iranian Payment Gateways — Codex Skill

## Integrate Iranian payment gateways with Django and Next.js

**Iranian Payment Gateways** is a Codex skill for integrating, auditing, troubleshooting and testing online payments in Python and Django projects. It covers payment creation, gateway callbacks, server-side verification and protection against duplicate order fulfillment. In Django + Next.js applications, the backend handles payment processing.

The repository provides integrations for **Zarinpal, IDPay, Vandar, NextPay, PayPing and Aqaye Pardakht**, each on its designated branch. This guide on `master` is the starting point for choosing and installing an integration.

[Persian guide](README.fa.md) · [Installation and usage reference](docs/USAGE.en.md) · [Apache-2.0 license](LICENSE) · [Logo sources](docs/assets/SOURCES.md)

## Choose a gateway and branch

| Logo | Gateway and implemented API | Branch | Technical guide |
| --- | --- | --- | --- |
| <img src="https://github.com/ZarinPal.png?size=80" width="48" alt="Zarinpal payment gateway logo"> | Zarinpal — v4 | [zarinpal](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/zarinpal) | [Zarinpal API](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/zarinpal/.agents/skills/iranian-payment-gateways/references/zarinpal-api.md) |
| <img src="docs/assets/idpay.svg" width="48" alt="IDPay payment gateway logo"> | IDPay — v1.1 | [gateway/idpay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/idpay) | [IDPay guide](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/idpay/.agents/skills/iranian-payment-gateways/references/providers/idpay.md) |
| <img src="docs/assets/vandar.png" width="48" alt="Vandar payment gateway logo"> | Vandar — IPG v3 | [gateway/vandar](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/vandar) | [Vandar guide](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/vandar/.agents/skills/iranian-payment-gateways/references/providers/vandar.md) |
| <img src="docs/assets/nextpay.png" width="48" alt="NextPay payment gateway logo"> | NextPay — Classic HTTP | [gateway/nextpay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/nextpay) | [NextPay guide](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/nextpay/.agents/skills/iranian-payment-gateways/references/providers/nextpay.md) |
| <img src="docs/assets/payping.png" width="42" alt="PayPing payment gateway logo"> | PayPing — v3 | [gateway/payping](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/payping) | [PayPing guide](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/payping/.agents/skills/iranian-payment-gateways/references/providers/payping.md) |
| <img src="https://github.com/aqayepardakht.png?size=80" width="48" alt="Aqaye Pardakht payment gateway logo"> | Aqaye Pardakht — v2 JSON | [gateway/aqayepardakht](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/aqayepardakht) | [Aqaye Pardakht guide](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/aqayepardakht/.agents/skills/iranian-payment-gateways/references/providers/aqayepardakht.md) |

- `master` contains the overview and the baseline Zarinpal implementation.
- `zarinpal` is the dedicated Zarinpal branch.
- Each `gateway/<provider>` branch contains Zarinpal plus **one additional gateway**.
- In `gateway/*` branches, `PAYMENTS_PROVIDER` defaults to `zarinpal`. Explicitly set this Django setting to activate the additional gateway. The baseline `master` and `zarinpal` implementations use Zarinpal directly.
- Configure one active provider per URL mount. Serving multiple providers concurrently requires separate configuration and routes in the host application. When switching providers, retain outstanding transactions and their previous configuration until verification or reconciliation completes.

NextPay uses the Classic HTTP contract in this repository, and Aqaye Pardakht uses v2. Confirm that your merchant account supports the implemented API version. Each branch's technical guide records first-party sources and the revisions reviewed.

## Install the skill in Codex

### Option 1 — Skill Installer

If the official `skill-installer` skill is available in your Codex environment, use the following request. Providing the `ref` separately identifies branch names containing `/` precisely.

```text
Use $skill-installer to install from repository
phantomf4321/Iranian-payment-gateways-skill
with ref gateway/idpay
and path .agents/skills/iranian-payment-gateways.
Preserve any existing installation and report conflicts before replacing it.
```

For another gateway, replace `ref` with its branch from the table above. The skill name is `iranian-payment-gateways` on every branch. After installation, follow the installer's instructions for opening a new Codex session so the skill can be discovered.

### Option 2 — Install in your project

This example downloads the IDPay branch. The final commands run in the root of **your Django project**.

```sh
git clone --branch gateway/idpay --single-branch \
  https://github.com/phantomf4321/Iranian-payment-gateways-skill.git \
  iranian-payment-gateways-idpay
cd /path/to/your-django-project
mkdir -p .agents/skills
```

Copy the entire `.agents/skills/iranian-payment-gateways` directory from the downloaded checkout into your project's `.agents/skills/` directory. Check for an existing installation and preserve local files before copying. Include `SKILL.md`, scripts, references and assets together.

Open your project in Codex. Running Codex in this repository's checkout also makes the project-local skill discoverable. After installing the skill, adapt its payment templates to your application.

## Usage examples and prompts

```text
Use $iranian-payment-gateways to integrate IDPay into this Django project.
Inspect existing orders, payments, authentication and settings first.
Use the gateway/idpay branch assets and verify the flow with mocked HTTP tests.
```

```text
Use $iranian-payment-gateways to integrate Vandar into this Django + Next.js project.
Inspect the order model, server-owned prices, authentication and current payment flow.
Use the gateway/vandar branch resources and test callbacks and duplicate fulfillment.
```

```text
Use $iranian-payment-gateways to audit duplicate fulfillment risks in my Zarinpal callbacks.
```

```text
Use $iranian-payment-gateways to investigate UNKNOWN payment results in PayPing.
Check the callback route, persisted amount and server verification response with mocked tests.
```

Specify the gateway, framework, task type and expected behavior. Keep real merchant credentials, card numbers and raw financial response bodies out of prompts.

## Configure a gateway in Django

The reference development environment uses **Python 3.12+, Django 5.2 and httpx**. Development dependencies are pinned in `requirements-dev.txt`. Map environment variables into Django settings through your project's settings loader. `.env` files require an explicit loader.

| Gateway | `PAYMENTS_PROVIDER` in gateway branches | Credential setting | Sandbox setting | API currency and callback |
| --- | --- | --- | --- | --- |
| Zarinpal | `zarinpal` | `ZARINPAL_MERCHANT_ID` | `ZARINPAL_SANDBOX` | IRR, `GET /payments/callback/` |
| IDPay | `idpay` | `IDPAY_API_KEY` | `IDPAY_SANDBOX` | IRR, `GET` or `POST /payments/callback/idpay/` |
| Vandar | `vandar` | `VANDAR_API_KEY` | `VANDAR_SANDBOX` | IRR, `GET /payments/callback/vandar/` |
| NextPay | `nextpay` | `NEXTPAY_API_KEY` | `NEXTPAY_SANDBOX=false` | Tomans, `POST /payments/callback/nextpay/` |
| PayPing | `payping` | `PAYPING_TOKEN` | `PAYPING_SANDBOX=false` | Tomans, `GET` or `POST /payments/callback/payping/` |
| Aqaye Pardakht | `aqayepardakht` | `AQAYEPARDAKHT_PIN` | `AQAYEPARDAKHT_SANDBOX` | Tomans, `POST /payments/callback/aqayepardakht/` |

Persist amounts as **integer Iranian rials, IRR**. Toman-based adapters convert at the API boundary and reject amounts that are not divisible by ten before creating a transaction. Load prices from server-owned order data.

The following IDPay settings example depends on the assets in `gateway/idpay`.

```python
import os
from payments.payment_adapter import parse_bool

PAYMENTS_PROVIDER = "idpay"
IDPAY_API_KEY = os.environ["IDPAY_API_KEY"]
IDPAY_SANDBOX = parse_bool(os.environ["IDPAY_SANDBOX"])
PAYMENT_CALLBACK_URL = os.environ["PAYMENT_CALLBACK_URL"]
PAYMENT_CURRENCY = "IRR"
PAYMENT_MIN_AMOUNT_IRR = int(os.environ.get("PAYMENT_MIN_AMOUNT_IRR", "10000"))
PAYMENT_MAX_AMOUNT_IRR = int(os.environ.get("PAYMENT_MAX_AMOUNT_IRR", "1000000000000"))
PAYMENTS_ORDER_LOADER = "shop.payment_hooks.load_order"
PAYMENTS_FULFILL = "shop.payment_hooks.fulfill"
```

Implement `shop.payment_hooks` in your application. `PAYMENTS_ORDER_LOADER` is required and checks ownership, order locking, the trusted IRR price and payability. `PAYMENTS_FULFILL` is optional and handles same-database business writes. Use the durable `FulfillmentEvent` and an idempotent consumer for external effects.

Use `parse_bool` for boolean configuration. Python evaluates `bool("false")` as `True`. The NextPay and PayPing adapters reject sandbox mode because their pinned contracts do not document it. Vandar uses a separate sandbox key on the same host. Aqaye Pardakht's sandbox mode uses the documented PIN `sandbox`.

In gateway branches, each provider's example is located at the following path. Replace `<provider>` with the branch suffix.

```text
.agents/skills/iranian-payment-gateways/assets/templates/django/providers/examples/<provider>/.env.example
```

The Zarinpal example is at `assets/templates/django/.env.example` relative to the skill directory. Example credentials are for offline validation. Production callbacks require a fixed HTTPS URL, a registered domain and an exact match to the deployed route, including the trailing slash.

## Integrate with an existing application and Next.js

1. Locate existing order and payment models and routes. Adapt the assets to equivalent components already present in the application.
2. For a new app, copy `assets/templates/django` as `payments`, add `payments.apps.PaymentsConfig` to `INSTALLED_APPS` and mount `payments.urls` below `/payments/`.
3. Implement authorization, order-locking and fulfillment hooks. Review migrations against the existing schema before running your project's migration command. Gateway branches include the upgrade migration `0002_hosted_checkout`.
4. Submit only `order_reference` from the frontend to `POST /payments/initiate/`. Session authentication requires valid cookies and CSRF protection. The response includes `payment_id`, `status` and, when ready, `redirect_url`.
5. The gateway returns to the backend callback. The backend resolves the persisted transaction and verifies it through the gateway API. The public callback acknowledges receipt.
6. Next.js retrieves the final result through authenticated `GET /payments/<payment_id>/` for the owning user. Reconcile `UNKNOWN` results using stored evidence and server verification.

Keep credentials in backend configuration. For separate frontend and backend origins, configure CORS, CSRF and cookie policies through the application's authentication infrastructure.

[Full Django and Next.js integration guide](.agents/skills/iranian-payment-gateways/references/django-integration.md) · [Payment lifecycle](.agents/skills/iranian-payment-gateways/references/payment-lifecycle.md) · [Security](.agents/skills/iranian-payment-gateways/references/security.md)

## Testing, validation and development

Run commands from the root of the **selected branch's checkout**.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python -m django check --settings=tests.settings
.venv/bin/python -m django makemigrations --check --dry-run --settings=tests.settings
```

The default suite uses SQLite and skips two PostgreSQL concurrency tests. See the [development guide](docs/DEVELOPMENT.md) for the full PostgreSQL setup and all three validators. Gateway HTTP calls are mocked in tests.

| Branch | Passing tests in the last local PostgreSQL run |
| --- | ---: |
| `zarinpal`, baseline implementation | 141 |
| `gateway/idpay` | 185 |
| `gateway/vandar` | 184 |
| `gateway/nextpay` | 182 |
| `gateway/payping` | 184 |
| `gateway/aqayepardakht` | 190 |

These counts were recorded on December 1, 2026. Consult the current run or CI output for later results. Merchant activation and live transaction acceptance require their own verification.

## Frequently asked questions

### Which branch should I install for an additional gateway?

Install the gateway's designated branch. `master` contains the baseline Zarinpal adapter and this selection guide.

### Is there an adapter for Next.js without Django?

The executable reference targets Python/Django. In Django + Next.js applications, the frontend initiates checkout and displays status. Other backend frameworks require an adapter implementing the gateway contract.

### Do I need real credentials for development?

Repository tests and validators work with offline example credentials. Production acceptance requires valid credentials, merchant approval, domain configuration and any gateway-specific network or IP requirements.

### Why does a payment become UNKNOWN?

A timeout, incomplete response or uncertain verification result can leave a payment in `UNKNOWN`. Reconcile stored records with gateway evidence before taking further payment action. [Troubleshooting guide](.agents/skills/iranian-payment-gateways/references/troubleshooting.md)

### How do I change the installed branch or version?

Record the current version and local modifications, review the target branch and its guide, back up your installation and update the complete skill directory. Updating assets copied into an application also requires reviewing settings, migrations and application tests.

## Scope and license

The skill covers payment creation, verification and integration patterns. Refunds, settlements, payouts, split payments and recurring billing are outside the current adapters. Before production use, review merchant limits, rate limiting, TLS, `DEBUG=False`, fulfillment workers and reconciliation against your application's requirements.

Code is distributed under **Apache-2.0**. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) records the official validator's provenance. Provider names and marks belong to their owners and identify the supported gateways.
