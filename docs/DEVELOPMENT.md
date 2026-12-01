# Development and validation

Run from the repository root; Python 3.12+ is required:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python -m django check --settings=tests.settings
.venv/bin/python -m django makemigrations --check --dry-run --settings=tests.settings
```

The default suite uses SQLite and explicitly skips PostgreSQL concurrency tests.
For the complete suite, run a local **test-only** PostgreSQL instance:

```sh
docker run -d --name zarinpal-test-postgres \
  -e POSTGRES_USER=payments -e POSTGRES_DB=payments \
  -e POSTGRES_HOST_AUTH_METHOD=trust \
  -p 127.0.0.1:55432:5432 \
  postgres@sha256:5264710be20f409750ac6dc4e5706dcef929c87e241605463f0f9aefa932a8d9
docker exec zarinpal-test-postgres pg_isready -U payments -d payments
PAYMENTS_TEST_POSTGRES=1 .venv/bin/python -m pytest -q
docker stop zarinpal-test-postgres
```

Wait for `pg_isready` to report accepting connections before running tests.
If reusing this dedicated container after stopping it, use `docker start`.
Trust authentication here is only for the disposable loopback-bound test server;
never use it for a deployed or shared database. To use an existing test server,
set `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE`, and securely `PGPASSWORD` as needed.
The test role must be able to create a disposable test database. Tests mock gateway
HTTP and block the real httpx transport; they never spend money.
The GitHub Actions workflow runs the full PostgreSQL suite and validators on
`zarinpal` pushes and pull requests targeting `master`.

Run all three validators (paths shown explicitly so no shell activation is needed):

```sh
.venv/bin/python .agents/skills/iranian-payment-gateways/scripts/validate_skill.py
.venv/bin/python .agents/skills/iranian-payment-gateways/scripts/validate_config.py \
  --env-file .agents/skills/iranian-payment-gateways/assets/templates/django/.env.example
.venv/bin/python .agents/skills/iranian-payment-gateways/scripts/validate_integration.py \
  .agents/skills/iranian-payment-gateways/assets/templates/django
```

`validate_skill` reuses the vendored official OpenAI metadata validator and adds
resource/link/syntax checks. `validate_config` accepts the actual environment or
a simple env file without executing shell syntax or displaying values.
`validate_integration PATH` inspects Python/JS source heuristically for payment
components, verification, locking, tests, configuration and obvious credential
exposure. It does not execute target code. Validators return 0 for passing checks,
1 for findings/config errors, and argparse's 2 for invalid CLI usage. Static scans
and structure validation cannot certify security or financial correctness.


## Validate the selected provider

In a gateway branch, validate its own example as well as the default Zarinpal example. For IDPay run:

```sh
.venv/bin/python .agents/skills/iranian-payment-gateways/scripts/validate_config.py \
  --env-file .agents/skills/iranian-payment-gateways/assets/templates/django/providers/examples/idpay/.env.example
```

Replace `idpay` with the selected provider. On gateway branches the CI workflow also runs on `gateway/**` pushes. Check the workflow in the selected checkout. From `master`, install the matching gateway branch before running provider-specific commands.

[Back to the installation guide](../README.md)
