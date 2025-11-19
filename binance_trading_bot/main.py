import argparse
import os
from typing import Optional, Dict, Any

from dotenv import load_dotenv

from bot import BasicBot
from logger_config import get_logger


def load_env():
    """Load environment variables from .env if present."""
    if os.path.exists(".env"):
        load_dotenv(".env")


def positive_float(value: str) -> float:
    """argparse type: positive float."""
    try:
        v = float(value)
        if v <= 0:
            raise ValueError
        return v
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid positive float value: {value}")


def positive_int(value: str) -> int:
    """argparse type: positive int."""
    try:
        v = int(value)
        if v <= 0:
            raise ValueError
        return v
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid positive int value: {value}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simplified Binance Futures Testnet Trading Bot (USDT-M)."
    )

    parser.add_argument("--api-key", type=str, help="Binance API key. Can also be set via API_KEY env var.")
    parser.add_argument("--api-secret", type=str, help="Binance API secret. Can also be set via API_SECRET env var.")

    parser.add_argument("--symbol", type=str, help="Trading symbol, e.g. BTCUSDT.")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL", "buy", "sell"], help="Order side.")
    parser.add_argument(
        "--type",
        dest="order_type",
        type=str,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type.",
    )
    parser.add_argument("--quantity", type=positive_float, help="Order quantity.")
    parser.add_argument("--price", type=positive_float, help="Limit price (for LIMIT / STOP_LIMIT).")
    parser.add_argument("--stop-price", type=positive_float, help="Stop price (for STOP_LIMIT).")

    parser.add_argument("--leverage", type=positive_int, help="Optional leverage to set for the symbol.")
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level.",
    )

    parser.add_argument(
        "--no-testnet",
        action="store_true",
        help="Use production environment (NOT recommended). Default is testnet.",
    )

    return parser.parse_args()


def interactive_input(args: argparse.Namespace, logger) -> argparse.Namespace:
    """
    Fill missing arguments by asking the user in the terminal.
    """
    if not args.api_key:
        args.api_key = input("Enter Binance API Key (or leave blank to use env API_KEY): ").strip() or None
    if not args.api_secret:
        args.api_secret = input("Enter Binance API Secret (or leave blank to use env API_SECRET): ").strip() or None

    if not args.symbol:
        args.symbol = input("Enter symbol (default BTCUSDT): ").strip().upper() or "BTCUSDT"
    else:
        args.symbol = args.symbol.upper()

    if not args.side:
        args.side = input("Side (BUY/SELL): ").strip().upper()
    else:
        args.side = args.side.upper()

    if not args.order_type:
        ot = input("Order type (MARKET/LIMIT/STOP_LIMIT) [default MARKET]: ").strip().upper() or "MARKET"
        args.order_type = ot
    else:
        args.order_type = args.order_type.upper()

    if not args.quantity:
        while True:
            q = input("Quantity (positive number): ").strip()
            try:
                args.quantity = float(q)
                if args.quantity <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Invalid quantity. Please enter a positive number.")

    # For LIMIT and STOP_LIMIT we need price
    if args.order_type in ("LIMIT", "STOP_LIMIT") and not args.price:
        while True:
            p = input("Limit price (positive number): ").strip()
            try:
                args.price = float(p)
                if args.price <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Invalid price. Please enter a positive number.")

    # For STOP_LIMIT we also need stop-price
    if args.order_type == "STOP_LIMIT" and not args.stop_price:
        while True:
            sp = input("Stop price (positive number): ").strip()
            try:
                args.stop_price = float(sp)
                if args.stop_price <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Invalid stop price. Please enter a positive number.")

    # Optional leverage
    if not args.leverage:
        lev = input("Leverage (optional, press Enter to skip): ").strip()
        if lev:
            try:
                args.leverage = int(lev)
                if args.leverage <= 0:
                    raise ValueError
            except ValueError:
                logger.warning("Invalid leverage input. Ignoring leverage.")

    return args


def main():
    load_env()
    args = parse_args()

    logger = get_logger("cli", level=args.log_level)

    # Try to fill missing params interactively
    args = interactive_input(args, logger)

    # Fallback to env variables if still missing
    api_key = args.api_key or os.getenv("API_KEY")
    api_secret = args.api_secret or os.getenv("API_SECRET")

    if not api_key or not api_secret:
        logger.error("API key/secret not provided. Set via arguments or environment variables.")
        print("ERROR: API key/secret not provided. Please set them and try again.")
        return

    if args.side not in ("BUY", "SELL"):
        logger.error("Invalid side: %s. Must be BUY or SELL.", args.side)
        print("ERROR: Side must be BUY or SELL.")
        return

    if args.order_type not in ("MARKET", "LIMIT", "STOP_LIMIT"):
        logger.error("Invalid order type: %s.", args.order_type)
        print("ERROR: Order type must be MARKET, LIMIT, or STOP_LIMIT.")
        return

    testnet = not args.no_testnet

    try:
        bot = BasicBot(api_key, api_secret, testnet=testnet, log_level=args.log_level)
    except Exception as e:
        logger.error("Failed to initialize BasicBot: %s", e, exc_info=True)
        print(f"ERROR: Failed to initialize bot: {e}")
        return

    order_result: Optional[Dict[str, Any]] = None

    if args.order_type == "MARKET":
        logger.info("Placing MARKET order: %s %s %s", args.side, args.quantity, args.symbol)
        order_result = bot.place_market_order(
            symbol=args.symbol,
            side=args.side,
            quantity=args.quantity,
            leverage=args.leverage,
        )
    elif args.order_type == "LIMIT":
        logger.info("Placing LIMIT order: %s %s %s @ %s", args.side, args.quantity, args.symbol, args.price)
        order_result = bot.place_limit_order(
            symbol=args.symbol,
            side=args.side,
            quantity=args.quantity,
            price=args.price,
            leverage=args.leverage,
        )
    elif args.order_type == "STOP_LIMIT":
        logger.info(
            "Placing STOP-LIMIT order: %s %s %s stop=%s limit=%s",
            args.side,
            args.quantity,
            args.symbol,
            args.stop_price,
            args.price,
        )
        order_result = bot.place_stop_limit_order(
            symbol=args.symbol,
            side=args.side,
            quantity=args.quantity,
            stop_price=args.stop_price,
            limit_price=args.price,
            leverage=args.leverage,
        )

    if order_result is None:
        print("Order placement failed. Check logs/bot.log for details.")
    else:
        print("Order placed successfully!")
        print("Order details:")
        # Pretty print some key fields if present
        important_keys = [
            "symbol",
            "orderId",
            "clientOrderId",
            "side",
            "type",
            "status",
            "price",
            "origQty",
            "executedQty",
            "timeInForce",
            "updateTime",
        ]
        for key in important_keys:
            if key in order_result:
                print(f"- {key}: {order_result[key]}")

        print("\nFull raw response is available in logs/bot.log")


if __name__ == "__main__":
    main()

