from typing import Optional, Dict, Any
import os

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from logger_config import get_logger


class BasicBot:
    """
    A basic Binance Futures Testnet trading bot.

    Supports:
    - Market orders
    - Limit orders
    - Stop-Limit orders (bonus)
    """

    def __init__(self, api_key: str, api_secret: str, testnet: bool = True, log_level: str = "INFO"):
        self.logger = get_logger(__name__, level=log_level)

        if not api_key or not api_secret:
            raise ValueError("API key and secret must be provided.")

        self.logger.info("Initializing Binance Client (testnet=%s)", testnet)
        self.client = Client(api_key, api_secret, testnet=testnet)

        # Ensure Futures Testnet URL as per assignment instructions
        # NOTE: python-binance normally uses demo-fapi.binance.com for testnet,
        # but the assignment explicitly mentions https://testnet.binancefuture.com
        if testnet:
            # For USDT-M Futures, append /fapi to the base URL
            self.client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
            self.logger.info("Using custom Futures Testnet URL: %s", self.client.FUTURES_URL)

    # --------- Internal Helper --------- #

    def _log_request(self, endpoint: str, params: Dict[str, Any]):
        self.logger.info("API Request - %s - params=%s", endpoint, params)

    def _log_response(self, endpoint: str, response: Dict[str, Any]):
        self.logger.info("API Response - %s - response=%s", endpoint, response)

    def _handle_exception(self, e: Exception):
        if isinstance(e, BinanceAPIException):
            self.logger.error("BinanceAPIException: %s", e)
        elif isinstance(e, BinanceRequestException):
            self.logger.error("BinanceRequestException: %s", e)
        else:
            self.logger.error("Unexpected exception: %s", e, exc_info=True)

    # --------- Public Methods --------- #

    def set_leverage(self, symbol: str, leverage: int) -> Optional[Dict[str, Any]]:
        """
        Set leverage for a symbol (optional helper).
        """
        endpoint = "futures_change_leverage"
        params = {"symbol": symbol.upper(), "leverage": leverage}

        try:
            self._log_request(endpoint, params)
            resp = self.client.futures_change_leverage(**params)
            self._log_response(endpoint, resp)
            return resp
        except Exception as e:
            self._handle_exception(e)
            return None

    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        leverage: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Place a market order on Binance Futures.

        :param symbol: e.g. "BTCUSDT"
        :param side: "BUY" or "SELL"
        :param quantity: order quantity (in contracts)
        :param leverage: optional leverage to set before placing order
        """
        symbol = symbol.upper()
        side = side.upper()

        if leverage is not None:
            self.set_leverage(symbol, leverage)

        endpoint = "futures_create_order"
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }

        try:
            self._log_request(endpoint, params)
            resp = self.client.futures_create_order(**params)
            self._log_response(endpoint, resp)
            return resp
        except Exception as e:
            self._handle_exception(e)
            return None

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
        leverage: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Place a limit order on Binance Futures.
        """
        symbol = symbol.upper()
        side = side.upper()

        if leverage is not None:
            self.set_leverage(symbol, leverage)

        endpoint = "futures_create_order"
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "timeInForce": time_in_force,
            "quantity": quantity,
            "price": price,
        }

        try:
            self._log_request(endpoint, params)
            resp = self.client.futures_create_order(**params)
            self._log_response(endpoint, resp)
            return resp
        except Exception as e:
            self._handle_exception(e)
            return None

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
        limit_price: float,
        time_in_force: str = "GTC",
        leverage: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Place a Stop-Limit order on Binance Futures (bonus).

        For USDT-M Futures, stop-limit is usually created using:
        type="STOP" with stopPrice & price.
        """
        symbol = symbol.upper()
        side = side.upper()

        if leverage is not None:
            self.set_leverage(symbol, leverage)

        endpoint = "futures_create_order"
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "timeInForce": time_in_force,
            "quantity": quantity,
            "price": limit_price,
            "stopPrice": stop_price,
        }

        try:
            self._log_request(endpoint, params)
            resp = self.client.futures_create_order(**params)
            self._log_response(endpoint, resp)
            return resp
        except Exception as e:
            self._handle_exception(e)
            return None

