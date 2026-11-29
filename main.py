from prover.vampire import vampire


def main():
    new_info = "~animal(fido)."
    background_info = """
    fof(rule, axiom, ! [X]: (dog(X) => animal(X))).
    fof(fido, axiom, dog(fido)).
    """

    vampire_result = vampire(background_info, new_info)
    print("Vampire result:", vampire_result)


if __name__ == "__main__":
    main()
