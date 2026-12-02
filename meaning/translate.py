from .formula import *
from .frames import Event

def frame_to_formula(ev: Event) -> Formula:
    e = Var(ev.var)
    atoms: list[Formula] = [Predicate(ev.lemma, [e])]
    bound: list[Var] = [e]
    universals: list[tuple[Var, Formula]] = []

    for role, ent in ev.args.items():
        if ent.name:                                  # proper name -> constant
            atoms.append(Predicate(role, [e, Const(ent.name)]))
            continue
        x = Var(ent.var)
        atoms.append(Predicate(role, [e, x]))
        restr = [Predicate(ent.lemma, [x])] + [Predicate(m, [x]) for m in ent.mods]

        if ent.det in ("every", "all"):               # goes outside, as restrictor
            universals.append((x, restr[0] if len(restr) == 1 else And(restr)))
        else:
            bound.append(x)
            atoms += restr

    body: Formula = Exists(bound, And(atoms))
    nobody = any(a.det == "no" for a in ev.args.values())
    if ev.negated or nobody:
        body = Not(body)

    for x, restr in reversed(universals):             # wrap, first universal outermost
        body = ForAll([x], Implies(restr, body))
    return body