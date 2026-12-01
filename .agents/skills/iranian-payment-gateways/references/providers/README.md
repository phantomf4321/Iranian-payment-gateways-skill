# Hosted checkout providers

Each gateway branch includes its own guide in this directory, a bundled Django
transport in `assets/templates/django/providers/`, an offline configuration example
and mocked contract tests. Read the guide and its pinned first-party sources before
adapting a provider. Set `PAYMENTS_PROVIDER` in backend Django settings to the
module name from the guide. The default is Zarinpal.

Configure a single active provider per URL mount. The return URL for a hosted
provider is `/payments/callback/<provider>/`. Map the exact fixed URL and the settings
from its example into Django. Keep the existing provider and credentials available
until pending transactions have completed or been reconciled. A deployment that
serves multiple providers concurrently needs separate configuration per endpoint.
Run `validate_config.py --env-file PATH` on the selected example and run the test
suite with PostgreSQL for row locking. Ordinary tests use HTTP mocks.

Apply migration 0002 when upgrading the template. Existing attempts retain their
Zarinpal sandbox/production namespace. New attempts store the validated checkout
URL and scope provider-issued identifiers to provider and environment. The local
order remains unique across providers. An ambiguous create or verification requires
reconciliation unless the provider can supply matching, conclusive payment evidence.
