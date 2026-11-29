"""
Recursive Descent Parser
------------------------
One function per non-terminal. Left recursion is removed from the grammar:

    E  -> T E'
    E' -> + T E' | ε
    T  -> F T'
    T' -> * F T' | ε
    F  -> ( E ) | id

Usage:  python recursive_descent.py "id+id*id"
"""
import re
import sys


class RecursiveDescentParser:
    def __init__(self, text):
        self.tokens = re.findall(r"id|[+*()]|\S", text) + ["$"]
        self.pos = 0
        self.depth = 0

    def peek(self):
        return self.tokens[self.pos]

    def log(self, msg):
        print("  " * self.depth + msg)

    def match(self, expected):
        if self.peek() == expected:
            self.log(f"match '{expected}'")
            self.pos += 1
        else:
            raise SyntaxError(
                f"expected '{expected}' but found '{self.peek()}' (token #{self.pos})")

    # E -> T E'
    def E(self):
        self.log("E -> T E'")
        self.depth += 1
        self.T()
        self.Eprime()
        self.depth -= 1

    # E' -> + T E' | ε
    def Eprime(self):
        if self.peek() == "+":
            self.log("E' -> + T E'")
            self.depth += 1
            self.match("+")
            self.T()
            self.Eprime()
            self.depth -= 1
        else:
            self.log("E' -> ε")

    # T -> F T'
    def T(self):
        self.log("T -> F T'")
        self.depth += 1
        self.F()
        self.Tprime()
        self.depth -= 1

    # T' -> * F T' | ε
    def Tprime(self):
        if self.peek() == "*":
            self.log("T' -> * F T'")
            self.depth += 1
            self.match("*")
            self.F()
            self.Tprime()
            self.depth -= 1
        else:
            self.log("T' -> ε")

    # F -> ( E ) | id
    def F(self):
        if self.peek() == "(":
            self.log("F -> ( E )")
            self.depth += 1
            self.match("(")
            self.E()
            self.match(")")
            self.depth -= 1
        elif self.peek() == "id":
            self.log("F -> id")
            self.depth += 1
            self.match("id")
            self.depth -= 1
        else:
            raise SyntaxError(f"unexpected '{self.peek()}' (token #{self.pos})")

    def parse(self):
        self.E()
        if self.peek() != "$":
            raise SyntaxError(f"unexpected '{self.peek()}' after complete expression")
        return True


if __name__ == "__main__":
    inputs = sys.argv[1:] or ["id+id*id", "(id+id)*id", "id+*id"]
    for text in inputs:
        print(f"\n=== Parsing: {text} ===")
        try:
            RecursiveDescentParser(text).parse()
            print("RESULT: ACCEPTED")
        except SyntaxError as e:
            print(f"RESULT: REJECTED -> {e}")
