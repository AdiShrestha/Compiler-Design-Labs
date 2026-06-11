from regularexp import RegexEngine


def main():
    engine = RegexEngine()

    print("=== Regular Expression Validator (No Library) ===")
    print()
    print("Supported operators: | * + ? ()")
    print()

    pattern = input("Enter regex pattern: ")

    if not engine.compile(pattern):
        print("Invalid pattern!")
        return

    while True:
        text = input("Enter input string to validate: ")

        if engine.match(text):
            print(f'VALID ("{text}" matches "{pattern}")')
        else:
            print(f'INVALID ("{text}" does not match "{pattern}")')

        again = input("Test another string? (y/n): ")

        if again.lower() != "y":
            break


if __name__ == "__main__":
    main()