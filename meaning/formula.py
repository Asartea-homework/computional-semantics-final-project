from dataclasses import dataclass

class Term: pass

@dataclass(frozen=True)
class Var(Term):
    name: str          # "E1", "X3"  (uppercase for TPTP)

@dataclass(frozen=True)
class Const(Term):
    name: str          # "ann", "bob" (lowercase for TPTP)

class Formula: pass

@dataclass
class Predicate(Formula):
    name: str
    arguments: list[Term]

@dataclass
class Not(Formula):
    inner: Formula

@dataclass
class And(Formula):
    parts: list[Formula]

@dataclass
class Exists(Formula):
    variables: list[Var]
    body: Formula

@dataclass
class ForAll(Formula):
    variables: list[Var]
    body: Formula

@dataclass
class Implies(Formula):
    left: Formula
    right: Formula