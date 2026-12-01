import httpx
import pytest
from django.http import QueryDict
from payments.exceptions import ConfigurationError, GatewayUncertain, InvalidPayment
from payments.hosted import HostedConfig, HostedGateway, positive_digits, required_field
from payments.providers import gateway_types


@pytest.mark.parametrize("value", [123, "123", "00123"])
def test_numeric_receipts_are_canonical(value):
    assert positive_digits(value) == "123"


@pytest.mark.parametrize("value", [True, 1.0, -1, "-1", "+1", "1.0", "۱", "1\n", "0", "", "9" * 65])
def test_invalid_numeric_receipts_are_rejected(value):
    assert positive_digits(value) is None


@pytest.mark.parametrize("query", ["", "token=", "token=a&token=b", "token=" + "a" * 4097])
def test_callback_fields_must_be_single_nonempty_bounded_values(query):
    with pytest.raises(InvalidPayment):
        required_field(QueryDict(query), "token")


@pytest.mark.parametrize("provider", ["examples", "missing", "../idpay", "", None])
def test_unbundled_provider_cannot_be_loaded(provider):
    with pytest.raises(ConfigurationError):
        gateway_types(provider)


@pytest.mark.parametrize(
    "mode",
    ["timeout", "redirect", "rate-limit", "upstream-error", "bad-json", "array", "deep-json"],
)
def test_ambiguous_upstream_result_never_retries_or_exposes_response(mode):
    calls = []

    def upstream(request):
        calls.append(request)
        if mode == "timeout":
            raise httpx.ReadTimeout("sensitive-upstream-detail")
        status = {"redirect": 302, "rate-limit": 429, "upstream-error": 500}.get(mode, 200)
        content = {"array": b"[]", "deep-json": b"[" * 2000 + b"]" * 2000}.get(
            mode, b"sensitive-upstream-detail"
        )
        return httpx.Response(
            status, content=content, headers={"Location": "https://other.example/"}
        )

    config = HostedConfig("test-key", False, "https://shop.example/callback/")
    with httpx.Client(transport=httpx.MockTransport(upstream)) as client:
        gateway = HostedGateway(config, client)
        with pytest.raises(GatewayUncertain) as error:
            gateway.post("https://gateway.example/verify", json={"pin": "test-key"})
    assert len(calls) == 1
    assert "sensitive-upstream-detail" not in str(error.value)
    assert "test-key" not in str(error.value)
    assert "test-key" not in repr(config)
