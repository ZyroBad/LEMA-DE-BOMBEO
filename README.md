# Lema de Bombeo - Problema 2

## Descripcion

Esta branch contiene la solucion del Problema 2.

El objetivo es utilizar el Lema de Bombeo para demostrar que el siguiente lenguaje no es regular:

```text
A = { yy | y pertenece a {0,1}* }
```

## Archivo de entrega

La demostracion completa se encuentra en el PDF:

```text
Problema_2_Lema_de_Bombeo_Sebastian_Lemus.pdf
```

## Resumen del problema

El lenguaje A contiene todas las cadenas que son la concatenacion de una cadena `y` consigo misma. Por ejemplo, si `y = 01`, entonces `yy = 0101` pertenece a A.

Para demostrar que no es regular se aplica el Lema de Bombeo, tomando una cadena de la forma:

```text
S = 0^p 1 0^p 1
```

donde `p` es la longitud de bombeo.

## Aclaracion sobre branches

Esta branch `problema-2` contiene unicamente la solucion del Problema 2. La informacion general esta en `main` y el Problema 1 esta en `problema-1`.
