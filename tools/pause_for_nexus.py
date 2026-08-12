#!/usr/bin/env python3
"""
Pause for Nexus rate limit (220-330 seconds).
Use when AI Shell timeout prevents long Start-Sleep from completing.

Usage:
  python pause_for_nexus.py          # Random 220-330s
  python pause_for_nexus.py 300      # Fixed 300s

Run this locally if AI pause requests time out. Then tell the AI to continue.
"""
import random
import sys
import time

def main():
    if len(sys.argv) > 1:
        try:
            secs = int(sys.argv[1])
        except ValueError:
            secs = random.randint(220, 330)
    else:
        secs = random.randint(220, 330)

    print(f"Pausing {secs}s for Nexus rate limit...")
    for i in range(secs):
        time.sleep(1)
        if (i + 1) % 60 == 0:
            print(f"  {i + 1}s / {secs}s")
    print(f"Done. Paused {secs}s.")

if __name__ == "__main__":
    main()
