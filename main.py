"""Menu to run any parser demo.   Usage: python main.py"""
import runpy

MENU = {
    "1": ("Recursive Descent", "recursive_descent.py"),
    "2": ("Predictive LL(1)", "predictive_ll1.py"),
    "3": ("Backtracking", "backtracking.py"),
    "4": ("Shift-Reduce", "shift_reduce.py"),
    "5": ("Operator Precedence", "operator_precedence.py"),
    "6": ("SLR(1)", "slr_parser.py"),
    "7": ("CLR(1)", "clr_parser.py"),
    "8": ("LALR(1)", "lalr_parser.py"),
}

while True:
    print("\n==== Compiler Design: Parsing Techniques ====")
    for k, (name, _) in MENU.items():
        print(f" {k}. {name}")
    print(" 0. Exit")
    c = input("Choose: ").strip()
    if c == "0":
        break
    if c in MENU:
        runpy.run_path(MENU[c][1], run_name="__main__")
    else:
        print("Invalid choice")
