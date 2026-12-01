import json

import httpx
import pytest
from payments.models import FulfillmentEvent, Payment, PaymentAttempt

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "outcome", ["form", "query", "raw", "bad-code", "bad-amount", "duplicate-remote", "bad-ref"]
)
def test_payping_v3_browser_return(hosted_browser, outcome):
    calls = []
    order = None

    def upstream(request):
        nonlocal order
        calls.append(request.url.path)
        body = json.loads(request.content)
        assert request.method == "POST" and request.url.host == "api.payping.ir"
        assert request.headers["Authorization"] == "Bearer test-key"
        assert body["Amount"] == 5000 and type(body["Amount"]) is int
        if request.url.path == "/v3/pay":
            order = body["ClientRefId"]
            assert order == PaymentAttempt.objects.get().pk.hex
            assert body["ReturnUrl"] == "https://shop.example" + flow.url
            return httpx.Response(200, json={"paymentCode": "AbC42"})
        assert request.url.path == "/v3/pay/verify"
        assert body == {"PaymentCode": "AbC42", "PaymentRefId": "12345", "Amount": 5000}
        if outcome == "duplicate-remote":
            return httpx.Response(409, json={"metaData": {"code": 110}})
        return httpx.Response(
            200,
            json={
                "code": "other" if outcome == "bad-code" else "AbC42",
                "amount": 50000 if outcome == "bad-amount" else 5000,
                "paymentRefId": 99 if outcome == "bad-ref" else 12345,
            },
        )

    flow = hosted_browser("payping", upstream, PAYPING_TOKEN="test-key", PAYPING_SANDBOX=False)
    assert flow.initiate().json()["redirect_url"] == "https://api.payping.ir/v3/pay/start/AbC42"
    data = {"clientRefId": order, "paymentCode": "AbC42", "paymentRefId": 12345, "amount": 5000}
    assert (
        flow.client.post(
            flow.url, {**data, "amount": 500}, content_type="application/json"
        ).status_code
        == 400
    )
    assert (
        flow.client.get(
            flow.url, {"data": json.dumps({**data, "clientRefId": "other"})}
        ).status_code
        == 400
    )
    assert len(calls) == 1
    flow.client.logout()
    if outcome == "raw":
        response = flow.client.post(flow.url, data, content_type="application/json")
    elif outcome == "query":
        response = flow.client.get(flow.url, {"data": json.dumps(data)})
    else:
        response = flow.client.post(flow.url, {"data": json.dumps(data), "status": "1"})
    assert response.json() == {"received": True}
    paid = outcome in {"form", "query", "raw"}
    assert Payment.objects.get().status == ("SUCCEEDED" if paid else "UNKNOWN")
    assert FulfillmentEvent.objects.count() == int(paid)
    if paid:
        assert Payment.objects.get().reference_id == "12345"
        assert (
            flow.client.get(flow.url, {"data": json.dumps(data)}).status_code == 200
            and len(calls) == 2
        )


@pytest.mark.parametrize("payload", ['{"paymentCode":"a","paymentCode":"b"}', "not-json", "[]"])
def test_payping_malformed_returns_do_not_reach_gateway(hosted_browser, payload):
    flow = hosted_browser(
        "payping",
        lambda r: pytest.fail("unexpected HTTP"),
        PAYPING_TOKEN="test-key",
        PAYPING_SANDBOX=False,
    )
    assert flow.client.post(flow.url, {"data": payload}).status_code == 400
