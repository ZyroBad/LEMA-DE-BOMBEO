import html
from pathlib import Path


def draw_nfa_svg(nfa, output_path):
    states = nfa["states"]
    start = nfa["start"]
    accept = nfa["accept"]

    spacing_x = 115
    base_y = 150
    radius = 24
    margin = 70
    width = max(500, margin * 2 + spacing_x * max(1, len(states)))
    height = 320
    positions = {}

    for index, state in enumerate(states):
        y_offset = 45 if index % 2 == 0 else -45
        positions[state.id] = (margin + index * spacing_x, base_y + y_offset)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<defs>",
        '<marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto" markerUnits="strokeWidth">',
        '<path d="M0,0 L0,6 L9,3 z" fill="#1f2937" />',
        "</marker>",
        "</defs>",
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]

    for state in states:
        source_x, source_y = positions[state.id]
        grouped = {}

        for symbol, target in state.transitions:
            grouped.setdefault(target.id, []).append(symbol)

        for target_id, symbols in grouped.items():
            target_x, target_y = positions[target_id]
            label = ",".join(symbols)

            if target_id == state.id:
                loop_y = source_y - 55
                lines.append(
                    f'<path d="M {source_x - 16} {source_y - radius} C {source_x - 50} {loop_y}, {source_x + 50} {loop_y}, {source_x + 16} {source_y - radius}" '
                    'fill="none" stroke="#111827" stroke-width="2" marker-end="url(#arrow)"/>'
                )
                lines.append(
                    f'<text x="{source_x}" y="{loop_y - 8}" text-anchor="middle" font-family="Arial" font-size="14">{html.escape(label)}</text>'
                )
            else:
                delta_x = target_x - source_x
                delta_y = target_y - source_y
                distance = max((delta_x ** 2 + delta_y ** 2) ** 0.5, 1)
                start_x = source_x + radius * delta_x / distance
                start_y = source_y + radius * delta_y / distance
                end_x = target_x - radius * delta_x / distance
                end_y = target_y - radius * delta_y / distance
                control_y = min(source_y, target_y) - 35

                lines.append(
                    f'<path d="M {start_x:.1f} {start_y:.1f} Q {(source_x + target_x) / 2:.1f} {control_y:.1f}, {end_x:.1f} {end_y:.1f}" '
                    'fill="none" stroke="#111827" stroke-width="2" marker-end="url(#arrow)"/>'
                )
                lines.append(
                    f'<text x="{(source_x + target_x) / 2:.1f}" y="{control_y - 6:.1f}" text-anchor="middle" font-family="Arial" font-size="14">{html.escape(label)}</text>'
                )

    start_x, start_y = positions[start.id]
    lines.append(
        f'<path d="M {start_x - 60} {start_y} L {start_x - radius - 5} {start_y}" stroke="#111827" stroke-width="2" marker-end="url(#arrow)"/>'
    )

    for state in states:
        x, y = positions[state.id]
        fill = "#ecfeff" if state is start else "#f8fafc"
        stroke = "#0f172a"
        lines.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')

        if state is accept:
            lines.append(f'<circle cx="{x}" cy="{y}" r="{radius - 5}" fill="none" stroke="{stroke}" stroke-width="2"/>')

        lines.append(
            f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-family="Arial" font-size="14" font-weight="bold">q{state.id}</text>'
        )

    lines.append("</svg>")

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(lines), encoding="utf-8")
