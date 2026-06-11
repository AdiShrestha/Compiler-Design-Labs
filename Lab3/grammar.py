class Grammar:
    def __init__(self):
        self.rules = {}

    def add_rule(self, non_terminal, productions):
        self.rules[non_terminal] = productions

    def remove_left_recursion(self):
        new_rules = {}

        for A in list(self.rules.keys()):
            alpha = []
            beta = []

            for prod in self.rules[A]:
                if prod.startswith(A):
                    alpha.append(prod[len(A):])
                else:
                    beta.append(prod)

            if alpha:
                A_new = A + "'"

                new_rules[A] = []
                new_rules[A_new] = []

                for b in beta:
                    new_rules[A].append(b + A_new)

                for a in alpha:
                    new_rules[A_new].append(a + A_new)

                new_rules[A_new].append("ε")
            else:
                new_rules[A] = self.rules[A]

        self.rules = new_rules

    def display(self):
        for nt, prods in self.rules.items():
            print(f"{nt} -> {' | '.join(prods)}")