"""
Shared engine for the LR family: SLR(1), CLR(1) (canonical LR) and LALR(1).

  * Grammar      : parses text such as  "E -> E + T | T"  (symbols separated by spaces,
                   ε written as 'ε'), augments it and computes FIRST / FOLLOW.
  * LR(0) items  : (prod_index, dot)            -> used by SLR
  * LR(1) items  : (prod_index, dot, lookahead) -> used by CLR and LALR
  * build_*      : returns (states, transitions, action, goto, conflicts)
  * parse_input  : table-driven LR parser driver that prints every step
"""
EPS = "ε"


class Grammar:
    def __init__(self, text):
        self.prods = []
        self.start = None
        for line in text.strip().splitlines():
            if not line.strip():
                continue
            lhs, rhs = line.split("->")
            lhs = lhs.strip()
            self.start = self.start or lhs
            for alt in rhs.split("|"):
                syms = alt.split()
                self.prods.append((lhs, () if syms in ([EPS], ["eps"], []) else tuple(syms)))
        self.nonterminals = {l for l, _ in self.prods}
        self.terminals = {s for _, r in self.prods for s in r if s not in self.nonterminals}
        self.aug = self.start + "'"
        self.prods.insert(0, (self.aug, (self.start,)))      # production 0: S' -> S
        self.nonterminals.add(self.aug)
        self._first_follow()

    def prod_str(self, pi):
        l, r = self.prods[pi]
        return f"{l} -> {' '.join(r) or EPS}"

    def first_of_seq(self, seq):
        res = set()
        for s in seq:
            if s not in self.nonterminals:
                res.add(s)
                return res, False
            res |= self.first[s]
            if s not in self.nullable:
                return res, False
        return res, True

    def _first_follow(self):
        self.nullable = set()
        self.first = {n: set() for n in self.nonterminals}
        changed = True
        while changed:
            changed = False
            for l, r in self.prods:
                if all(s in self.nullable for s in r) and l not in self.nullable:
                    self.nullable.add(l)
                    changed = True
                f, _ = self.first_of_seq(r)
                if not f <= self.first[l]:
                    self.first[l] |= f
                    changed = True
        self.follow = {n: set() for n in self.nonterminals}
        self.follow[self.aug].add("$")
        changed = True
        while changed:
            changed = False
            for l, r in self.prods:
                for i, s in enumerate(r):
                    if s in self.nonterminals:
                        f, nullable = self.first_of_seq(r[i + 1:])
                        add = set(f) | (self.follow[l] if nullable else set())
                        if not add <= self.follow[s]:
                            self.follow[s] |= add
                            changed = True


# ---------------------------------------------------------------- LR(0) items
def closure0(g, items):
    items, work = set(items), list(items)
    while work:
        pi, dot = work.pop()
        rhs = g.prods[pi][1]
        if dot < len(rhs) and rhs[dot] in g.nonterminals:
            for j, (l, _) in enumerate(g.prods):
                if l == rhs[dot] and (j, 0) not in items:
                    items.add((j, 0))
                    work.append((j, 0))
    return frozenset(items)


def goto0(g, items, X):
    moved = {(pi, d + 1) for pi, d in items
             if d < len(g.prods[pi][1]) and g.prods[pi][1][d] == X}
    return closure0(g, moved) if moved else frozenset()


# ---------------------------------------------------------------- LR(1) items
def closure1(g, items):
    items, work = set(items), list(items)
    while work:
        pi, dot, la = work.pop()
        rhs = g.prods[pi][1]
        if dot < len(rhs) and rhs[dot] in g.nonterminals:
            f, _ = g.first_of_seq(rhs[dot + 1:] + (la,))
            for j, (l, _) in enumerate(g.prods):
                if l == rhs[dot]:
                    for b in f:
                        if (j, 0, b) not in items:
                            items.add((j, 0, b))
                            work.append((j, 0, b))
    return frozenset(items)


def goto1(g, items, X):
    moved = {(pi, d + 1, la) for pi, d, la in items
             if d < len(g.prods[pi][1]) and g.prods[pi][1][d] == X}
    return closure1(g, moved) if moved else frozenset()


# ------------------------------------------------------ automaton / tables
def build_automaton(g, start, goto):
    states, index, trans = [start], {start: 0}, {}
    i = 0
    while i < len(states):
        st = states[i]
        symbols = {g.prods[it[0]][1][it[1]] for it in st if it[1] < len(g.prods[it[0]][1])}
        for X in sorted(symbols):
            nxt = goto(st, X)
            if nxt not in index:
                index[nxt] = len(states)
                states.append(nxt)
            trans[(i, X)] = index[nxt]
        i += 1
    return states, trans


def build_table(g, states, trans, reduce_lookaheads):
    action, goto, conflicts = {}, {}, []
    for i, st in enumerate(states):
        act = {}

        def put(t, val):
            if t in act and act[t] != val:
                conflicts.append((i, t, act[t], val))
            else:
                act[t] = val

        for it in sorted(st):
            pi, dot = it[0], it[1]
            rhs = g.prods[pi][1]
            if dot < len(rhs):
                if rhs[dot] not in g.nonterminals:
                    put(rhs[dot], ("s", trans[(i, rhs[dot])]))
            elif pi == 0:
                put("$", ("acc",))
            else:
                for t in sorted(reduce_lookaheads(it)):
                    put(t, ("r", pi))
        action[i] = act
        goto[i] = {X: j for (s, X), j in trans.items() if s == i and X in g.nonterminals}
    return action, goto, conflicts


def build_slr(g):
    states, trans = build_automaton(g, closure0(g, {(0, 0)}), lambda s, X: goto0(g, s, X))
    tbl = build_table(g, states, trans, lambda it: g.follow[g.prods[it[0]][0]])
    return (states, trans) + tbl


def build_clr(g):
    states, trans = build_automaton(g, closure1(g, {(0, 0, "$")}), lambda s, X: goto1(g, s, X))
    tbl = build_table(g, states, trans, lambda it: {it[2]})
    return (states, trans) + tbl


def build_lalr(g):
    """Build canonical LR(1), then merge states that share the same LR(0) core."""
    c_states, c_trans, _, _, _ = build_clr(g)
    core = lambda st: frozenset((pi, d) for pi, d, _ in st)
    new_index, merged, mapping = {}, [], {}
    for i, st in enumerate(c_states):
        c = core(st)
        if c not in new_index:
            new_index[c] = len(merged)
            merged.append(set())
        merged[new_index[c]] |= st
        mapping[i] = new_index[c]
    states = [frozenset(s) for s in merged]
    trans = {(mapping[s], X): mapping[j] for (s, X), j in c_trans.items()}
    tbl = build_table(g, states, trans, lambda it: {it[2]})
    return (states, trans) + tbl


# ------------------------------------------------------------------ printing
def item_str(g, it):
    pi, dot = it[0], it[1]
    l, r = g.prods[pi]
    body = list(r)
    body.insert(dot, "•")
    s = f"{l} -> {' '.join(body)}"
    return s


def print_states(g, states):
    for i, st in enumerate(states):
        print(f"I{i}:")
        if len(next(iter(st))) == 3:                      # group LR(1) lookaheads
            grouped = {}
            for pi, d, la in sorted(st):
                grouped.setdefault((pi, d), []).append(la)
            for (pi, d), las in grouped.items():
                print(f"    {item_str(g, (pi, d))}, [{'/'.join(sorted(las))}]")
        else:
            for it in sorted(st):
                print(f"    {item_str(g, it)}")


def print_table(g, action, goto):
    terms = sorted(g.terminals) + ["$"]
    nts = sorted(n for n in g.nonterminals if n != g.aug)
    print(f"{'state':<7}" + "".join(f"{t:<7}" for t in terms) + "| " + "".join(f"{n:<6}" for n in nts))
    for i in sorted(action):
        cells = ""
        for t in terms:
            a = action[i].get(t)
            cells += f"{'' if a is None else ('acc' if a[0] == 'acc' else a[0] + str(a[1])):<7}"
        gts = "".join(f"{str(goto[i].get(n, '')):<6}" for n in nts)
        print(f"{i:<7}{cells}| {gts}")


def parse_input(g, action, goto, text):
    tokens = text.split() + ["$"]
    stack, syms, i = [0], [], 0
    print(f"{'STACK':<28}{'SYMBOLS':<20}{'INPUT':<22}ACTION")
    while True:
        s, a = stack[-1], tokens[i]
        act = action[s].get(a)
        row = f"{' '.join(map(str, stack)):<28}{' '.join(syms):<20}{' '.join(tokens[i:]):<22}"
        if act is None:
            print(row + f"ERROR (no action for state {s}, '{a}')")
            return False
        if act[0] == "s":
            print(row + f"shift {act[1]}")
            stack.append(act[1])
            syms.append(a)
            i += 1
        elif act[0] == "r":
            print(row + f"reduce {g.prod_str(act[1])}")
            lhs, rhs = g.prods[act[1]]
            if rhs:
                del stack[-len(rhs):]
                del syms[-len(rhs):]
            syms.append(lhs)
            stack.append(goto[stack[-1]][lhs])
        else:
            print(row + "ACCEPT")
            return True


def run(title, grammar_text, builder, tests):
    g = Grammar(grammar_text)
    print("=" * 70)
    print(title)
    print("=" * 70)
    print("Augmented grammar:")
    for i in range(len(g.prods)):
        print(f"  ({i}) {g.prod_str(i)}")
    print("\nFOLLOW sets:", {n: sorted(f) for n, f in g.follow.items() if n != g.aug})
    states, trans, action, goto, conflicts = builder(g)
    print(f"\nNumber of states: {len(states)}\n")
    print_states(g, states)
    print("\nParsing table:")
    print_table(g, action, goto)
    if conflicts:
        print("\nCONFLICTS FOUND (grammar is not of this class):")
        for st, t, a, b in conflicts:
            print(f"  state {st}, symbol '{t}': {a} vs {b}")
    else:
        print("\nNo conflicts: grammar is of this class.")
    for text in tests:
        print(f"\n--- Parsing: {text} ---")
        if conflicts:
            print("Skipped (conflicting table).")
            continue
        print("RESULT:", "ACCEPTED" if parse_input(g, action, goto, text) else "REJECTED")
    return len(states), conflicts
