# Lema de Bombeo - Problema 1

## Descripcion

Este programa construye el AFN resultante de aplicar el algoritmo de Thompson a expresiones regulares y simula cadenas para indicar si pertenecen al lenguaje asociado.

Por cada caso se genera:

- Conversion de infix a postfix.
- Construccion del AFN con Thompson.
- Estado inicial.
- Estados adicionales.
- Estado de aceptacion.
- Transiciones con sus simbolos.
- Imagen SVG del AFN.
- Simulacion de la cadena `w`.
- Resultado `si` o `no`.

## Entrada

El programa lee el archivo `input.txt`.

Cada linea tiene el formato:

```text
expresion_regular;cadena
```

Ejemplo:

```text
(a*|b*)+;aaabbb
```

Si la cadena es vacia, puede escribirse como `epsilon`.

## Casos incluidos

```text
(a*|b*)+;aaabbb
((ε|a)|b*)*;abba
(a|b)*abb(a|b)*;aaabbab
0?(1?)?0*;0100
```

## Estructura

```text
LEMA-DE-BOMBEO/
├── main.py
├── regex_converter.py
├── nfa.py
├── svg_drawer.py
├── stack.py
├── input.txt
├── output.txt
├── output/
│   ├── afn_1.svg
│   ├── afn_2.svg
│   ├── afn_3.svg
│   └── afn_4.svg
├── README.md
└── .gitignore
```

## Ejecucion

```bash
python main.py
```

La salida textual se guarda en `output.txt` y las imagenes de los AFN se generan en la carpeta `output/`.

## AFN generados

### Caso 1

Expresion:

```text
(a*|b*)+
```

Cadena:

```text
aaabbb
```

![AFN caso 1](output/afn_1.svg)

### Caso 2

Expresion:

```text
((ε|a)|b*)*
```

Cadena:

```text
abba
```

![AFN caso 2](output/afn_2.svg)

### Caso 3

Expresion:

```text
(a|b)*abb(a|b)*
```

Cadena:

```text
aaabbab
```

![AFN caso 3](output/afn_3.svg)

### Caso 4

Expresion:

```text
0?(1?)?0*
```

Cadena:

```text
0100
```

![AFN caso 4](output/afn_4.svg)

## Archivos principales

- `regex_converter.py`: convierte expresiones regulares de infix a postfix usando Shunting Yard.
- `nfa.py`: aplica Thompson y simula el AFN con cerraduras epsilon.
- `svg_drawer.py`: genera una imagen SVG del AFN.
- `main.py`: coordina lectura, procesamiento, dibujo y escritura de resultados.

## Demostracion de lectura dinamica

Para comprobar que el programa no tiene resultados codificados de forma fija, se puede editar `input.txt`, cambiar una cadena o agregar otro caso y volver a ejecutar:

```bash
python main.py
```

El contenido de `output.txt` y las imagenes generadas cambiaran segun el archivo de entrada.
