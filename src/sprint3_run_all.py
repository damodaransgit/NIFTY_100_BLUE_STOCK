"""
=============================================================================
SPRINT 3 MASTER RUNNER
=============================================================================
Executes the Screener, Peer Rankings, and Radar Charts in sequence.
=============================================================================
"""

import logging
from src.screener.sprint3_engine import run_screener
from src.analytics.sprint3_peer import run_peer_engine
from src.analytics.sprint3_radar import generate_radar_charts

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def main():
    print("===========================================")
    print("   STARTING SPRINT 3 EXECUTION PIPELINE    ")
    print("===========================================")
    
    # 1. Screener & Composite Score
    run_screener()
    print("-" * 43)
    
    # 2. Peer Percentiles
    run_peer_engine()
    print("-" * 43)
    
    # 3. Radar Charts
    generate_radar_charts()
    
    print("===========================================")
    print("   SPRINT 3 EXECUTION COMPLETE             ")
    print("===========================================")

if __name__ == "__main__":
    main()
