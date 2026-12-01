import json

import httpx
import pytest
from payments.models import FulfillmentEvent, Payment, PaymentAttempt
from payments.payment_service import OrderSnapshot

pytestmark = pytest.mark.django_db
TOKEN = "aqa-transaction-123"


@pytest.mark.parametrize("sandbox", [True, False])
@pytest.mark.parametrize(
    "reply,paid",
    [
        ({"code": 1}, True),
        ({"code": "1", "status": "success"}, True),
        ({"code": 0}, False),
        ({"code": True}, False),
        ({"code": 1, "status": "error"}, False),
        ({"code": 1, "amount": 50000}, False),
        ({"code": 1, "transid": "other"}, False),
    ],
)
def test_aqayepardakht_v2_flow(hosted_browser, sandbox, reply, paid):
    calls = []

    def upstream(request):
        calls.append(request.url.path)
        body = json.loads(request.content)
        assert request.method == "POST" and request.url.host == "panel.aqayepardakht.ir"
        assert body["pin"] == ("sandbox" if sandbox else "test-key")
        assert body["amount"] == 5000 and type(body["amount"]) is int
        if request.url.path == "/api/v2/create":
            assert body["invoice_id"] == PaymentAttempt.objects.get().pk.hex
            assert body["callback"] == "https://shop.example" + flow.url
            return httpx.Response(200, json={"status": "success", "transid": TOKEN})
        assert request.url.path == "/api/v2/verify" and body["transid"] == TOKEN
        assert set(body) == {"pin", "amount", "transid"}
        return httpx.Response(200, json=reply)

    flow = hosted_browser(
        "aqayepardakht", upstream, AQAYEPARDAKHT_PIN="test-key", AQAYEPARDAKHT_SANDBOX=sandbox
    )
    path = "sandbox/" if sandbox else ""
    expected = f"https://panel.aqayepardakht.ir/startpay/{path}{TOKEN}"
    assert flow.initiate().json()["redirect_url"] == expected
    assert flow.initiate().json()["redirect_url"] == expected
    params = {"transid": TOKEN, "status": "1"}
    assert flow.client.get(flow.url, params).status_code == 405
    assert flow.client.post(flow.url, {"transid": TOKEN}).status_code == 400
    assert len(calls) == 1
    flow.client.logout()
    assert flow.client.post(flow.url, params).json() == {"received": True}
    assert Payment.objects.get().status == ("SUCCEEDED" if paid else "UNKNOWN")
    assert FulfillmentEvent.objects.count() == int(paid)
    if paid:
        assert Payment.objects.get().reference_id == TOKEN
        assert flow.client.post(flow.url, params).status_code == 200 and len(calls) == 2


def test_aqayepardakht_sandbox_pin_cannot_be_used_as_production(hosted_browser):
    flow = hosted_browser(
        "aqayepardakht",
        lambda r: pytest.fail("unexpected HTTP"),
        AQAYEPARDAKHT_PIN="sandbox",
        AQAYEPARDAKHT_SANDBOX=False,
    )
    assert flow.initiate().status_code == 503
    assert not PaymentAttempt.objects.exists()


def test_aqayepardakht_rejects_fractional_tomans_before_claim(hosted_browser, monkeypatch):
    monkeypatch.setattr("tests.hooks.load_order", lambda u, r: OrderSnapshot(r, 50001))
    flow = hosted_browser(
        "aqayepardakht",
        lambda r: pytest.fail("unexpected HTTP"),
        AQAYEPARDAKHT_PIN="sandbox",
        AQAYEPARDAKHT_SANDBOX=True,
    )
    assert flow.initiate().status_code == 400
    assert not PaymentAttempt.objects.exists()
