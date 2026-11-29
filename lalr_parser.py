"""
LALR(1) Parser  (Look-Ahead LR)
-------------------------------
Builds the canonical LR(1) collection, then MERGES states with identical LR(0)
cores (union of lookaheads).  Same size as SLR, nearly as powerful as CLR.
This is what YACC / Bison use.

Demo 1: S -> C C grammar  -> CLR has 10 states, LALR has 7.
Demo 2: pointer/assignment grammar -> SLR has a conflict, LALR does not.

Usage:  python lalr_parser.py
"""
import sys
from lr_core import run, build_lalr, build_clr, build_slr, Grammar

GRAMMAR_1 = """
S -> C C
C -> c C | d
"""

GRAMMAR_2 = """
S -> L = R | R
L -> * R | id
R -> L
"""

if __name__ == "__main__":
    tests1 = sys.argv[1:] or ["c d d", "c c d d", "c d"]
    run("LALR(1) PARSER - merging demo", GRAMMAR_1, build_lalr, tests1)
    n_clr = len(build_clr(Grammar(GRAMMAR_1))[0])
    print(f"\n>>> CLR states = {n_clr}, LALR states = 7 (merged by core)\n")

    n_slr, slr_conf = run("SLR(1) on pointer grammar (expected to FAIL)", GRAMMAR_2, build_slr, [])
    print(f"\n>>> SLR conflicts: {len(slr_conf)}\n")
    run("LALR(1) on pointer grammar (expected to SUCCEED)", GRAMMAR_2, build_lalr,
        ["id = * id", "* id = id", "id"])
