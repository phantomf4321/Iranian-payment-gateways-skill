import json

import httpx
import pytest
from payments.models import FulfillmentEvent, Payment, PaymentAttempt

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "outcome",
    [
        "merchant-fee",
        "payer-fee",
        "wrong-fee",
        "wrong-order",
        "underpaid",
        "fractional",
        "duplicate-remote",
        "no-receipt",
        "boolean",
    ],
)
def test_vandar_ipg_flow(hosted_browser, outcome):
    calls = []
    order = None

    def upstream(request):
        nonlocal order
        calls.append(request.url.path)
        body = json.loads(request.content)
        assert (
            request.method == "POST"
            and request.url.host == "ipg.vandar.io"
            and body["api_key"] == "test-key"
        )
        if request.url.path == "/api/v3/send":
            order = body["factorNumber"]
            assert order == PaymentAttempt.objects.get().pk.hex
            assert (
                body["amount"] == 50000
                and body["callback_url"] == "https://shop.example" + flow.url
            )
            return httpx.Response(200, json={"status": 1, "token": "token42"})
        assert request.url.path == "/api/v3/verify" and body == {
            "api_key": "test-key",
            "token": "token42",
        }
        amounts = {
            "payer-fee": "50500.00",
            "wrong-fee": 50700,
            "underpaid": 49000,
            "fractional": "50000.25",
        }
        return httpx.Response(
            200,
            json={
                "status": {"duplicate-remote": 2, "boolean": True}.get(outcome, 1),
                "factorNumber": "other" if outcome == "wrong-order" else order,
                "amount": amounts.get(outcome, "50000.00"),
                "realAmount": 50000,
                "wage": "500",
                "transId": None if outcome == "no-receipt" else 1567123,
            },
        )

    flow = hosted_browser("vandar", upstream, VANDAR_API_KEY="test-key", VANDAR_SANDBOX=True)
    assert flow.initiate().json()["redirect_url"] == "https://ipg.vandar.io/v3/token42"
    params = {"token": "token42", "payment_status": "OK"}
    assert flow.client.post(flow.url, params).status_code == 405
    assert flow.client.get(flow.url, {**params, "payment_status": "Failed"}).status_code == 200
    assert len(calls) == 1 and Payment.objects.get().status == "CANCELED"
    flow.client.logout()
    assert flow.client.get(flow.url, params).json() == {"received": True}
    succeeded = outcome in {"merchant-fee", "payer-fee"}
    assert Payment.objects.get().status == ("SUCCEEDED" if succeeded else "UNKNOWN")
    assert FulfillmentEvent.objects.count() == int(succeeded)
    if succeeded:
        assert Payment.objects.get().reference_id == "1567123"
        assert flow.client.get(flow.url, params).status_code == 200
        assert len(calls) == 2


def test_vandar_lost_create_does_not_issue_a_second_token(hosted_browser):
    calls = []

    def lost(request):
        calls.append(request.url.path)
        raise httpx.ReadTimeout("test timeout")

    flow = hosted_browser("vandar", lost, VANDAR_API_KEY="test-key", VANDAR_SANDBOX=False)
    assert flow.initiate().json()["status"] == "UNKNOWN"
    assert flow.initiate().status_code == 409
    assert calls == ["/api/v3/send"]
