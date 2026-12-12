"""Offline data engine for the showcase app: DuckDB + pandas over the synthetic CSV seed data. No Snowflake connection."""
import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
