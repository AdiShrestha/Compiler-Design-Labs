from collections import deque


class Transition:
    def __init__(self, from_state, symbol, to_state):
        self.from_state = from_state
        self.symbol = symbol
        self.to_state = to_state


class NFA:
    def __init__(self):
        self.start = 0
        self.accept = 0
        self.transitions = []
        self.state_count = 0


class NFABuilder:
    def __init__(self):
        self.next_state = 0
        self.pattern = ""
        self.pos = 0

    def new_state(self):
        state = self.next_state
        self.next_state += 1
        return state

    def make_char(self, c):
        n = NFA()
        n.start = self.new_state()
        n.accept = self.new_state()
        n.transitions.append(Transition(n.start, c, n.accept))
        return n

    def make_concat(self, a, b):
        a.transitions.extend(b.transitions)
        a.transitions.append(Transition(a.accept, None, b.start))
        a.accept = b.accept
        return a

    def make_union(self, a, b):
        n = NFA()
        n.start = self.new_state()
        n.accept = self.new_state()

        n.transitions.extend(a.transitions)
        n.transitions.extend(b.transitions)

        n.transitions.append(Transition(n.start, None, a.start))
        n.transitions.append(Transition(n.start, None, b.start))
        n.transitions.append(Transition(a.accept, None, n.accept))
        n.transitions.append(Transition(b.accept, None, n.accept))

        return n

    def make_star(self, a):
        n = NFA()
        n.start = self.new_state()
        n.accept = self.new_state()

        n.transitions.extend(a.transitions)

        n.transitions.append(Transition(n.start, None, a.start))
        n.transitions.append(Transition(n.start, None, n.accept))
        n.transitions.append(Transition(a.accept, None, a.start))
        n.transitions.append(Transition(a.accept, None, n.accept))

        return n

    def make_plus(self, a):
        star = self.make_star(a)

        n = NFA()
        n.start = self.new_state()
        n.accept = star.accept

        n.transitions.extend(a.transitions)
        n.transitions.extend(star.transitions)

        n.transitions.append(Transition(n.start, None, a.start))
        n.transitions.append(Transition(a.accept, None, star.start))

        return n

    def make_question(self, a):
        n = NFA()

        n.start = self.new_state()
        n.accept = self.new_state()

        n.transitions.extend(a.transitions)

        n.transitions.append(Transition(n.start, None, a.start))
        n.transitions.append(Transition(n.start, None, n.accept))
        n.transitions.append(Transition(a.accept, None, n.accept))

        return n

    def parse_atom(self):
        if self.pos >= len(self.pattern):
            raise Exception("Unexpected end")

        if self.pattern[self.pos] == '(':
            self.pos += 1
            n = self.parse_expr()

            if self.pos >= len(self.pattern) or self.pattern[self.pos] != ')':
                raise Exception("Missing )")

            self.pos += 1
            return n

        if self.pattern[self.pos] == '\\' and self.pos + 1 < len(self.pattern):
            self.pos += 1
            c = self.pattern[self.pos]
            self.pos += 1
            return self.make_char(c)

        c = self.pattern[self.pos]
        self.pos += 1
        return self.make_char(c)

    def parse_factor(self):
        atom = self.parse_atom()

        if self.pos < len(self.pattern):
            if self.pattern[self.pos] == '*':
                self.pos += 1
                return self.make_star(atom)

            if self.pattern[self.pos] == '+':
                self.pos += 1
                return self.make_plus(atom)

            if self.pattern[self.pos] == '?':
                self.pos += 1
                return self.make_question(atom)

        return atom

    def parse_term(self):
        result = self.parse_factor()

        while (
            self.pos < len(self.pattern)
            and self.pattern[self.pos] != '|'
            and self.pattern[self.pos] != ')'
        ):
            result = self.make_concat(result, self.parse_factor())

        return result

    def parse_expr(self):
        result = self.parse_term()

        while self.pos < len(self.pattern) and self.pattern[self.pos] == '|':
            self.pos += 1
            result = self.make_union(result, self.parse_term())

        return result

    def build(self, regex):
        self.pattern = regex
        self.pos = 0
        self.next_state = 0

        nfa = self.parse_expr()
        nfa.state_count = self.next_state

        return nfa


class RegexEngine:
    def __init__(self):
        self.compiled = False
        self.nfa = None

    def compile(self, pattern):
        try:
            builder = NFABuilder()
            self.nfa = builder.build(pattern)
            self.compiled = True
            return True
        except:
            self.compiled = False
            return False

    def epsilon_closure(self, states):
        closure = set(states)
        queue = deque(states)

        while queue:
            current = queue.popleft()

            for t in self.nfa.transitions:
                if t.from_state == current and t.symbol is None:
                    if t.to_state not in closure:
                        closure.add(t.to_state)
                        queue.append(t.to_state)

        return closure

    def move(self, states, char):
        result = set()

        for t in self.nfa.transitions:
            if t.from_state in states and t.symbol == char:
                result.add(t.to_state)

        return result

    def match(self, text):
        if not self.compiled:
            return False

        current = self.epsilon_closure({self.nfa.start})

        for c in text:
            current = self.epsilon_closure(self.move(current, c))

            if not current:
                return False

        return self.nfa.accept in current