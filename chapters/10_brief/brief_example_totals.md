# Encargo: totales de gastos por categoría

Fecha: 2026-12-09

## Problema y usuario
Cada mes entrego a la productora los gastos de cada proyecto por
categoría. Hoy copio la exportación de contabilidad a una hoja de
cálculo y sumo a mano. Lanzo la herramienta yo, desde la terminal,
una vez al mes, y copio los totales en un correo.

## Alcance
Entra:
- Leer un CSV exportado, sumar los importes por categoría y mostrar
  los totales en la terminal.
No entra:
- El resumen en texto con el modelo (irá en otro encargo).
- Escribir archivos en output/.
- Modificar el archivo de entrada.

## Entradas y salidas
Entrada: el CSV que exporta el programa de contabilidad, en UTF-8,
con punto y coma entre columnas e importes con punto de miles y coma
decimal. Ejemplo real, que guardarás como tests/data/expenses.csv:

    fecha;concepto;categoria;importe
    03/03/2026;Alquiler monitor de referencia;Equipo;1.250,00
    05/03/2026;Taxi al estudio de sonido;Transporte;32,40
    12/03/2026;Devolución parcial del alquiler;Equipo;-150,00

Salida: una línea por categoría, de mayor a menor importe, y el total
al final, con el mismo formato de número que la entrada:

    Equipo        1.100,00
    Transporte       32,40
    Total         1.132,40

## Criterios de aceptación
1. Con el ejemplo, la salida muestra esas cifras en ese orden.
2. Un importe negativo resta del total de su categoría.
3. Si un importe está vacío o no se puede leer, el programa no
   muestra ningún total y dice la línea y el valor que fallan.
4. Si el archivo no existe, lo dice en una línea, sin traceback.
5. Funciona aunque no exista .env.

## Restricciones
- Solo la biblioteca estándar de Python, ninguna dependencia nueva.
- No leas .env: esta parte no llama al modelo.
- Escribe solo dentro de csv_report/ y en tests/data/expenses.csv.

## Antes de escribir código
Propón un plan: qué archivos vas a crear o cambiar, cómo cumplirás
cada criterio y qué no queda claro en este encargo. Al terminar,
ejecuta python -m csv_report tests/data/expenses.csv y muéstrame
la orden y su salida.
