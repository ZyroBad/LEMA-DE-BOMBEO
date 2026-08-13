import argparse
import sys

from nfa import NFAError, build_nfa, simulate_nfa, transition_rows
from regex_converter import RegexError, infix_to_postfix
from svg_drawer import draw_nfa_svg


INPUT_FILE = "input.txt"
OUTPUT_FILE = "output.txt"
OUTPUT_DIR = "output"
SEPARATOR = "=" * 72


def format_list(items):
    if not items:
        return "[]"
    return "[" + ", ".join(str(item) for item in items) + "]"


def parse_input_line(line):
    if ";" not in line:
        raise ValueError("Cada linea debe tener formato: expresion_regular;cadena")

    expression, input_string = line.split(";", 1)
    input_string = input_string.strip()

    if input_string.lower() in {"epsilon", "ε"}:
        input_string = ""

    return expression.strip(), input_string


def read_cases(file_path):
    with open(file_path, "r", encoding="utf-8") as input_file:
        lines = [line.strip() for line in input_file if line.strip()]

    return [parse_input_line(line) for line in lines]


def write_output(content):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as output_file:
        output_file.write(content)


def format_case(case_number, expression, input_string):
    conversion = infix_to_postfix(expression)
    nfa = build_nfa(conversion["postfix"])
    accepted, simulation_steps = simulate_nfa(nfa, input_string)
    svg_path = f"{OUTPUT_DIR}/afn_{case_number}.svg"
    draw_nfa_svg(nfa, svg_path)

    lines = [
        SEPARATOR,
        f"CASO {case_number}",
        f"Expresion regular r: {expression}",
        f"Cadena w: {input_string if input_string else 'epsilon'}",
        "",
        "CONVERSION INFIX A POSTFIX",
        f"Tokens: {format_list(conversion['tokens'])}",
        f"Tokens con CONCAT: {format_list(conversion['tokens_with_concat'])}",
        f"Postfix: {' '.join(conversion['postfix'])}",
        "",
        "CONSTRUCCION DE THOMPSON",
    ]

    for index, step in enumerate(nfa["steps"], start=1):
        lines.extend(
            [
                f"Paso {index}",
                f"Token: {step['token']}",
                f"Pila antes: {format_list(step['stack_before'])}",
                f"Accion: {step['action']}",
                f"Pila despues: {format_list(step['stack_after'])}",
                "",
            ]
        )

    lines.extend(
        [
            "AFN GENERADO",
            f"Estado inicial: q{nfa['start'].id}",
            f"Estado de aceptacion: q{nfa['accept'].id}",
            f"Imagen SVG: {svg_path}",
            "",
            "TRANSICIONES",
        ]
    )

    for source, symbol, target in transition_rows(nfa["states"]):
        lines.append(f"q{source} --{symbol}--> q{target}")

    lines.extend(["", "SIMULACION"])

    for step in simulation_steps:
        lines.append(f"{step['action']} Simbolo: {step['symbol']}. Estados: {format_list('q' + str(state) for state in step['states'])}")

    lines.extend(
        [
            "",
            f"RESULTADO: {'si' if accepted else 'no'}",
            SEPARATOR,
            "",
        ]
    )

    return "\n".join(lines)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=INPUT_FILE)
    args = parser.parse_args()

    try:
        cases = read_cases(args.input)
    except (OSError, ValueError) as error:
        message = f"Error al leer entrada: {error}"
        print(message)
        write_output(message + "\n")
        return

    blocks = []

    for case_number, (expression, input_string) in enumerate(cases, start=1):
        try:
            blocks.append(format_case(case_number, expression, input_string))
        except (RegexError, NFAError) as error:
            blocks.append(
                "\n".join(
                    [
                        SEPARATOR,
                        f"CASO {case_number}",
                        f"Expresion regular r: {expression}",
                        f"Cadena w: {input_string if input_string else 'epsilon'}",
                        "",
                        "RESULTADO: ERROR",
                        f"ERROR: {error}",
                        SEPARATOR,
                        "",
                    ]
                )
            )

    output = "\n".join(blocks)
    print(output, end="")
    write_output(output)


if __name__ == "__main__":
    main()
