import json

import httpx
import pytest
from payments.models import FulfillmentEvent, Payment, PaymentAttempt

pytestmark = pytest.mark.django_db
TOKEN = "ab" * 16
LINK = "https://idpay.ir/p/ws-sandbox/example-checkout"


@pytest.mark.parametrize(
    "outcome", ["100", "101", "200", "bad-order", "bad-amount", "bad-id", "no-track"]
)
def test_idpay_server_verification(hosted_browser, outcome):
    calls = []
    order = None

    def upstream(request):
        nonlocal order
        calls.append(request.url.path)
        body = json.loads(request.content)
        assert request.method == "POST" and request.url.host == "api.idpay.ir"
        assert request.headers["X-API-KEY"] == "test-key" and request.headers["X-SANDBOX"] == "1"
        if request.url.path == "/v1.1/payment":
            order = body["order_id"]
            assert order == PaymentAttempt.objects.get().pk.hex
            assert body["amount"] == 50000 and body["callback"] == "https://shop.example" + flow.url
            return httpx.Response(201, json={"id": TOKEN, "link": LINK})
        assert request.url.path == "/v1.1/payment/verify" and body == {
            "order_id": order,
            "id": TOKEN,
        }
        return httpx.Response(
            200,
            json={
                "status": outcome if outcome.isdecimal() else "100",
                "id": "wrong" if outcome == "bad-id" else TOKEN,
                "order_id": "wrong" if outcome == "bad-order" else order,
                "amount": 5000 if outcome == "bad-amount" else "50000",
                "track_id": None if outcome == "no-track" else 123,
            },
        )

    flow = hosted_browser("idpay", upstream, IDPAY_API_KEY="test-key", IDPAY_SANDBOX=True)
    assert flow.initiate().json()["redirect_url"] == flow.initiate().json()["redirect_url"] == LINK
    params = {"id": TOKEN, "order_id": order, "status": "10", "amount": "50000"}
    assert flow.client.post(flow.url, {**params, "order_id": "other"}).status_code == 400
    assert len(calls) == 1
    flow.client.logout()
    assert flow.client.post(flow.url, params).json() == {"received": True}
    succeeded = outcome.isdecimal()
    assert Payment.objects.get().status == ("SUCCEEDED" if succeeded else "UNKNOWN")
    assert FulfillmentEvent.objects.count() == int(succeeded)
    if succeeded:
        assert Payment.objects.get().reference_id == "123"
        assert flow.client.get(flow.url, params).status_code == 200
        assert len(calls) == 2


@pytest.mark.parametrize(
    "link",
    [
        "https://idpay.ir.evil.example/p/a",
        "https://idpay.ir@other.example/p/a",
        "http://idpay.ir/p/a",
        "https://idpay.ir/dashboard",
    ],
)
def test_untrusted_checkout_link_is_never_returned(hosted_browser, link):
    flow = hosted_browser(
        "idpay",
        lambda r: httpx.Response(201, json={"id": TOKEN, "link": link}),
        IDPAY_API_KEY="test-key",
        IDPAY_SANDBOX=False,
    )
    assert flow.initiate().json()["redirect_url"] is None
    assert Payment.objects.get().status == "UNKNOWN"
