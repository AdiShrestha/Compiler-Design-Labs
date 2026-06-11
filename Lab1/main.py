from lexer import Lexer


def main():
    filename = input("Enter source file name (.txt): ")

    try:
        lexer = Lexer(filename)
        tokens = lexer.tokenize()

        print(f"\nTotal tokens found: {len(tokens)}\n")
        Lexer.print_tokens(tokens)

    except Exception as e:
        print("Error:", e)


if __name__ == "__main__":
    main()