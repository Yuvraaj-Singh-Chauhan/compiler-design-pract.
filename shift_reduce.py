"""
Shift-Reduce Parser
-------------------
Bottom-up parser using a stack.  Grammar (ambiguous, resolved with precedence):

    E -> E + E | E * E | ( E ) | id

  * shift  : push next input token
  * reduce : replace a handle on top of the stack with its left-hand side
Conflicts (shift vs reduce) on E op E are resolved with operator precedence
and left associativity.

Usage:  python shift_reduce.py "id+id*id"
"""
import re
import sys

PREC = {"+": 1, "*": 2}
VALID = {"id", "+", "*", "(", ")"}


def shift_reduce(text):
    tokens = re.findall(r"id|[+*()]|\S", text) + ["$"]
    stack, i = [], 0
    print(f"{'STACK':<26}{'INPUT':<26}ACTION")
    print(f"{' '.join(stack):<26}{' '.join(tokens):<26}start")

    def show(action):
        print(f"{' '.join(stack):<26}{' '.join(tokens[i:]):<26}{action}")

    while True:
        la = tokens[i]
        if stack and stack[-1] == "id":
            stack[-1] = "E"
            show("reduce E -> id")
            continue
        if stack[-3:] == ["(", "E", ")"]:
            stack[-3:] = ["E"]
            show("reduce E -> ( E )")
            continue
        if len(stack) >= 3 and stack[-1] == "E" and stack[-2] in PREC and stack[-3] == "E":
            op = stack[-2]
            if not (la in PREC and PREC[la] > PREC[op]):   # else: shift (higher precedence)
                stack[-3:] = ["E"]
                show(f"reduce E -> E {op} E")
                continue
        if la == "$":
            break
        if la not in VALID:
            show(f"ERROR: invalid token '{la}'")
            return False
        stack.append(la)
        i += 1
        show(f"shift {la}")
    ok = stack == ["E"]
    show("ACCEPT" if ok else "ERROR: cannot reduce to start symbol")
    return ok


if __name__ == "__main__":
    for text in (sys.argv[1:] or ["id+id*id", "(id+id)*id", "id+*id"]):
        print(f"\n=== Parsing: {text} ===")
        print("RESULT:", "ACCEPTED" if shift_reduce(text) else "REJECTED")
