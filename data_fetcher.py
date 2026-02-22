"""
Data Fetcher - Gets real-time market data from IBKR
"""

import pandas as pd
import numpy as np
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from ib_insync import IB, Stock, util
import logging

logger = logging.getLogger(__name__)


class IBKRDataFetcher:
    """
    Fetches real-time market data from Interactive Brokers
    """

    def __init__(self, host='127.0.0.1', port=7497, client_id=1):
        """
        Args:
            host: IBKR TWS/Gateway host
            port: 7497 for TWS Paper, 7496 for TWS Live
            client_id: Unique client ID
        """
        self.ib = IB()
        self.host = host
        self.port = port
        self.client_id = client_id
        self.connected = False

    async def connect(self) -> bool:
        """Connect to IBKR"""
        try:
            await self.ib.connectAsync(self.host, self.port, self.client_id)
            self.connected = True
            logger.info(f"✅ Connected to IBKR at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to IBKR: {e}")
            logger.error("Make sure TWS/IB Gateway is running and API is enabled!")
            return False

    def disconnect(self):
        """Disconnect from IBKR"""
        if self.connected:
            self.ib.disconnect()
            self.connected = False
            logger.info("Disconnected from IBKR")

    async def get_historical_bars(self,
                                 symbol: str,
                                 duration: str = '1 D',
                                 bar_size: str = '5 mins') -> Optional[pd.DataFrame]:
        """
        Get historical bar data

        Args:
            symbol: Stock ticker (e.g., 'SPY', 'AAPL')
            duration: How far back (e.g., '1 D', '2 D', '1 W')
            bar_size: Bar size (e.g., '1 min', '5 mins', '15 mins')

        Returns:
            DataFrame with OHLCV data
        """
        if not self.connected:
            logger.error("Not connected to IBKR")
            return None

        try:
            # Create contract
            contract = Stock(symbol, 'SMART', 'USD')

            # Request historical data
            bars = await self.ib.reqHistoricalDataAsync(
                contract,
                endDateTime='',
                durationStr=duration,
                barSizeSetting=bar_size,
                whatToShow='TRADES',
                useRTH=True,  # Regular trading hours only
                formatDate=1
            )

            if not bars:
                logger.warning(f"No data received for {symbol}")
                return None

            # Convert to DataFrame
            df = util.df(bars)

            # Rename columns to lowercase
            df.columns = [col.lower() for col in df.columns]

            # Set date as index
            df.set_index('date', inplace=True)

            logger.info(f"✅ Fetched {len(df)} bars for {symbol}")
            return df

        except Exception as e:
            logger.error(f"❌ Error fetching data for {symbol}: {e}")
            return None

    async def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current market price for a symbol"""
        if not self.connected:
            return None

        try:
            contract = Stock(symbol, 'SMART', 'USD')
            ticker = self.ib.reqMktData(contract, '', False, False)

            # Wait for price data
            await asyncio.sleep(2)

            # Get last price or close price
            price = ticker.last if ticker.last else ticker.close

            # Unsubscribe
            self.ib.cancelMktData(contract)

            return price

        except Exception as e:
            logger.error(f"Error getting price for {symbol}: {e}")
            return None

    async def fetch_market_data(self,
                               symbols: List[str],
                               bar_size: str = '5 mins') -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple symbols

        Args:
            symbols: List of tickers
            bar_size: Bar size for historical data

        Returns:
            Dict mapping symbol -> DataFrame
        """
        data = {}

        for symbol in symbols:
            df = await self.get_historical_bars(symbol, duration='1 D', bar_size=bar_size)
            if df is not None and not df.empty:
                data[symbol] = df
            else:
                logger.warning(f"Skipping {symbol} - no data")

            # Small delay to avoid rate limits
            await asyncio.sleep(0.1)

        return data


# Fallback: Demo data fetcher for testing without IBKR
class DemoDataFetcher:
    """
    Generates realistic demo data for testing
    Use this if IBKR is not available
    """

    def __init__(self):
        self.connected = True

    async def connect(self) -> bool:
        logger.info("📊 Using DEMO data mode (no IBKR connection)")
        return True

    def disconnect(self):
        pass

    async def get_historical_bars(self,
                                 symbol: str,
                                 duration: str = '1 D',
                                 bar_size: str = '5 mins') -> pd.DataFrame:
        """Generate realistic demo data"""

        # Determine number of bars based on duration and bar size
        bars_per_day = 78  # 6.5 hours * 60 min / 5 min bars

        if '1 D' in duration:
            num_bars = bars_per_day
        elif '2 D' in duration:
            num_bars = bars_per_day * 2
        else:
            num_bars = bars_per_day

        # Generate timestamps
        now = datetime.now()
        start = now - timedelta(days=1)
        dates = pd.date_range(start=start, periods=num_bars, freq='5min')

        # Generate realistic price data
        base_price = 400 if symbol == 'SPY' else 150
        prices = base_price + np.random.randn(num_bars).cumsum() * 0.5

        df = pd.DataFrame({
            'open': prices + np.random.randn(num_bars) * 0.2,
            'high': prices + abs(np.random.randn(num_bars) * 0.3),
            'low': prices - abs(np.random.randn(num_bars) * 0.3),
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, num_bars)
        }, index=dates)

        logger.info(f"📊 Generated demo data for {symbol}")
        return df

    async def fetch_market_data(self,
                               symbols: List[str],
                               bar_size: str = '5 mins') -> Dict[str, pd.DataFrame]:
        """Fetch demo data for all symbols"""
        data = {}
        for symbol in symbols:
            data[symbol] = await self.get_historical_bars(symbol, bar_size=bar_size)
        return data


# Factory function
def create_data_fetcher(use_demo: bool = False, **kwargs):
    """
    Create appropriate data fetcher

    Args:
        use_demo: If True, use demo data instead of IBKR
        **kwargs: Arguments for IBKRDataFetcher (host, port, client_id)

    Returns:
        Data fetcher instance
    """
    if use_demo:
        return DemoDataFetcher()
    else:
        return IBKRDataFetcher(**kwargs)
