import spacy

nlp = spacy.load("en_core_web_sm")


def describe_noun(token):
    # find the determiner and the adjectives of the noun
    determiner = None
    adjectives = []
    for child in token.children:
        if child.dep_ == "det":
            determiner = child.text.lower()
        elif child.dep_ == "amod":
            adjectives.append(child.lemma_.lower())
    return {"word": token.lemma_.lower(), "det": determiner, "adjectives": adjectives}


def parse_sentence(sentence):
    doc = nlp(sentence)

    # find the main verb of the sentence
    root = None
    for token in doc:
        if token.dep_ == "ROOT":
            root = token

    # if no root found, don't parse this sentence
    if root is None:
        return None

    result = {"predicate": root.lemma_, "subject": None, "object": None, "negated": False}

    for child in root.children:
        if child.dep_ == "nsubj":
            result["subject"] = describe_noun(child)
        elif child.dep_ == "dobj":
            result["object"] = describe_noun(child)
        elif child.dep_ == "neg":
            result["negated"] = True
        elif child.dep_ == "attr" and root.lemma_ == "be":
            result["predicate"] = child.lemma_
        elif child.dep_ == "acomp" and root.lemma_ == "be":
            result["predicate"] = child.lemma_

    # a sentence without a subject is not supported
    if result["subject"] is None:
        return None

    return result


def show_tree(sentence):
    # prints the dependency tree, so the internal representation is visible
    doc = nlp(sentence)
    for token in doc:
        print(token.text, token.lemma_, token.pos_, token.dep_, token.head.text)