from dataclasses import dataclass

import httpx
import pytest


@dataclass
class HostedBrowser:
    client: object
    url: str
    order: str

    def initiate(self):
        return self.client.post(
            "/payments/initiate/", {"order_reference": self.order}, content_type="application/json"
        )


@pytest.fixture
def hosted_browser(client, django_user_model, settings, monkeypatch):
    """Use the installed provider through Django, with the HTTP boundary replaced."""
    original_client = httpx.Client
    owner = django_user_model.objects.create_user(username="hosted-buyer")
    client.force_login(owner)

    def configure(provider, handler, **provider_settings):
        url = f"/payments/callback/{provider}/"
        settings.PAYMENTS_PROVIDER = provider
        settings.PAYMENT_CALLBACK_URL = "https://shop.example" + url
        for key, value in provider_settings.items():
            setattr(settings, key, value)
        monkeypatch.setattr(
            httpx, "Client", lambda: original_client(transport=httpx.MockTransport(handler))
        )
        return HostedBrowser(client, url, f"order-{owner.pk}")

    return configure
