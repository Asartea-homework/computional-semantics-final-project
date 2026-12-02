import penman
import spacy

nlp = spacy.load("en_core_web_sm")

# Map dependency labels to AMR roles
DEP_TO_AMR = {
    "nsubj": ":ARG0",
    "dobj": ":ARG1",
    "obj": ":ARG1",
    "dative": ":ARG4",
    "iobj": ":ARG4",
}

# PropBank frameset lookup for verbs
VERB_FRAMES = {
    "buy": "buy-01",
    "sell": "sell-01",
    "give": "give-01",
}

# Dependency labels that do not become AMR nodes
SKIP_DEPS = ["det", "punct", "neg", "aux"]


def sentence_to_amr(sentence):
    # Turn a sentence into rows: text lemma pos dep head
    doc = nlp(sentence)
    rows = []
    for token in doc:
        row = token.text + " " + token.lemma_ + " " + token.pos_ + " " + token.dep_ + " " + token.head.text
        rows.append(row)
    raw_deps = "\n".join(rows)
    return deps_to_amr(raw_deps)


def deps_to_amr(raw_deps):
    raw_deps = raw_deps.strip()

    # 1. Parse rows into token dicts
    tokens = []
    for i, line in enumerate(raw_deps.splitlines()):
        parts = line.split()
        if len(parts) != 5:
            continue
        text, lemma, pos, dep, head = parts
        tokens.append(
            {"id": i, "text": text, "lemma": lemma.lower(), "pos": pos, "dep": dep, "head": head}
        )

    triples = []
    root_var = None
    node_vars = {}
    negated = False

    # 2. Assign AMR variables to content words
    for tok in tokens:
        # remember negation before skipping the token
        if tok["dep"] == "neg":
            negated = True

        if tok["dep"] in SKIP_DEPS:
            continue

        var = "v" + str(tok["id"])
        node_vars[tok["text"]] = var

        if tok["dep"] == "ROOT":
            root_var = var
            concept = VERB_FRAMES.get(tok["lemma"], tok["lemma"] + "-01")
            triples.append((var, ":instance", concept))
        elif tok["pos"] == "PROPN":
            name_var = "n" + str(tok["id"])
            triples.append((var, ":instance", "person"))
            triples.append((var, ":name", name_var))
            triples.append((name_var, ":instance", "name"))
            triples.append((name_var, ":op1", '"' + tok["text"] + '"'))
        elif tok["lemma"] == "nobody":
            # "nobody" is a person with negative polarity
            triples.append((var, ":instance", "person"))
            triples.append((var, ":polarity", "-"))
        elif tok["dep"] == "amod":
            # adjective, for example red becomes red-02
            triples.append((var, ":instance", tok["lemma"] + "-02"))
        else:
            triples.append((var, ":instance", tok["lemma"]))

    # No root found, so we cannot build a graph
    if root_var is None:
        return None

    # polarity of the main verb
    if negated:
        triples.append((root_var, ":polarity", "-"))

    # 3. Connect child nodes to their heads with the mapped AMR roles
    for tok in tokens:
        if tok["dep"] == "ROOT" or tok["dep"] in SKIP_DEPS:
            continue
        child_var = node_vars.get(tok["text"])
        head_var = node_vars.get(tok["head"])
        if child_var is None or head_var is None:
            continue

        if tok["dep"] == "amod":
            # the bike is the thing that is red
            triples.append((head_var, ":ARG1-of", child_var))
        else:
            role = DEP_TO_AMR.get(tok["dep"])
            if role:
                triples.append((head_var, role, child_var))

    # 4. Serialize to PENMAN
    graph = penman.Graph(triples, top=root_var)
    return penman.encode(graph)