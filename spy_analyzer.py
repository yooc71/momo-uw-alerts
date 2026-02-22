"""
SPY Trend Analyzer - Identifies market direction and key levels
Based on BenV's EMA and Support/Resistance strategy
"""

import pandas as pd
import numpy as np
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, List


class TrendState(Enum):
    """SPY market trend states"""
    DOWNTREND = "downtrend"
    DOWNTREND_BOUNCE = "downtrend_bounce"  # Temporary bounce in downtrend
    UPTREND = "uptrend"
    UPTREND_PULLBACK = "uptrend_pullback"  # Temporary pullback in uptrend
    SIDEWAYS = "sideways"
    UNKNOWN = "unknown"


@dataclass
class SPYAnalysis:
    """Analysis result for SPY"""
    timestamp: pd.Timestamp
    price: float
    trend_state: TrendState
    ema_21: float
    ema_55: float
    ema_100: float
    ema_200: float
    above_ema_21: bool
    above_ema_55: bool
    support_level: Optional[float]
    resistance_level: Optional[float]
    confidence: float  # 0-100
    signal_quality: str  # "high", "medium", "low"

    def __repr__(self):
        return (f"SPY Analysis: {self.price:.2f} | "
                f"Trend: {self.trend_state.value} | "
                f"Confidence: {self.confidence:.0f}%")


class SPYAnalyzer:
    """
    Analyzes SPY to determine market trend and trading opportunities
    """

    def __init__(self):
        self.ema_periods = {
            'ema_21': 21,   # Yellow line - short-term trend
            'ema_55': 55,   # Green line - medium-term trend
            'ema_100': 100, # Cyan line
            'ema_200': 200  # Long-term trend
        }

    def calculate_emas(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all EMA lines"""
        for name, period in self.ema_periods.items():
            df[name] = df['close'].ewm(span=period, adjust=False).mean()
        return df

    def identify_support_resistance(self, df: pd.DataFrame,
                                    lookback_periods: int = 20) -> tuple:
        """
        Identify key support and resistance levels
        Using swing highs/lows from recent price action
        """
        recent_data = df.tail(lookback_periods)

        # Find recent swing highs and lows
        highs = recent_data['high'].nlargest(3).mean()
        lows = recent_data['low'].nsmallest(3).mean()

        current_price = df['close'].iloc[-1]

        # Resistance is above current price
        resistance = highs if highs > current_price else None

        # Support is below current price
        support = lows if lows < current_price else None

        return support, resistance

    def determine_trend_state(self, df: pd.DataFrame) -> TrendState:
        """
        Determine current trend state based on price vs EMAs

        Key Logic from BenV:
        - DOWNTREND: Price below EMA 21, especially if can't break above it
        - DOWNTREND_BOUNCE: In downtrend but temporarily moving up toward EMA
        - UPTREND: Price above EMA 21 and holding
        - UPTREND_PULLBACK: In uptrend but temporarily pulling back to EMA
        - SIDEWAYS: Choppy, no clear direction
        """
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        price = latest['close']
        prev_price = prev['close']
        ema_21 = latest['ema_21']
        ema_55 = latest['ema_55']

        # Check last 5 bars for trend confirmation
        recent_bars = df.tail(5)
        bars_below_ema21 = (recent_bars['close'] < recent_bars['ema_21']).sum()
        bars_above_ema21 = (recent_bars['close'] > recent_bars['ema_21']).sum()

        # DOWNTREND: Below EMA 21, failed to break above
        if price < ema_21 and bars_below_ema21 >= 3:
            # Check if bouncing toward EMA (SETUP OPPORTUNITY)
            if price > prev_price and price < ema_21 * 1.01:  # Within 1% of EMA
                return TrendState.DOWNTREND_BOUNCE
            return TrendState.DOWNTREND

        # UPTREND: Above EMA 21, holding above
        elif price > ema_21 and bars_above_ema21 >= 3:
            # Check if pulling back toward EMA (SETUP OPPORTUNITY)
            if price < prev_price and price > ema_21 * 0.99:  # Within 1% of EMA
                return TrendState.UPTREND_PULLBACK
            return TrendState.UPTREND

        # SIDEWAYS: Choppy around EMAs
        else:
            return TrendState.SIDEWAYS

    def calculate_confidence(self, df: pd.DataFrame,
                           trend_state: TrendState) -> float:
        """
        Calculate confidence in the trend analysis (0-100)
        Higher confidence = clearer setup
        """
        latest = df.iloc[-1]
        confidence = 50.0  # Base confidence

        # Factor 1: Distance from EMA (clearer trend = higher confidence)
        price = latest['close']
        ema_21 = latest['ema_21']
        distance_pct = abs((price - ema_21) / ema_21 * 100)

        if distance_pct > 2.0:  # More than 2% away = very clear trend
            confidence += 20
        elif distance_pct > 1.0:  # 1-2% away = clear trend
            confidence += 10

        # Factor 2: EMA alignment (all EMAs in order = stronger trend)
        emas_aligned = (
            (latest['ema_21'] < latest['ema_55'] < latest['ema_100']) or
            (latest['ema_21'] > latest['ema_55'] > latest['ema_100'])
        )
        if emas_aligned:
            confidence += 15

        # Factor 3: Volume confirmation (higher volume = more reliable)
        if 'volume' in latest.index:
            avg_volume = df['volume'].tail(20).mean()
            if latest['volume'] > avg_volume * 1.2:
                confidence += 10

        # Factor 4: Setup opportunities get bonus
        if trend_state in [TrendState.DOWNTREND_BOUNCE, TrendState.UPTREND_PULLBACK]:
            confidence += 15  # These are the setups we want!

        return min(confidence, 100.0)

    def analyze(self, df: pd.DataFrame) -> SPYAnalysis:
        """
        Main analysis method - returns complete SPY analysis

        Args:
            df: DataFrame with OHLCV data (must have 'close', 'high', 'low' columns)

        Returns:
            SPYAnalysis object with all trend information
        """
        # Calculate EMAs
        df = self.calculate_emas(df)

        # Get latest bar
        latest = df.iloc[-1]

        # Determine trend
        trend_state = self.determine_trend_state(df)

        # Find support/resistance
        support, resistance = self.identify_support_resistance(df)

        # Calculate confidence
        confidence = self.calculate_confidence(df, trend_state)

        # Determine signal quality
        if confidence >= 80:
            quality = "high"
        elif confidence >= 60:
            quality = "medium"
        else:
            quality = "low"

        return SPYAnalysis(
            timestamp=latest.name if hasattr(latest, 'name') else pd.Timestamp.now(),
            price=latest['close'],
            trend_state=trend_state,
            ema_21=latest['ema_21'],
            ema_55=latest['ema_55'],
            ema_100=latest['ema_100'],
            ema_200=latest['ema_200'],
            above_ema_21=latest['close'] > latest['ema_21'],
            above_ema_55=latest['close'] > latest['ema_55'],
            support_level=support,
            resistance_level=resistance,
            confidence=confidence,
            signal_quality=quality
        )


if __name__ == "__main__":
    # Test with sample data
    dates = pd.date_range('2024-01-01', periods=100, freq='5min')
    test_data = pd.DataFrame({
        'close': np.random.randn(100).cumsum() + 400,
        'high': np.random.randn(100).cumsum() + 402,
        'low': np.random.randn(100).cumsum() + 398,
        'volume': np.random.randint(1000000, 5000000, 100)
    }, index=dates)

    analyzer = SPYAnalyzer()
    result = analyzer.analyze(test_data)

    print(result)
    print(f"\nSupport: ${result.support_level:.2f}" if result.support_level else "No support")
    print(f"Resistance: ${result.resistance_level:.2f}" if result.resistance_level else "No resistance")
