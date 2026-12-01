"""Aqaye Pardakht v2 JSON API. See references/providers/aqayepardakht.md."""

import re

from ..exceptions import ConfigurationError, GatewayUncertain
from ..hosted import GatewayReturn, HostedConfig, HostedGateway, positive_digits, required_field
from ..payment_adapter import CreatedPayment, VerifiedPayment


class Config(HostedConfig):
    credential_setting = "AQAYEPARDAKHT_PIN"
    sandbox_setting = "AQAYEPARDAKHT_SANDBOX"
    supports_sandbox = True

    def validate_credential(self):
        super().validate_credential()
        if not self.sandbox and self.merchant_id == "sandbox":
            raise ConfigurationError("A production PIN is required outside sandbox mode.")


class Gateway(HostedGateway):
    name = "aqayepardakht"
    api = "https://panel.aqayepardakht.ir/api/v2"
    unit_irr = 10
    # The verified transaction ID is stored as the receipt (at most 64 characters).
    authority_pattern = re.compile(r"[A-Za-z0-9_-]{1,64}")

    @property
    def pin(self):
        return "sandbox" if self.sandbox else self.config.merchant_id

    def create_payment(self, invoice):
        result = self.post(
            self.api + "/create",
            json={
                "pin": self.pin,
                "amount": self.wire_amount(invoice),
                "invoice_id": invoice.order_id,
                "callback": self.config.callback_url,
                "description": invoice.description,
            },
        )
        if result.get("status") != "success":
            raise GatewayUncertain()
        token = self.created_authority(result.get("transid"))
        prefix = "https://panel.aqayepardakht.ir/startpay/"
        if self.sandbox:
            prefix += "sandbox/"
        return CreatedPayment(token, prefix + token)

    def parse_return(self, request):
        status = required_field(request.POST, "status")
        return GatewayReturn(
            required_field(request.POST, "transid"), "OK" if status == "1" else "NOK"
        )

    def verify_payment(self, invoice, authority, receipt):
        amount = self.wire_amount(invoice)
        result = self.post(
            self.api + "/verify",
            json={"pin": self.pin, "transid": authority, "amount": amount},
        )
        if type(result.get("code")) not in (str, int) or str(result["code"]) != "1":
            raise GatewayUncertain()
        if "status" in result and result["status"] != "success":
            raise GatewayUncertain()
        if "transid" in result and result["transid"] != authority:
            raise GatewayUncertain()
        if "amount" in result and positive_digits(result["amount"]) != str(amount):
            raise GatewayUncertain()
        return VerifiedPayment(authority)
