#!/usr/bin/env python3
"""Deprecated: do not copy to live loadorder.txt. Restore patched backup in MO2 instead."""
from __future__ import annotations

import sys


def main() -> int:
    print("Do not use this script.")
    print("MO2 owns live loadorder.txt — patch a dated backup instead:")
    print("  python tools\\patch_loadorder_2026_07_03.py")
    print("Then in MO2: Plugins -> Restore backup -> pick timestamp from")
    print("  bs files\\LOADORDER_LATEST_BACKUP.txt")
    return 1


if __name__ == "__main__":
    sys.exit(main())
