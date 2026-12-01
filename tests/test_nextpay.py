from urllib.parse import parse_qs

import httpx
import pytest
from payments.models import FulfillmentEvent, Payment, PaymentAttempt
from payments.payment_service import OrderSnapshot

pytestmark = pytest.mark.django_db
TOKEN = "159d2078-af53-4d08-9aa4-a1bcbe2a7d61"


@pytest.mark.parametrize(
    "reply,paid",
    [
        ({"code": 0}, True),
        ({"code": "0"}, True),
        ({"code": -1}, False),
        ({"code": False}, False),
        ({"code": 0, "amount": 50000}, False),
        ({"code": 0, "trans_id": "wrong"}, False),
    ],
)
def test_nextpay_form_protocol(hosted_browser, reply, paid):
    calls = []
    order = None

    def upstream(request):
        nonlocal order
        calls.append(request.url.path)
        assert request.method == "POST" and request.url.host == "api.nextpay.org"
        assert request.headers["Content-Type"] == "application/x-www-form-urlencoded"
        form = parse_qs(request.content.decode())
        assert form["amount"] == ["5000"] and form["api_key"] == ["test-key"]
        if request.url.path == "/gateway/token.http":
            order = form["order_id"][0]
            assert order == PaymentAttempt.objects.get().pk.hex
            assert form["callback_uri"] == ["https://shop.example" + flow.url]
            return httpx.Response(200, json={"code": -1, "trans_id": TOKEN})
        assert request.url.path == "/gateway/verify.http"
        assert form["trans_id"] == [TOKEN] and form["order_id"] == [order]
        return httpx.Response(200, json=reply)

    flow = hosted_browser("nextpay", upstream, NEXTPAY_API_KEY="test-key", NEXTPAY_SANDBOX=False)
    assert (
        flow.initiate().json()["redirect_url"] == "https://api.nextpay.org/gateway/payment/" + TOKEN
    )
    form = {"trans_id": TOKEN, "order_id": order}
    assert flow.client.get(flow.url, form).status_code == 405
    assert flow.client.post(flow.url, {**form, "order_id": "wrong"}).status_code == 400
    assert len(calls) == 1
    flow.client.logout()
    assert flow.client.post(flow.url, form).json() == {"received": True}
    assert Payment.objects.get().status == ("SUCCEEDED" if paid else "UNKNOWN")
    assert FulfillmentEvent.objects.count() == int(paid)
    if paid:
        assert Payment.objects.get().reference_id == TOKEN
        assert flow.client.post(flow.url, form).status_code == 200 and len(calls) == 2


def test_nextpay_fractional_toman_rejected_before_claim(hosted_browser, monkeypatch):
    monkeypatch.setattr("tests.hooks.load_order", lambda u, r: OrderSnapshot(r, 50001))
    flow = hosted_browser(
        "nextpay",
        lambda r: pytest.fail("unexpected HTTP"),
        NEXTPAY_API_KEY="test-key",
        NEXTPAY_SANDBOX=False,
    )
    assert flow.initiate().status_code == 400
    assert not PaymentAttempt.objects.exists()


def test_nextpay_does_not_send_a_sandbox_request_to_production(hosted_browser):
    flow = hosted_browser(
        "nextpay",
        lambda r: pytest.fail("unexpected HTTP"),
        NEXTPAY_API_KEY="test-key",
        NEXTPAY_SANDBOX=True,
    )
    assert flow.initiate().status_code == 503
    assert not Payment.objects.exists()
