from prover.vampire import vampire
from parsing.dependancy_parser import parse_sentence, show_tree


def test_vampire():
    new_info = "~animal(fido)."
    background_info = """
    fof(rule, axiom, ! [X]: (dog(X) => animal(X))).
    fof(fido, axiom, dog(fido)).
    """

    vampire_result = vampire(background_info, new_info)
    print("Vampire result:", vampire_result)


def main():
    conversation = []

    while True:
        sentence = input("> ")
        if sentence == "quit":
            break

        meaning = parse_sentence(sentence)
        show_tree(sentence)
        
        if meaning is None:
            print("I don't understand")
            continue

        # show the internal representations
        print("Meaning:", meaning)

        if meaning in conversation:
            print("I already knew that")
        else:
            conversation.append(meaning)
        print("Conversation so far:", conversation)


if __name__ == "__main__":
    main()
