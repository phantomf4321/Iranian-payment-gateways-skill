"""PayPing v3. See references/providers/payping.md."""

import json

from ..exceptions import GatewayUncertain, InvalidPayment
from ..hosted import GatewayReturn, HostedConfig, HostedGateway, positive_digits, required_field
from ..payment_adapter import CreatedPayment, VerifiedPayment


class Config(HostedConfig):
    credential_setting = "PAYPING_TOKEN"
    sandbox_setting = "PAYPING_SANDBOX"


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidPayment("Duplicate PayPing callback field.")
        result[key] = value
    return result


class Gateway(HostedGateway):
    name = "payping"
    api = "https://api.payping.ir/v3/pay"
    unit_irr = 10
    callback_methods = ("GET", "POST")

    @property
    def headers(self):
        return {"Authorization": f"Bearer {self.config.merchant_id}", "Accept": "application/json"}

    def create_payment(self, invoice):
        result = self.post(
            self.api,
            headers=self.headers,
            json={
                "Amount": self.wire_amount(invoice),
                "ReturnUrl": self.config.callback_url,
                "ClientRefId": invoice.order_id,
                "Description": invoice.description,
            },
        )
        code = self.created_authority(result.get("paymentCode"))
        return CreatedPayment(code, f"{self.api}/start/{code}")

    def parse_return(self, request):
        if request.method == "POST" and request.content_type == "application/json":
            raw, envelope = request.body, request.GET
        elif request.method == "POST":
            raw, envelope = required_field(request.POST, "data"), request.POST
        else:
            raw, envelope = required_field(request.GET, "data"), request.GET
        if not raw or len(raw) > 8192:
            raise InvalidPayment("Invalid PayPing callback size.")
        try:
            data = json.loads(raw, object_pairs_hook=unique_fields)
        except (ValueError, UnicodeError, RecursionError):
            raise InvalidPayment("Invalid PayPing callback JSON.") from None
        if not isinstance(data, dict):
            raise InvalidPayment("Expected a callback object.")
        code = self.validate_authority(data.get("paymentCode"))
        order = data.get("clientRefId")
        if not isinstance(order, str) or not order:
            raise InvalidPayment("Missing merchant order.")
        if "status" in envelope and required_field(envelope, "status") == "0":
            return GatewayReturn(code, "NOK", order)
        amount, receipt = (
            positive_digits(data.get("amount")),
            positive_digits(data.get("paymentRefId")),
        )
        if amount is None or receipt is None:
            raise InvalidPayment("Missing or invalid callback amount or payment reference.")
        return GatewayReturn(
            code, order_id=order, amount_irr=int(amount) * self.unit_irr, receipt=receipt
        )

    def verify_payment(self, invoice, authority, receipt):
        amount = self.wire_amount(invoice)
        if positive_digits(receipt) is None:
            raise InvalidPayment("A PayPing payment reference is required.")
        result = self.post(
            self.api + "/verify",
            headers=self.headers,
            json={
                "PaymentCode": authority,
                "PaymentRefId": receipt,
                "Amount": amount,
            },
        )
        if (
            result.get("code") != authority
            or positive_digits(result.get("amount")) != str(amount)
            or ("paymentRefId" in result and positive_digits(result["paymentRefId"]) != receipt)
        ):
            raise GatewayUncertain()
        return VerifiedPayment(receipt)
