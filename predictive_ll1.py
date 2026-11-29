"""
Predictive (Non-recursive LL(1)) Parser
---------------------------------------
Computes FIRST, FOLLOW, builds the LL(1) parsing table and parses using an
explicit stack.  Edit GRAMMAR / START to try your own (non-left-recursive) grammar.
ε is written as 'ε'.

Usage:  python predictive_ll1.py "id+id*id"
"""
import re
import sys

EPS = "ε"
GRAMMAR = {
    "E":  [["T", "E'"]],
    "E'": [["+", "T", "E'"], [EPS]],
    "T":  [["F", "T'"]],
    "T'": [["*", "F", "T'"], [EPS]],
    "F":  [["(", "E", ")"], ["id"]],
}
START = "E"


def first_of_seq(seq, first, g):
    res = set()
    for X in seq:
        if X == EPS:
            break
        if X not in g:               # terminal
            res.add(X)
            return res
        res |= first[X] - {EPS}
        if EPS not in first[X]:
            return res
    res.add(EPS)
    return res


def compute_first(g):
    first = {A: set() for A in g}
    changed = True
    while changed:
        changed = False
        for A, prods in g.items():
            for p in prods:
                f = first_of_seq(p, first, g)
                if not f <= first[A]:
                    first[A] |= f
                    changed = True
    return first


def compute_follow(g, first, start):
    follow = {A: set() for A in g}
    follow[start].add("$")
    changed = True
    while changed:
        changed = False
        for A, prods in g.items():
            for p in prods:
                for i, B in enumerate(p):
                    if B not in g:
                        continue
                    f = first_of_seq(p[i + 1:], first, g)
                    add = f - {EPS}
                    if EPS in f:
                        add |= follow[A]
                    if not add <= follow[B]:
                        follow[B] |= add
                        changed = True
    return follow


def build_table(g, first, follow):
    table = {A: {} for A in g}
    is_ll1 = True
    for A, prods in g.items():
        for p in prods:
            f = first_of_seq(p, first, g)
            targets = f - {EPS}
            if EPS in f:
                targets |= follow[A]
            for t in targets:
                if t in table[A] and table[A][t] != p:
                    print(f"!! Conflict at M[{A},{t}] -> grammar is NOT LL(1)")
                    is_ll1 = False
                table[A][t] = p
    return table, is_ll1


def show_sets(name, sets):
    print(name)
    for A, s in sets.items():
        print(f"  {A:<4}= {{ {', '.join(sorted(s))} }}")


def show_table(g, table):
    terms = sorted({t for row in table.values() for t in row})
    print("\nLL(1) Parsing Table")
    print(f"{'':<6}" + "".join(f"{t:<16}" for t in terms))
    for A in g:
        row = ""
        for t in terms:
            p = table[A].get(t)
            row += f"{(A + '->' + ''.join(p)) if p else '':<16}"
        print(f"{A:<6}{row}")


def parse(text, g, table, start):
    tokens = re.findall(r"id|[+*()]|\S", text) + ["$"]
    stack = ["$", start]
    i = 0
    print(f"\n{'STACK':<28}{'INPUT':<24}ACTION")
    while True:
        top, a = stack[-1], tokens[i]
        row = f"{' '.join(stack):<28}{' '.join(tokens[i:]):<24}"
        if top == "$" and a == "$":
            print(row + "ACCEPT")
            return True
        if top not in g:                         # terminal
            if top == a:
                print(row + f"match {a}")
                stack.pop()
                i += 1
                continue
            print(row + f"ERROR: expected {top}")
            return False
        p = table[top].get(a)
        if p is None:
            print(row + f"ERROR: no entry M[{top},{a}]")
            return False
        print(row + f"{top} -> {' '.join(p)}")
        stack.pop()
        if p != [EPS]:
            stack.extend(reversed(p))


if __name__ == "__main__":
    first = compute_first(GRAMMAR)
    follow = compute_follow(GRAMMAR, first, START)
    show_sets("FIRST", first)
    show_sets("FOLLOW", follow)
    table, ok = build_table(GRAMMAR, first, follow)
    show_table(GRAMMAR, table)
    for text in (sys.argv[1:] or ["id+id*id", "id+*id"]):
        print(f"\n=== Parsing: {text} ===")
        print("RESULT:", "ACCEPTED" if parse(text, GRAMMAR, table, START) else "REJECTED")
