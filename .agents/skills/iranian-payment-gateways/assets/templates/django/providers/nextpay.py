"""NextPay's classic HTTP form protocol, documented in references/providers/nextpay.md."""

import re

from ..exceptions import GatewayUncertain
from ..hosted import GatewayReturn, HostedConfig, HostedGateway, required_field
from ..payment_adapter import CreatedPayment, VerifiedPayment


class Config(HostedConfig):
    credential_setting = "NEXTPAY_API_KEY"
    sandbox_setting = "NEXTPAY_SANDBOX"


class Gateway(HostedGateway):
    name = "nextpay"
    api = "https://api.nextpay.org/gateway"
    unit_irr = 10
    authority_pattern = re.compile(
        r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}"
    )

    def create_payment(self, invoice):
        result = self.post(
            self.api + "/token.http",
            data={
                "api_key": self.config.merchant_id,
                "order_id": invoice.order_id,
                "amount": self.wire_amount(invoice),
                "callback_uri": self.config.callback_url,
            },
        )
        if str(result.get("code")) != "-1":
            raise GatewayUncertain()
        token = self.created_authority(result.get("trans_id"))
        return CreatedPayment(token, f"{self.api}/payment/{token}")

    def parse_return(self, request):
        return GatewayReturn(
            required_field(request.POST, "trans_id"),
            order_id=required_field(request.POST, "order_id"),
        )

    def verify_payment(self, invoice, authority, receipt):
        amount = self.wire_amount(invoice)
        result = self.post(
            self.api + "/verify.http",
            data={
                "api_key": self.config.merchant_id,
                "order_id": invoice.order_id,
                "amount": amount,
                "trans_id": authority,
            },
        )
        if str(result.get("code")) != "0":
            raise GatewayUncertain()
        for key, expected in (
            ("trans_id", authority),
            ("order_id", invoice.order_id),
            ("amount", str(amount)),
        ):
            if key in result and str(result[key]) != expected:
                raise GatewayUncertain()
        # The provider plugin records the verified transaction UUID as the transaction reference.
        return VerifiedPayment(authority)
