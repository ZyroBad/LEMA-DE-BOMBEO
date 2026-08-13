from stack import Stack


EPSILON = "ε"
CONCAT = "CONCAT"
BINARY_OPERATORS = {"|", CONCAT}
UNARY_OPERATORS = {"*", "+", "?"}
PRECEDENCE = {
    "|": 1,
    CONCAT: 2,
    "*": 3,
    "+": 3,
    "?": 3,
}


class RegexError(ValueError):
    pass


def tokenize(expression):
    tokens = []
    index = 0

    while index < len(expression):
        symbol = expression[index]

        if symbol.isspace():
            index += 1
            continue

        if symbol == "\\":
            if index + 1 >= len(expression):
                raise RegexError("La expresion termina con un escape incompleto.")
            tokens.append(expression[index:index + 2])
            index += 2
            continue

        if symbol == "[":
            end_index = expression.find("]", index + 1)
            if end_index == -1:
                raise RegexError("Clase de caracteres sin cierre ']'.")
            tokens.append(expression[index:end_index + 1])
            index = end_index + 1
            continue

        tokens.append(symbol)
        index += 1

    return tokens


def is_operand(token):
    return token not in BINARY_OPERATORS and token not in UNARY_OPERATORS and token not in {"(", ")"}


def needs_concatenation(left_token, right_token):
    left_can_end = is_operand(left_token) or left_token == ")" or left_token in UNARY_OPERATORS
    right_can_start = is_operand(right_token) or right_token == "("
    return left_can_end and right_can_start


def add_explicit_concatenation(tokens):
    result = []

    for index, token in enumerate(tokens):
        if index > 0 and needs_concatenation(tokens[index - 1], token):
            result.append(CONCAT)
        result.append(token)

    return result


def validate_tokens(tokens):
    expecting_operand = True
    previous_token = None

    for token in tokens:
        if is_operand(token):
            expecting_operand = False
        elif token == "(":
            expecting_operand = True
        elif token == ")":
            if expecting_operand:
                raise RegexError("Se encontro ')' sin una expresion valida antes.")
            expecting_operand = False
        elif token in UNARY_OPERATORS:
            if expecting_operand or previous_token in BINARY_OPERATORS or previous_token == "(":
                raise RegexError(f"El operador '{token}' no tiene operando previo.")
            expecting_operand = False
        elif token in BINARY_OPERATORS:
            if expecting_operand:
                raise RegexError(f"El operador '{token}' no tiene operando izquierdo.")
            expecting_operand = True

        previous_token = token

    if expecting_operand and tokens:
        raise RegexError("La expresion termina con un operador incompleto.")


def infix_to_postfix(expression):
    raw_tokens = tokenize(expression)
    tokens = add_explicit_concatenation(raw_tokens)
    validate_tokens(tokens)

    output = []
    operators = Stack()
    steps = []

    for token in tokens:
        stack_before = operators.to_list()
        output_before = output.copy()

        if is_operand(token):
            output.append(token)
            action = f"Se envia '{token}' a la salida."
        elif token == "(":
            operators.push(token)
            action = "Se inserta '(' en la pila."
        elif token == ")":
            while not operators.is_empty() and operators.peek() != "(":
                output.append(operators.pop())

            if operators.is_empty():
                raise RegexError("Parentesis de cierre sin apertura.")

            operators.pop()
            action = "Se desapilan operadores hasta encontrar '('."
        elif token in UNARY_OPERATORS:
            output.append(token)
            action = f"Se envia operador postfix '{token}' a la salida."
        elif token in BINARY_OPERATORS:
            while (
                not operators.is_empty()
                and operators.peek() != "("
                and PRECEDENCE[operators.peek()] >= PRECEDENCE[token]
            ):
                output.append(operators.pop())

            operators.push(token)
            action = f"Se procesa '{token}' segun precedencia."

        steps.append(
            {
                "token": token,
                "stack_before": stack_before,
                "output_before": output_before,
                "action": action,
                "stack_after": operators.to_list(),
                "output_after": output.copy(),
            }
        )

    while not operators.is_empty():
        operator = operators.pop()
        if operator == "(":
            raise RegexError("Parentesis de apertura sin cierre.")

        output_before = output.copy()
        output.append(operator)
        steps.append(
            {
                "token": operator,
                "stack_before": operators.to_list() + [operator],
                "output_before": output_before,
                "action": f"Se desapila '{operator}' al finalizar.",
                "stack_after": operators.to_list(),
                "output_after": output.copy(),
            }
        )

    return {
        "tokens": raw_tokens,
        "tokens_with_concat": tokens,
        "postfix": output,
        "steps": steps,
    }
