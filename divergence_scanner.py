"""
Divergence Scanner - Finds stocks showing relative strength/weakness vs SPY
Based on BenV's Strength & Weakness Strategy (STR001)
"""

import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import List, Dict
from spy_analyzer import TrendState, SPYAnalysis


@dataclass
class DivergenceSignal:
    """Represents a divergence trading signal"""
    ticker: str
    direction: str  # "bullish" or "bearish"
    spy_state: TrendState
    stock_price: float
    stock_change_pct: float
    spy_change_pct: float
    divergence_strength: float  # 0-100, higher = stronger divergence
    confidence: float  # 0-100
    entry_price: float
    suggested_strike: float
    suggested_expiration: str  # "0DTE", "1DTE", "Weekly"
    take_profit_pct: float
    stop_loss_pct: float
    reason: str  # Explanation of the signal

    def __repr__(self):
        return (f"{self.ticker} {self.direction.upper()} | "
                f"Confidence: {self.confidence:.0f}% | "
                f"Strike: ${self.suggested_strike:.0f} {self.suggested_expiration}")


class DivergenceScanner:
    """
    Scans for stocks showing divergence from SPY

    BenV's Strategy Logic:
    1. SPY in DOWNTREND_BOUNCE → Find stocks still going DOWN (bearish divergence)
    2. SPY in UPTREND_PULLBACK → Find stocks still going UP (bullish divergence)
    """

    def __init__(self, min_divergence_strength: float = 60.0):
        self.min_divergence_strength = min_divergence_strength

    def calculate_relative_strength(self,
                                   stock_df: pd.DataFrame,
                                   spy_df: pd.DataFrame,
                                   lookback_bars: int = 10) -> Dict:
        """
        Calculate how stock is performing relative to SPY

        Returns:
            dict with:
            - stock_change_pct: Stock price change %
            - spy_change_pct: SPY price change %
            - divergence_strength: How much they diverge (0-100)
            - is_weaker: Bool, is stock weaker than SPY?
            - is_stronger: Bool, is stock stronger than SPY?
        """
        # Get recent price changes
        stock_recent = stock_df.tail(lookback_bars)
        spy_recent = spy_df.tail(lookback_bars)

        stock_change = ((stock_recent['close'].iloc[-1] / stock_recent['close'].iloc[0]) - 1) * 100
        spy_change = ((spy_recent['close'].iloc[-1] / spy_recent['close'].iloc[0]) - 1) * 100

        # Calculate divergence
        divergence = abs(stock_change - spy_change)

        # Normalize to 0-100 scale (10% divergence = 100 strength)
        divergence_strength = min(divergence * 10, 100)

        return {
            'stock_change_pct': stock_change,
            'spy_change_pct': spy_change,
            'divergence_strength': divergence_strength,
            'is_weaker': stock_change < spy_change - 0.5,  # Stock underperforming by >0.5%
            'is_stronger': stock_change > spy_change + 0.5  # Stock outperforming by >0.5%
        }

    def check_technical_confirmation(self, stock_df: pd.DataFrame,
                                    direction: str) -> tuple:
        """
        Check technical indicators for confirmation

        Returns:
            (is_confirmed: bool, confidence_boost: float)
        """
        latest = stock_df.iloc[-1]
        confidence_boost = 0.0

        # Calculate simple EMA for stock
        stock_df['ema_20'] = stock_df['close'].ewm(span=20, adjust=False).mean()
        latest_ema = stock_df['ema_20'].iloc[-1]

        if direction == "bearish":
            # For bearish: Want stock below its own EMA
            if latest['close'] < latest_ema:
                confidence_boost += 15
                # Bonus if breaking down through EMA
                if stock_df['close'].iloc[-2] > stock_df['ema_20'].iloc[-2]:
                    confidence_boost += 10

        elif direction == "bullish":
            # For bullish: Want stock above its own EMA
            if latest['close'] > latest_ema:
                confidence_boost += 15
                # Bonus if breaking up through EMA
                if stock_df['close'].iloc[-2] < stock_df['ema_20'].iloc[-2]:
                    confidence_boost += 10

        # Volume confirmation
        if 'volume' in stock_df.columns:
            avg_volume = stock_df['volume'].tail(20).mean()
            if latest['volume'] > avg_volume * 1.2:  # 20% above average
                confidence_boost += 10

        is_confirmed = confidence_boost >= 15
        return is_confirmed, confidence_boost

    def suggest_option_parameters(self,
                                 stock_price: float,
                                 direction: str,
                                 spy_analysis: SPYAnalysis) -> Dict:
        """
        Suggest option strike and expiration based on BenV's guidelines

        BenV's Rules:
        - Strike: ATM or 1-2 strikes OTM, Delta 0.40-0.50
        - Expiration: 0-3 DTE for quick moves
        - Take Profit: 50-100% (double your money)
        - Stop Loss: -50%
        """
        # Estimate ATM and OTM strikes (simplified, real impl would use options chain)
        atm_strike = round(stock_price)

        if direction == "bearish":
            # For PUTs: Go slightly OTM (below current price)
            suggested_strike = atm_strike - 2  # 2 strikes OTM
            option_type = "PUT"

        else:  # bullish
            # For CALLs: Go slightly OTM (above current price)
            suggested_strike = atm_strike + 2  # 2 strikes OTM
            option_type = "CALL"

        # Expiration based on confidence
        if spy_analysis.confidence >= 80:
            expiration = "0DTE"  # Same day if very confident
        elif spy_analysis.confidence >= 65:
            expiration = "1DTE"  # Next day
        else:
            expiration = "Weekly"  # This week's Friday

        return {
            'strike': suggested_strike,
            'expiration': expiration,
            'option_type': option_type,
            'take_profit_pct': 100.0,  # Target 100% gain
            'stop_loss_pct': -50.0     # Stop at -50%
        }

    def scan_for_bearish_divergence(self,
                                   stock_data: Dict[str, pd.DataFrame],
                                   spy_df: pd.DataFrame,
                                   spy_analysis: SPYAnalysis) -> List[DivergenceSignal]:
        """
        Find stocks showing WEAKNESS while SPY bounces

        Setup: SPY in downtrend but temporarily bouncing up
        Target: Stocks that DON'T bounce, continue down
        Trade: Enter PUT options on weak stocks
        """
        signals = []

        # Only scan when SPY is in correct state
        if spy_analysis.trend_state != TrendState.DOWNTREND_BOUNCE:
            return signals

        for ticker, stock_df in stock_data.items():
            if len(stock_df) < 20:  # Need enough data
                continue

            # Calculate relative strength
            rel_strength = self.calculate_relative_strength(stock_df, spy_df)

            # Check if stock is weaker than SPY
            if not rel_strength['is_weaker']:
                continue

            # Log for debugging
            logger.debug(f"   {ticker}: Divergence={rel_strength['divergence_strength']:.0f}, "
                        f"Stock={rel_strength['stock_change_pct']:+.1f}%, "
                        f"SPY={rel_strength['spy_change_pct']:+.1f}%")

            # Check divergence strength
            if rel_strength['divergence_strength'] < self.min_divergence_strength:
                logger.debug(f"      ❌ Rejected: Divergence {rel_strength['divergence_strength']:.0f} < {self.min_divergence_strength}")
                continue

            # Technical confirmation
            is_confirmed, conf_boost = self.check_technical_confirmation(
                stock_df, "bearish"
            )

            if not is_confirmed:
                logger.debug(f"      ❌ Rejected: Failed technical confirmation")
                continue

            # Calculate final confidence
            base_confidence = spy_analysis.confidence
            divergence_contribution = rel_strength['divergence_strength'] * 0.3
            final_confidence = min(base_confidence + conf_boost + divergence_contribution, 100)

            logger.debug(f"      ✅ SIGNAL! Confidence={final_confidence:.0f}% "
                        f"(SPY:{base_confidence:.0f} + Tech:{conf_boost:.0f} + Div:{divergence_contribution:.0f})")

            # Get option suggestions
            latest_price = stock_df['close'].iloc[-1]
            option_params = self.suggest_option_parameters(
                latest_price, "bearish", spy_analysis
            )

            # Create signal
            signal = DivergenceSignal(
                ticker=ticker,
                direction="bearish",
                spy_state=spy_analysis.trend_state,
                stock_price=latest_price,
                stock_change_pct=rel_strength['stock_change_pct'],
                spy_change_pct=rel_strength['spy_change_pct'],
                divergence_strength=rel_strength['divergence_strength'],
                confidence=final_confidence,
                entry_price=latest_price,
                suggested_strike=option_params['strike'],
                suggested_expiration=option_params['expiration'],
                take_profit_pct=option_params['take_profit_pct'],
                stop_loss_pct=option_params['stop_loss_pct'],
                reason=f"SPY bouncing +{spy_analysis.trend_state.value}, "
                       f"{ticker} still weak ({rel_strength['stock_change_pct']:.1f}%). "
                       f"Divergence: {rel_strength['divergence_strength']:.0f}/100"
            )

            signals.append(signal)

        # Sort by confidence (best signals first)
        signals.sort(key=lambda x: x.confidence, reverse=True)
        return signals

    def scan_for_bullish_divergence(self,
                                   stock_data: Dict[str, pd.DataFrame],
                                   spy_df: pd.DataFrame,
                                   spy_analysis: SPYAnalysis) -> List[DivergenceSignal]:
        """
        Find stocks showing STRENGTH while SPY pulls back

        Setup: SPY in uptrend but temporarily pulling back
        Target: Stocks that DON'T pull back, continue up
        Trade: Enter CALL options on strong stocks
        """
        signals = []

        # Only scan when SPY is in correct state
        if spy_analysis.trend_state != TrendState.UPTREND_PULLBACK:
            return signals

        for ticker, stock_df in stock_data.items():
            if len(stock_df) < 20:
                continue

            # Calculate relative strength
            rel_strength = self.calculate_relative_strength(stock_df, spy_df)

            # Check if stock is stronger than SPY
            if not rel_strength['is_stronger']:
                continue

            # Log for debugging
            logger.debug(f"   {ticker}: Divergence={rel_strength['divergence_strength']:.0f}, "
                        f"Stock={rel_strength['stock_change_pct']:+.1f}%, "
                        f"SPY={rel_strength['spy_change_pct']:+.1f}%")

            # Check divergence strength
            if rel_strength['divergence_strength'] < self.min_divergence_strength:
                logger.debug(f"      ❌ Rejected: Divergence {rel_strength['divergence_strength']:.0f} < {self.min_divergence_strength}")
                continue

            # Technical confirmation
            is_confirmed, conf_boost = self.check_technical_confirmation(
                stock_df, "bullish"
            )

            if not is_confirmed:
                continue

            # Calculate final confidence
            base_confidence = spy_analysis.confidence
            divergence_contribution = rel_strength['divergence_strength'] * 0.3
            final_confidence = min(base_confidence + conf_boost + divergence_contribution, 100)

            # Get option suggestions
            latest_price = stock_df['close'].iloc[-1]
            option_params = self.suggest_option_parameters(
                latest_price, "bullish", spy_analysis
            )

            # Create signal
            signal = DivergenceSignal(
                ticker=ticker,
                direction="bullish",
                spy_state=spy_analysis.trend_state,
                stock_price=latest_price,
                stock_change_pct=rel_strength['stock_change_pct'],
                spy_change_pct=rel_strength['spy_change_pct'],
                divergence_strength=rel_strength['divergence_strength'],
                confidence=final_confidence,
                entry_price=latest_price,
                suggested_strike=option_params['strike'],
                suggested_expiration=option_params['expiration'],
                take_profit_pct=option_params['take_profit_pct'],
                stop_loss_pct=option_params['stop_loss_pct'],
                reason=f"SPY pulling back ({spy_analysis.trend_state.value}), "
                       f"{ticker} still strong (+{rel_strength['stock_change_pct']:.1f}%). "
                       f"Divergence: {rel_strength['divergence_strength']:.0f}/100"
            )

            signals.append(signal)

        # Sort by confidence
        signals.sort(key=lambda x: x.confidence, reverse=True)
        return signals

    def scan(self,
            stock_data: Dict[str, pd.DataFrame],
            spy_df: pd.DataFrame,
            spy_analysis: SPYAnalysis) -> List[DivergenceSignal]:
        """
        Main scanning method - finds ALL divergence signals

        Returns:
            List of DivergenceSignal objects, sorted by confidence
        """
        all_signals = []

        # Scan for bearish divergence (PUTs)
        bearish_signals = self.scan_for_bearish_divergence(
            stock_data, spy_df, spy_analysis
        )
        all_signals.extend(bearish_signals)

        # Scan for bullish divergence (CALLs)
        bullish_signals = self.scan_for_bullish_divergence(
            stock_data, spy_df, spy_analysis
        )
        all_signals.extend(bullish_signals)

        # Return top signals only (avoid information overload)
        return all_signals[:10]  # Top 10 signals
