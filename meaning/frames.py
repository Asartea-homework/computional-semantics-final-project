from dataclasses import dataclass, field

@dataclass
class Entity:
    var: str                          # "x1"
    lemma: str                        # "bike"
    name: str | None = None           # "ann" for proper names
    det: str | None = None            # "a", "the", "no", "every"
    mods: list[str] = field(default_factory=list)   # ["red"]

@dataclass
class Event:
    var: str                          # "e1"
    lemma: str                        # "buy"
    args: dict[str, Entity]           # {"ARG0": ann, "ARG1": bike}
    negated: bool = False