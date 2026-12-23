#!/usr/bin/env python3
"""Escribe un PDF de dos páginas para las pruebas: texto conocido y una anotación negra encima de una línea.

Uso: python3 pdf_prueba.py SALIDA.pdf
La página 2 trae «Inversión en obras: 25.63 %» con la línea base en y=650 pt y una anotación cuadrada
rellena de negro sobre «DATO OCULTO 12345» (rectángulo 66 532 300 562 pt). Página carta, 612 x 792 pt.
"""
import sys


def flujo(texto, cabeza=b''):
    datos = texto.encode('latin-1')
    return b'<< ' + cabeza + b'/Length %d >>\nstream\n' % len(datos) + datos + b'\nendstream'


def main():
    salida = sys.argv[1]
    pagina2 = '\n'.join([
        'BT /F1 24 Tf 72 720 Td (Documento de prueba) Tj ET',
        'BT /F1 18 Tf 72 650 Td (Inversi\\363n en obras: 25.63 %) Tj ET',
        'BT /F1 18 Tf 72 600 Td (Texto de ejemplo para resaltar) Tj ET',
        'BT /F1 18 Tf 72 540 Td (DATO OCULTO 12345) Tj ET',
    ] + [f'BT /F1 14 Tf 72 {480 - 30 * k} Td (L\\355nea de relleno n\\372mero {k + 1}) Tj ET' for k in range(10)])
    objetos = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R 6 0 R] /Count 2 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
        flujo('BT /F1 28 Tf 72 700 Td (P\\341gina uno) Tj ET'),
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 7 0 R /Resources << /Font << /F1 5 0 R >> >> /Annots [8 0 R] >>',
        flujo(pagina2),
        b'<< /Type /Annot /Subtype /Square /Rect [66 532 300 562] /F 4 /C [0 0 0] /IC [0 0 0] /AP << /N 9 0 R >> >>',
        flujo('0 0 0 rg 0 0 234 30 re f', b'/Type /XObject /Subtype /Form /BBox [0 0 234 30] '),
    ]
    partes = [b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n']
    posiciones = []
    for i, o in enumerate(objetos, 1):
        posiciones.append(sum(len(p) for p in partes))
        partes.append(b'%d 0 obj\n' % i + o + b'\nendobj\n')
    inicio = sum(len(p) for p in partes)
    xref = b'xref\n0 %d\n0000000000 65535 f \n' % (len(objetos) + 1)
    xref += b''.join(b'%010d 00000 n \n' % p for p in posiciones)
    partes.append(xref + b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objetos) + 1, inicio))
    with open(salida, 'wb') as f:
        f.write(b''.join(partes))


if __name__ == '__main__':
    main()
