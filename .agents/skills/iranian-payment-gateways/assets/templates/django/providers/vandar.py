"""Vandar IPG v3. See references/providers/vandar.md."""

import re

from ..exceptions import GatewayUncertain
from ..hosted import GatewayReturn, HostedConfig, HostedGateway, positive_digits, required_field
from ..payment_adapter import CreatedPayment, VerifiedPayment


class Config(HostedConfig):
    credential_setting = "VANDAR_API_KEY"
    sandbox_setting = "VANDAR_SANDBOX"
    supports_sandbox = True


def whole_rials(value):
    # The IPG sends both JSON integers and decimal strings such as "1000.00".
    if type(value) not in (str, int) or not re.fullmatch(r"[0-9]{1,19}(?:\.0{1,2})?", str(value)):
        raise GatewayUncertain()
    return int(str(value).partition(".")[0])


class Gateway(HostedGateway):
    name = "vandar"
    api = "https://ipg.vandar.io/api/v3"
    callback_methods = ("GET",)
    authority_pattern = re.compile(r"[A-Za-z0-9]{1,128}")

    def create_payment(self, invoice):
        data = self.post(
            self.api + "/send",
            json={
                "api_key": self.config.merchant_id,
                "amount": self.wire_amount(invoice),
                "callback_url": self.config.callback_url,
                "factorNumber": invoice.order_id,
                "description": invoice.description,
            },
        )
        if type(data.get("status")) is not int or data["status"] != 1:
            raise GatewayUncertain()
        token = self.created_authority(data.get("token"))
        return CreatedPayment(token, f"https://ipg.vandar.io/v3/{token}")

    def parse_return(self, request):
        status = required_field(request.GET, "payment_status")
        return GatewayReturn(
            required_field(request.GET, "token"), "OK" if status == "OK" else "NOK"
        )

    def verify_payment(self, invoice, authority, receipt):
        data = self.post(
            self.api + "/verify", json={"api_key": self.config.merchant_id, "token": authority}
        )
        if (
            type(data.get("status")) is not int
            or data["status"] != 1
            or data.get("factorNumber") != invoice.order_id
        ):
            raise GatewayUncertain()
        gross = whole_rials(data.get("amount"))
        expected = self.wire_amount(invoice)
        if gross != expected:
            # When the customer pays the fee, it is added to gross; the wallet receives the price.
            if whole_rials(data.get("realAmount")) != expected or gross != expected + whole_rials(
                data.get("wage")
            ):
                raise GatewayUncertain()
        reference = positive_digits(data.get("transId"))
        if reference is None:
            raise GatewayUncertain()
        return VerifiedPayment(reference)
