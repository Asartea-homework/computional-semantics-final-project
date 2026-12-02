from .formula import *

def fol_to_str(f) -> str:
    match f:
        case Var(n) | Const(n):  return n
        case Predicate(n, a):    return f"{n}({', '.join(map(fol_to_str, a))})"
        case Not(i):             return f"¬{fol_to_str(i)}"
        case And(ps):            return "(" + " ∧ ".join(map(fol_to_str, ps)) + ")"
        case Exists(vs, b):      return "∃" + "∃".join(map(fol_to_str, vs)) + " " + fol_to_str(b)
        case ForAll(vs, b):      return "∀" + "∀".join(map(fol_to_str, vs)) + " " + fol_to_str(b)
        case Implies(l, r):      return f"({fol_to_str(l)} → {fol_to_str(r)})"