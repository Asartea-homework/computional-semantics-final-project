from prover.vampire import vampire
from parsing.dependancy_parser import parse_sentence, show_tree
from parsing.amr_parser import sentence_to_amr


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

        print("Dependency tree:\n")
        show_tree(sentence)

        print("\nAmr:\n")
        meaning = sentence_to_amr(sentence)
        
        if meaning is None:
            print("I don't understand")
            continue

        print(meaning)

        # show the internal representations
        print("Meaning:", meaning)

        if meaning in conversation:
            print("I already knew that")
        else:
            conversation.append(meaning)
        print("Conversation so far:", conversation)


if __name__ == "__main__":
    main()
