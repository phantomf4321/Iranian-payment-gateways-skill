"""Transport primitives for hosted checkout. No database or application settings here."""

import re
from dataclasses import dataclass

import httpx

from .exceptions import ConfigurationError, GatewayUncertain, InvalidPayment
from .payment_adapter import GatewayConfig, validate_authority


@dataclass(frozen=True)
class Invoice:
    # Merchant reference is generated from the durable attempt, never supplied by a callback.
    order_id: str
    amount: int
    currency: str
    description: str


@dataclass(frozen=True)
class GatewayReturn:
    authority: str
    status: str = "OK"
    order_id: str | None = None
    amount_irr: int | None = None
    receipt: str | None = None


def required_field(params, key):
    values = params.getlist(key)
    if len(values) != 1 or not values[0] or len(values[0]) > 4096:
        raise InvalidPayment("Missing, oversized or repeated callback parameter.")
    return values[0]


def positive_digits(value):
    """Canonicalize positive IDs and amounts so zero-padding cannot bypass uniqueness."""
    if type(value) not in (str, int):
        return None
    value = str(value)
    if not re.fullmatch(r"[0-9]{1,64}", value) or not int(value):
        return None
    return str(int(value))


class HostedConfig(GatewayConfig):
    supports_sandbox = False

    def validate_credential(self):
        if not isinstance(self.merchant_id, str) or not re.fullmatch(
            r"[!-~]{1,512}", self.merchant_id
        ):
            raise ConfigurationError(f"Configure {self.credential_setting} on the backend.")
        if self.sandbox and not self.supports_sandbox:
            raise ConfigurationError("This adapter has no documented sandbox mode.")


class HostedGateway:
    """One checkout per durable attempt. Never automatically repeat a network operation."""

    unit_irr = 1
    authority_pattern = re.compile(r"[A-Za-z0-9_-]{1,128}")
    callback_methods = ("POST",)

    def __init__(self, config, client):
        self.config = config
        self.client = client
        self.sandbox = config.sandbox

    def validate_amount(self, amount, currency):
        self.config.validate_amount(amount, currency)
        if amount % self.unit_irr:
            raise InvalidPayment("The frozen price cannot be represented in the gateway's unit.")

    def wire_amount(self, invoice):
        self.validate_amount(invoice.amount, invoice.currency)
        return invoice.amount // self.unit_irr

    def validate_authority(self, value):
        if not isinstance(value, str) or not self.authority_pattern.fullmatch(value):
            raise InvalidPayment("Invalid gateway identifier.")
        return value

    def created_authority(self, value):
        try:
            return self.validate_authority(str(value) if type(value) is int else value)
        except InvalidPayment:
            raise GatewayUncertain() from None

    def post(self, url, *, expected=200, **payload):
        try:
            response = self.client.post(
                url, **payload, timeout=httpx.Timeout(10, connect=3, pool=3), follow_redirects=False
            )
            if response.status_code != expected:
                raise GatewayUncertain()
            data = response.json()
        except (httpx.TransportError, ValueError, UnicodeError, RecursionError):
            raise GatewayUncertain() from None
        if not isinstance(data, dict):
            raise GatewayUncertain()
        return data


class ZarinpalCheckout:
    """Keep the original PaymentGateway contract for existing integrations and test doubles."""

    name = "zarinpal"
    validate_authority = staticmethod(validate_authority)

    def __init__(self, gateway):
        self.gateway = gateway

    def create_payment(self, invoice):
        return self.gateway.create_payment(
            amount=invoice.amount, currency=invoice.currency, description=invoice.description
        )

    def verify_payment(self, invoice, authority, receipt):
        return self.gateway.verify_payment(
            amount=invoice.amount, currency=invoice.currency, authority=authority
        )
