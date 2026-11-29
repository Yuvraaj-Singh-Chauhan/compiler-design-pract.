"""
Operator Precedence Parser
--------------------------
Bottom-up parser for operator grammars (no ε-productions, no two adjacent
non-terminals on any RHS).  Uses a table of precedence relations between terminals:

    <  : stack-top yields precedence to input  (shift)
    =  : equal precedence                      (shift)
    >  : stack-top takes precedence over input (reduce the handle)

Grammar:   E -> E + E | E * E | ( E ) | id

Usage:  python operator_precedence.py "id+id*id"
"""
import re
import sys

TERMS = ["id", "+", "*", "(", ")", "$"]
#            id   +    *    (    )    $
ROWS = {
    "id": [None, ">", ">", None, ">", ">"],
    "+":  ["<",  ">", "<", "<",  ">", ">"],
    "*":  ["<",  ">", ">", "<",  ">", ">"],
    "(":  ["<",  "<", "<", "<",  "=", None],
    ")":  [None, ">", ">", None, ">", ">"],
    "$":  ["<",  "<", "<", "<",  None, "ACC"],
}
TABLE = {a: dict(zip(TERMS, row)) for a, row in ROWS.items()}


def print_table():
    print("Operator Precedence Table (row = stack top, col = input)")
    print(f"{'':<5}" + "".join(f"{t:<5}" for t in TERMS))
    for a in TERMS:
        print(f"{a:<5}" + "".join(f"{(TABLE[a][b] or '-'):<5}" for b in TERMS))


def top_terminal(stack):
    for s in reversed(stack):
        if s != "E":
            return s


def reduce_handle(handle):
    if handle == ["id"]:
        return "E -> id"
    if len(handle) == 3 and handle[0] == "E" and handle[1] in ("+", "*") and handle[2] == "E":
        return f"E -> E {handle[1]} E"
    if handle == ["(", "E", ")"]:
        return "E -> ( E )"
    return None


def parse(text):
    tokens = re.findall(r"id|[+*()]|\S", text) + ["$"]
    stack, i = ["$"], 0
    print(f"\n{'STACK':<22}{'INPUT':<24}{'REL':<5}ACTION")
    while True:
        a, b = top_terminal(stack), tokens[i]
        if b not in TERMS:
            print(f"ERROR: invalid token '{b}'")
            return False
        rel = TABLE[a][b]
        row = f"{' '.join(stack):<22}{' '.join(tokens[i:]):<24}{(rel or '-'):<5}"
        if rel == "ACC":
            print(row + "ACCEPT")
            return stack == ["$", "E"]
        if rel is None:
            print(row + f"ERROR: no relation between '{a}' and '{b}'")
            return False
        if rel in ("<", "="):
            print(row + f"shift {b}")
            stack.append(b)
            i += 1
        else:  # '>' : find handle
            handle = []
            while True:
                sym = stack.pop()
                handle.insert(0, sym)
                if sym != "E" and sym != "$" and TABLE[top_terminal(stack)][sym] == "<":
                    break
                if sym == "$":
                    print(row + "ERROR: handle not found")
                    return False
            if stack and stack[-1] == "E":
                handle.insert(0, stack.pop())
            rule = reduce_handle(handle)
            if rule is None:
                print(row + f"ERROR: invalid handle {' '.join(handle)}")
                return False
            stack.append("E")
            print(row + f"reduce {rule}")


if __name__ == "__main__":
    print_table()
    for text in (sys.argv[1:] or ["id+id*id", "(id+id)*id", "id id"]):
        print(f"\n=== Parsing: {text} ===")
        print("RESULT:", "ACCEPTED" if parse(text) else "REJECTED")
