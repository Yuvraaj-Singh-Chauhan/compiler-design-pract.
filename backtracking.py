"""
Top-Down Parser with Backtracking
---------------------------------
Tries each production in order; if it fails, it backtracks and tries the next.
Implemented with generators: each parse function yields every possible end
position, so failures automatically "back up" to the previous choice point.

Grammar (single-character symbols):
    S -> c A d
    A -> a b | a

Note: does NOT work with left-recursive grammars (infinite recursion).
Usage:  python backtracking.py cad
"""
import sys

GRAMMAR = {
    "S": [["c", "A", "d"]],
    "A": [["a", "b"], ["a"]],
}
START = "S"


class BacktrackingParser:
    def __init__(self, grammar, start):
        self.g, self.start = grammar, start

    def parse_symbol(self, sym, pos, depth):
        ind = "  " * depth
        if sym not in self.g:                              # terminal
            if pos < len(self.s) and self.s[pos] == sym:
                print(f"{ind}match '{sym}' at {pos}")
                yield pos + 1
            else:
                found = self.s[pos] if pos < len(self.s) else "end"
                print(f"{ind}FAIL: expected '{sym}', found '{found}' at {pos}")
            return
        for prod in self.g[sym]:
            print(f"{ind}try  {sym} -> {' '.join(prod) or 'ε'}")
            yield from self.parse_seq(prod, 0, pos, depth + 1)
            print(f"{ind}BACKTRACK: {sym} -> {' '.join(prod) or 'ε'} did not lead to a parse")

    def parse_seq(self, prod, i, pos, depth):
        if i == len(prod):
            yield pos
            return
        for p in self.parse_symbol(prod[i], pos, depth):
            yield from self.parse_seq(prod, i + 1, p, depth)

    def parse(self, s):
        self.s = s
        for end in self.parse_symbol(self.start, 0, 0):
            if end == len(s):
                return True
            print(f"consumed {end}/{len(s)} symbols only -> backtrack")
        return False


if __name__ == "__main__":
    for text in (sys.argv[1:] or ["cad", "cabd", "cabbd"]):
        print(f"\n=== Parsing: {text} ===")
        ok = BacktrackingParser(GRAMMAR, START).parse(text)
        print("RESULT:", "ACCEPTED" if ok else "REJECTED")
