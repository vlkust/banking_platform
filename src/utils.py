from uuid import uuid4

import logging
from exceptions import InvalidOperationError


ALLOWED_STATUS_LIST = ["active", "frozen", "closed"]
ALLOWED_CURRENCY_LIST = ["RUB", "USD", "EUR", "CNY"]
ALLOWED_PORTFOLIO_ASSETS_LIST = ["stocks", "bonds", "etf"]
ALLOWED_CLIENT_STATUS_LIST = ["active", "blocked"]
ALLOWED_ACCOUNT_ATTRIBUTES = ["account_id", "owner", "status", "balance", "currency"]
ALLOWED_TRANSACTION_TYPE_LIST = ["transfer", "external_transfer", "deposit", "withdrawal"]
ALLOWED_TRANSACTION_STATUS_LIST = ["pending", "processing", "completed", "failed", "cancelled"]
ALLOWED_AUDIT_LEVEL_LIST = ["INFO", "WARNING", "ERROR", "CRITICAL"]
ALLOWED_RISK_LEVEL_LIST = ["low", "medium", "high"]
DEFAULT_AUDIT_FILE = "audit.log"
DEFAULT_LARGE_AMOUNT_LIMIT = 10000
DEFAULT_FREQUENT_OPERATION_LIMIT = 3
DEFAULT_EXCHANGE_RATES = {
        "RUB": 1.0,
        "USD": 90.0,
        "EUR": 100.0,
        "CNY": 12.0,
    }


def setup_logger() -> logging.Logger:
    """Configure and return the project logger.

    Returns:
        logging.Logger: Configured logger instance for the project.
    """
    logger = logging.getLogger(__name__)

    if not logger.handlers:
        logger.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        logger.addHandler(console_handler)

    return logger

logger = setup_logger()


def numeric_value_validation(value: float, value_name: str) -> None:
    """Validate a numeric value.

    Args:
        value: any numeric value.

    Raises:
        InvalidOperationError: If value is not numeric.
    """
    if not isinstance(value, (int, float)):
        logger.error(f"Invalid {value_name} type: {type(value).__name__}")
        raise InvalidOperationError(f"{value_name} must be a number.")

def positive_value_validation(value: float, value_name: str) -> None:
    """Validate a numeric value.

    Args:
        value: any numeric value.

    Raises:
        InvalidOperationError: If value is not positive.
    """    
    if value < 0:
        logger.error(f"Non-positive {value_name} attempted: {value}")
        raise InvalidOperationError(f"{value_name} must be equal to or greater than zero.")

def string_value_validation(value: str, allowed_list: dict, value_name: str) -> None:
    """Validate a string status.

    Args:
        value: any string value.

    Raises:
        InvalidOperationError: If value is not in the allowed list.
    """
    if value not in allowed_list:
        logger.error(f"Invalid {value_name}: {value}.")
        raise InvalidOperationError(f"Invalid {value_name}: {value}, allowed_list: {allowed_list}")

def generate_id(id: str | None = None, id_name: str = "") -> str:
    """Generate a short unique identifier.

    Returns:
        str: Short uppercase identifier based on UUID.
    """
    if not id:
        id = uuid4().hex[:8].upper()
        logger.info(f"{id_name} generated: {id}")
    return id

def convert_currency(amount: float, from_currency: str, to_currency: str, exchange_rates: dict | None = None) -> float:
    """Convert amount between currencies using exchange rates mapping.

    Args:
        amount: Amount to convert.
        from_currency: Source currency.
        to_currency: Target currency.
        exchange_rates: Optional custom exchange rates. Defaults to DEFAULT_EXCHANGE_RATES.

    Returns:
        float: Converted amount.

    Raises:
        InvalidOperationError: If source or target currency is not supported.
    """
    if not from_currency or not to_currency or from_currency == to_currency:
        return amount

    rates = exchange_rates or DEFAULT_EXCHANGE_RATES

    if from_currency not in rates:
        logger.error(f"Unsupported source currency: {from_currency}")
        raise InvalidOperationError(f"Unsupported source currency: {from_currency}")

    if to_currency not in rates:
        logger.error(f"Unsupported target currency: {to_currency}")
        raise InvalidOperationError(f"Unsupported target currency: {to_currency}")

    amount_in_base = amount * rates[from_currency]
    converted_amount = amount_in_base / rates[to_currency]

    logger.info(
        f"Currency converted: {amount} {from_currency} -> "
        f"{converted_amount:.2f} {to_currency}"
    )
    return converted_amount