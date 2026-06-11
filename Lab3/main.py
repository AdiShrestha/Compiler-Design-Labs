from grammar import Grammar


def main():
    g = Grammar()

    n = int(input("Number of productions: "))

    for _ in range(n):
        lhs = input("Non-terminal: ")
        rhs = input("Productions (space separated): ").split()
        g.add_rule(lhs, rhs)

    print("\nOriginal Grammar:")
    g.display()

    g.remove_left_recursion()

    print("\nAfter removing left recursion:")
    g.display()


if __name__ == "__main__":
    main()