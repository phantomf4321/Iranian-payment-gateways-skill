"""IDPay v1.1. See references/providers/idpay.md."""

from urllib.parse import urlsplit

from ..exceptions import GatewayUncertain, InvalidPayment
from ..hosted import GatewayReturn, HostedConfig, HostedGateway, positive_digits, required_field
from ..payment_adapter import CreatedPayment, VerifiedPayment


class Config(HostedConfig):
    credential_setting = "IDPAY_API_KEY"
    sandbox_setting = "IDPAY_SANDBOX"
    supports_sandbox = True


class Gateway(HostedGateway):
    name = "idpay"
    api = "https://api.idpay.ir/v1.1/payment"
    callback_methods = ("GET", "POST")

    @property
    def headers(self):
        return {"X-API-KEY": self.config.merchant_id, "X-SANDBOX": "1" if self.sandbox else "0"}

    def create_payment(self, invoice):
        data = self.post(
            self.api,
            expected=201,
            headers=self.headers,
            json={
                "order_id": invoice.order_id,
                "amount": self.wire_amount(invoice),
                "callback": self.config.callback_url,
                "desc": invoice.description,
            },
        )
        authority = self.created_authority(data.get("id"))
        link = data.get("link")
        if (
            not isinstance(link, str)
            or not link.isascii()
            or len(link) > 2048
            or any(ord(ch) <= 32 or ord(ch) == 127 or ch == "\\" for ch in link)
        ):
            raise GatewayUncertain()
        try:
            url = urlsplit(link)
        except ValueError:
            raise GatewayUncertain() from None
        if (
            url.scheme != "https"
            or url.netloc != "idpay.ir"
            or not url.path.startswith("/p/")
            or url.fragment
        ):
            raise GatewayUncertain()
        return CreatedPayment(authority, link)

    def parse_return(self, request):
        params = request.POST if request.method == "POST" else request.GET
        status = required_field(params, "status")
        if status in {"10", "100", "101"}:
            status = "OK"
        elif status in {"2", "3", "4", "5", "6", "7"}:
            status = "NOK"
        else:
            raise InvalidPayment("Unknown IDPay callback status.")
        amount = None
        if "amount" in params:
            amount = positive_digits(required_field(params, "amount"))
            if amount is None:
                raise InvalidPayment("Invalid callback amount.")
        return GatewayReturn(
            required_field(params, "id"),
            status,
            required_field(params, "order_id"),
            int(amount) if amount else None,
        )

    def verify_payment(self, invoice, authority, receipt):
        data = self.post(
            self.api + "/verify",
            headers=self.headers,
            json={"id": authority, "order_id": invoice.order_id},
        )
        status, track = str(data.get("status")), positive_digits(data.get("track_id"))
        if (
            status not in {"100", "101", "200"}
            or data.get("id") != authority
            or data.get("order_id") != invoice.order_id
            or positive_digits(data.get("amount")) != str(self.wire_amount(invoice))
            or track is None
        ):
            raise GatewayUncertain()
        return VerifiedPayment(track, already_verified=status in {"101", "200"})
