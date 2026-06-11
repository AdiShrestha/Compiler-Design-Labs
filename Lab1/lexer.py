from enum import Enum


class TokenType(Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    OPERATOR = "OPERATOR"
    PUNCTUATION = "PUNCTUATION"
    UNKNOWN = "UNKNOWN"


class Token:
    def __init__(self, lexeme, token_type):
        self.lexeme = lexeme
        self.type = token_type


class Lexer:
    KEYWORDS = {
        "int", "float", "double", "char", "bool", "void", "string",
        "if", "else", "while", "for", "do", "switch", "case", "break",
        "continue", "return", "class", "struct", "public", "private",
        "protected", "new", "delete", "true", "false", "nullptr",
        "const", "static"
    }

    def __init__(self, filename):
        with open(filename, "r") as file:
            self.source = file.read()

        self.pos = 0

    def current(self):
        if self.pos < len(self.source):
            return self.source[self.pos]
        return '\0'

    def peek(self, offset=1):
        p = self.pos + offset
        if p < len(self.source):
            return self.source[p]
        return '\0'

    def advance(self):
        if self.pos < len(self.source):
            self.pos += 1

    def skip_whitespace(self):
        while self.current().isspace():
            self.advance()

    def read_number(self):
        lexeme = ""
        has_dot = False

        while self.current().isdigit() or (self.current() == '.' and not has_dot):
            if self.current() == '.':
                has_dot = True

            lexeme += self.current()
            self.advance()

        return Token(lexeme, TokenType.NUMBER)

    def read_word(self):
        lexeme = ""

        while self.current().isalnum() or self.current() == '_':
            lexeme += self.current()
            self.advance()

        token_type = (
            TokenType.KEYWORD
            if lexeme in self.KEYWORDS
            else TokenType.IDENTIFIER
        )

        return Token(lexeme, token_type)

    def read_string(self):
        quote = self.current()
        lexeme = quote
        self.advance()

        while self.current() != quote and self.current() != '\0':
            lexeme += self.current()
            self.advance()

        if self.current() == quote:
            lexeme += self.current()
            self.advance()

        return Token(lexeme, TokenType.STRING)

    def read_operator(self):
        c = self.current()
        nx = self.peek()

        lexeme = c
        self.advance()

        two_char_ops = {
            "==", "!=", "<=", ">=",
            "&&", "||", "++", "--",
            "+=", "-=", "*=", "/="
        }

        if lexeme + nx in two_char_ops:
            lexeme += nx
            self.advance()

        return Token(lexeme, TokenType.OPERATOR)

    def read_punctuation(self):
        lexeme = self.current()
        self.advance()
        return Token(lexeme, TokenType.PUNCTUATION)

    def tokenize(self):
        tokens = []

        while self.pos < len(self.source):

            self.skip_whitespace()

            if self.pos >= len(self.source):
                break

            c = self.current()

            # Single line comment
            if c == '/' and self.peek() == '/':
                while self.current() not in ['\n', '\0']:
                    self.advance()
                continue

            # Multi line comment
            if c == '/' and self.peek() == '*':
                self.advance()
                self.advance()

                while self.pos < len(self.source):
                    if self.current() == '*' and self.peek() == '/':
                        self.advance()
                        self.advance()
                        break
                    self.advance()

                continue

            if c.isdigit():
                tokens.append(self.read_number())

            elif c.isalpha() or c == '_':
                tokens.append(self.read_word())

            elif c in ['"', "'"]:
                tokens.append(self.read_string())

            elif c in "+-*/=<>!&|%^":
                tokens.append(self.read_operator())

            elif c in "(){}[];,.:?#":
                tokens.append(self.read_punctuation())

            else:
                tokens.append(Token(c, TokenType.UNKNOWN))
                self.advance()

        return tokens

    @staticmethod
    def print_tokens(tokens):
        print(f"{'LEXEME':<25}{'TOKEN TYPE'}")
        print("-" * 45)

        for token in tokens:
            print(f"{token.lexeme:<25}{token.type.value}")