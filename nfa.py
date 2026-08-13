from dataclasses import dataclass, field

from regex_converter import BINARY_OPERATORS, CONCAT, EPSILON, UNARY_OPERATORS


@dataclass
class State:
    id: int
    transitions: list = field(default_factory=list)

    def __hash__(self):
        return hash(self.id)


@dataclass
class Fragment:
    start: State
    accept: State


class NFAError(ValueError):
    pass


class ThompsonBuilder:
    def __init__(self):
        self.states = []

    def new_state(self):
        state = State(len(self.states))
        self.states.append(state)
        return state

    def add_transition(self, source, symbol, target):
        source.transitions.append((symbol, target))

    def symbol_fragment(self, symbol):
        start = self.new_state()
        accept = self.new_state()
        self.add_transition(start, symbol, accept)
        return Fragment(start, accept)

    def concat(self, left, right):
        self.add_transition(left.accept, EPSILON, right.start)
        return Fragment(left.start, right.accept)

    def union(self, left, right):
        start = self.new_state()
        accept = self.new_state()
        self.add_transition(start, EPSILON, left.start)
        self.add_transition(start, EPSILON, right.start)
        self.add_transition(left.accept, EPSILON, accept)
        self.add_transition(right.accept, EPSILON, accept)
        return Fragment(start, accept)

    def kleene(self, fragment):
        start = self.new_state()
        accept = self.new_state()
        self.add_transition(start, EPSILON, fragment.start)
        self.add_transition(start, EPSILON, accept)
        self.add_transition(fragment.accept, EPSILON, fragment.start)
        self.add_transition(fragment.accept, EPSILON, accept)
        return Fragment(start, accept)

    def plus(self, fragment):
        start = self.new_state()
        accept = self.new_state()
        self.add_transition(start, EPSILON, fragment.start)
        self.add_transition(fragment.accept, EPSILON, fragment.start)
        self.add_transition(fragment.accept, EPSILON, accept)
        return Fragment(start, accept)

    def optional(self, fragment):
        start = self.new_state()
        accept = self.new_state()
        self.add_transition(start, EPSILON, fragment.start)
        self.add_transition(start, EPSILON, accept)
        self.add_transition(fragment.accept, EPSILON, accept)
        return Fragment(start, accept)


def build_nfa(postfix_tokens):
    builder = ThompsonBuilder()
    stack = []
    steps = []

    for token in postfix_tokens:
        before = [f"q{fragment.start.id}->q{fragment.accept.id}" for fragment in stack]

        if token in BINARY_OPERATORS:
            if len(stack) < 2:
                raise NFAError(f"El operador '{token}' no tiene suficientes operandos.")

            right = stack.pop()
            left = stack.pop()
            fragment = builder.union(left, right) if token == "|" else builder.concat(left, right)
            stack.append(fragment)
            action = f"Se combina con operador binario '{token}'."
        elif token in UNARY_OPERATORS:
            if not stack:
                raise NFAError(f"El operador '{token}' no tiene operando.")

            fragment = stack.pop()

            if token == "*":
                fragment = builder.kleene(fragment)
                action = "Se aplica cerradura de Kleene."
            elif token == "+":
                fragment = builder.plus(fragment)
                action = "Se aplica extension '+': una o mas repeticiones."
            else:
                fragment = builder.optional(fragment)
                action = "Se aplica extension '?': cero o una repeticion."

            stack.append(fragment)
        else:
            fragment = builder.symbol_fragment(token)
            stack.append(fragment)
            action = f"Se crea fragmento base para '{token}'."

        after = [f"q{fragment.start.id}->q{fragment.accept.id}" for fragment in stack]
        steps.append(
            {
                "token": token,
                "stack_before": before,
                "action": action,
                "stack_after": after,
            }
        )

    if len(stack) != 1:
        raise NFAError("La expresion no genero un unico AFN.")

    final_fragment = stack[0]

    return {
        "states": builder.states,
        "start": final_fragment.start,
        "accept": final_fragment.accept,
        "steps": steps,
    }


def epsilon_closure(states):
    closure = set(states)
    pending = list(states)

    while pending:
        state = pending.pop()
        for symbol, target in state.transitions:
            if symbol == EPSILON and target not in closure:
                closure.add(target)
                pending.append(target)

    return closure


def move(states, symbol):
    result = set()

    for state in states:
        for transition_symbol, target in state.transitions:
            if transition_symbol == symbol:
                result.add(target)

    return result


def simulate_nfa(nfa, input_string):
    current_states = epsilon_closure({nfa["start"]})
    steps = [
        {
            "symbol": EPSILON,
            "states": sorted(state.id for state in current_states),
            "action": "Cerradura epsilon inicial.",
        }
    ]

    for symbol in input_string:
        after_move = move(current_states, symbol)
        current_states = epsilon_closure(after_move)
        steps.append(
            {
                "symbol": symbol,
                "states": sorted(state.id for state in current_states),
                "action": f"Se consume '{symbol}' y se aplica cerradura epsilon.",
            }
        )

    accepted = nfa["accept"] in current_states
    return accepted, steps


def transition_rows(states):
    rows = []
    for state in states:
        for symbol, target in state.transitions:
            rows.append((state.id, symbol, target.id))
    return rows
