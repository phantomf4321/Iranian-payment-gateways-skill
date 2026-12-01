"""Look up a provider bundled with this Django template, selected in server settings."""

import re
from importlib import import_module

from ..exceptions import ConfigurationError
from ..payment_adapter import GatewayConfig, ZarinpalGateway


def gateway_types(name):
    if name == "zarinpal":
        return GatewayConfig, ZarinpalGateway
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9]{0,15}", name):
        raise ConfigurationError("Invalid PAYMENTS_PROVIDER.")
    path = f"{__name__}.{name}"
    try:
        module = import_module(path)
    except ModuleNotFoundError as error:
        if error.name != path:
            raise
        raise ConfigurationError("This checkout does not include that payment provider.") from None
    try:
        return module.Config, module.Gateway
    except AttributeError:
        raise ConfigurationError("This module is not a bundled payment provider.") from None
