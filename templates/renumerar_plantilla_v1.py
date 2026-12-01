#!/usr/bin/env python3
"""
Renumera los rótulos P1..P5 de la cabecera de la plantilla v1
(templates/plantilla_A4_v1.pdf) para que sigan el orden por filas
(P1 P2 P3 / P4 P5), igual que la cabecera v2 y que la app. Solo cambia el dígito
de los rótulos; ningún casillero, marcador ni texto se mueve.

En el PDF (exportado de LibreOffice) cada rótulo es una operación Tj de 2 bytes
con la fuente /F1: 0x0c = 'P' y 0x0d..0x11 = '1'..'5'. Aparecen en este orden
de posiciones: columna 1 fila 1, columna 1 fila 2, columna 2 fila 1, columna 2
fila 2 y columna 3 fila 1; se les asigna P1, P4, P2, P5 y P3. Como se asigna
por posición y no por el rótulo que haya, volver a ejecutarlo no cambia nada.

Uso: python3 templates/renumerar_plantilla_v1.py <entrada.pdf> <salida.pdf>
"""
import sys
from pypdf import PdfWriter
from pypdf.generic import ContentStream, ByteStringObject

ENTRADA, SALIDA = sys.argv[1], sys.argv[2]
P, DIGITO = 0x0c, {1: 0x0d, 2: 0x0e, 3: 0x0f, 4: 0x10, 5: 0x11}
POR_ORDEN = [1, 4, 2, 5, 3]      # rótulo de cada operación, en el orden en que aparecen en el PDF

w = PdfWriter(clone_from=ENTRADA)
page = w.pages[0]
cs = ContentStream(page.get_contents(), w)
rotulos = []
for operands, op in cs.operations:
    if op == b'Tj':
        b = bytes(operands[0].original_bytes)
        if len(b) == 2 and b[0] == P and b[1] in DIGITO.values():
            rotulos.append(operands)
assert len(rotulos) == 5, f'se esperaban 5 rótulos, se encontraron {len(rotulos)}'
for operands, n in zip(rotulos, POR_ORDEN):
    operands[0] = ByteStringObject(bytes([P, DIGITO[n]]))
page.replace_contents(cs)
for pg in w.pages:
    pg.compress_content_streams()
with open(SALIDA, 'wb') as f:
    w.write(f)
print('escrito:', SALIDA, '| rótulos:', ' '.join(f'P{n}' for n in POR_ORDEN), '(orden del PDF)')
