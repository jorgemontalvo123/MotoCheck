import sys
import pymupdf
doc = pymupdf.open('DocumentosDesarrolloProyecto/PropuestaProyectoMotoCheck.pdf')
for i, page in enumerate(doc):
    text = page.get_text()
    # Handle encoding issues
    sys.stdout.buffer.write(f'--- PAGE {i+1} ---\n'.encode('utf-8', errors='replace'))
    sys.stdout.buffer.write(text.encode('utf-8', errors='replace'))
    sys.stdout.buffer.write(b'\n')