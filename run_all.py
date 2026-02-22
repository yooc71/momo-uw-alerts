"""
Unified Launcher - Runs both trading strategies together:
1. STR001 (Strength & Weakness) - scans every 5 minutes
2. Momo/UW Alert Sender - monitors flow alerts in real-time

Press Ctrl+C to stop both
"""

import asyncio
import subprocess
import sys
import signal
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger(__name__)


class UnifiedRunner:
    """Runs both trading strategies in parallel"""

    def __init__(self):
        self.processes = []
        self.running = True

    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        logger.info("\n👋 Shutting down both strategies...")
        self.running = False

        # Kill all subprocesses
        for proc in self.processes:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except:
                proc.kill()

        sys.exit(0)

    async def run(self):
        """Run both strategies in parallel"""

        # Register signal handler for Ctrl+C
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)

        logger.info("=" * 70)
        logger.info("🚀 UNIFIED TRADING AGENT LAUNCHER")
        logger.info("=" * 70)
        logger.info("📊 Strategy 1: STR001 (Strength & Weakness) - Every 5 minutes")
        logger.info("📡 Strategy 2: Momo/UW Flow Monitor - Real-time alerts")
        logger.info("=" * 70)
        logger.info("\n💡 Press Ctrl+C to stop both strategies\n")
        logger.info("=" * 70)

        try:
            # Start Strategy 1: Main trading agent (STR001)
            logger.info("🔵 Starting STR001 Trading Agent...")
            proc1 = subprocess.Popen(
                [sys.executable, "main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            self.processes.append(proc1)

            # Start Strategy 2: Momo/UW alert sender
            logger.info("🟢 Starting Momo/UW Alert Sender...")
            proc2 = subprocess.Popen(
                [sys.executable, "momo_alert_sender.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            self.processes.append(proc2)

            logger.info("\n✅ Both strategies are now running!\n")

            # Monitor both processes and stream their output
            while self.running:
                # Check if processes are still alive
                if proc1.poll() is not None:
                    logger.error("❌ STR001 Agent stopped unexpectedly")
                    break

                if proc2.poll() is not None:
                    logger.error("❌ Momo/UW Sender stopped unexpectedly")
                    break

                # Read output from both processes
                # STR001 output
                if proc1.stdout:
                    line = proc1.stdout.readline()
                    if line:
                        print(f"[STR001] {line.rstrip()}")

                # Momo/UW output
                if proc2.stdout:
                    line = proc2.stdout.readline()
                    if line:
                        print(f"[MOMO/UW] {line.rstrip()}")

                await asyncio.sleep(0.1)

        except Exception as e:
            logger.error(f"💥 Error: {e}")
        finally:
            # Clean up
            for proc in self.processes:
                try:
                    proc.terminate()
                    proc.wait(timeout=5)
                except:
                    proc.kill()

            logger.info("✅ Shutdown complete")


def main():
    """Entry point"""
    runner = UnifiedRunner()
    asyncio.run(runner.run())


if __name__ == "__main__":
    main()
