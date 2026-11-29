"""
SLR(1) Parser  (Simple LR)
--------------------------
Builds LR(0) item sets; reduce actions are placed under FOLLOW(A).

Usage:  python slr_parser.py            (runs demo)
        python slr_parser.py "id + id * id"   (tokens separated by spaces)
"""
import sys
from lr_core import run, build_slr

GRAMMAR = """
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
"""

if __name__ == "__main__":
    tests = sys.argv[1:] or ["id + id * id", "( id + id ) * id", "id + * id"]
    run("SLR(1) PARSER", GRAMMAR, build_slr, tests)
