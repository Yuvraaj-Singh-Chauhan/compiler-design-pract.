"""
CLR(1) Parser  (Canonical LR / LR(1))
-------------------------------------
Builds LR(1) item sets [A -> α•β, a]; reduces only on the exact lookahead.
Most powerful, but the largest number of states.

Usage:  python clr_parser.py
        python clr_parser.py "c d d"
"""
import sys
from lr_core import run, build_clr

GRAMMAR = """
S -> C C
C -> c C | d
"""

if __name__ == "__main__":
    tests = sys.argv[1:] or ["c d d", "c c d d", "c d"]
    run("CLR(1) PARSER (Canonical LR)", GRAMMAR, build_clr, tests)
