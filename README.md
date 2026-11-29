# Compiler Design – Parsing Techniques

Python implementations of the classic parsing techniques taught in Compiler Design.
Every program prints a step-by-step trace (stack / input / action) so it is easy to
copy into lab records or exams.

## Requirements
Python 3.8+ (no external libraries).

## Files

| File | Technique | Type | Grammar class |
|------|-----------|------|---------------|
| `recursive_descent.py` | Recursive Descent | Top-down | LL(1), no left recursion |
| `predictive_ll1.py` | Predictive (table-driven LL(1)) | Top-down | LL(1) – prints FIRST, FOLLOW, table |
| `backtracking.py` | Top-down with Backtracking | Top-down | Any non-left-recursive CFG |
| `shift_reduce.py` | Shift-Reduce | Bottom-up | Ambiguous expr. grammar + precedence |
| `operator_precedence.py` | Operator Precedence | Bottom-up | Operator grammars |
| `slr_parser.py` | SLR(1) | Bottom-up (LR) | Uses LR(0) items + FOLLOW |
| `clr_parser.py` | CLR(1) / Canonical LR | Bottom-up (LR) | Uses LR(1) items |
| `lalr_parser.py` | LALR(1) | Bottom-up (LR) | CLR states merged by core |
| `lr_core.py` | Shared engine (grammar, FIRST/FOLLOW, closure, goto, table, driver) | – | – |
| `main.py` | Menu to run any demo | – | – |

## Run

```bash
python recursive_descent.py "id+id*id"
python predictive_ll1.py "(id+id)*id"
python backtracking.py cad
python shift_reduce.py "id+id*id"
python operator_precedence.py "id+id*id"
python slr_parser.py "id + id * id"      # LR parsers: tokens separated by spaces
python clr_parser.py "c d d"
python lalr_parser.py
python main.py                           # interactive menu
```

## Use your own grammar
* **LL(1) / Backtracking:** edit the `GRAMMAR` dictionary at the top of the file.
* **SLR / CLR / LALR:** edit the `GRAMMAR` string (`A -> B c | d`, symbols separated
  by spaces, `ε` for empty). The first rule's left side is the start symbol.
  Conflicts are reported automatically if the grammar is not of that class.

## Power comparison
`LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1)`

| | SLR | LALR | CLR |
|---|---|---|---|
| Items | LR(0) | LR(1), merged | LR(1) |
| States | Few | Same as SLR | Most |
| Lookahead for reduce | FOLLOW(A) | Merged lookaheads | Exact lookahead |
| Used by | Teaching | YACC / Bison | Theory, small grammars |

`lalr_parser.py` demonstrates the difference: the grammar `S -> L = R | R`,
`L -> * R | id`, `R -> L` has a shift/reduce conflict in SLR but not in LALR, and
`S -> C C` gives 10 CLR states but only 7 LALR states.

## License
MIT
