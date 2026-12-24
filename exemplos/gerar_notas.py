"""Gera 3 notas de corretagem fictícias em PDF (precisa de: pip install reportlab)."""

from pathlib import Path

from reportlab.pdfgen import canvas

NOTAS = [
    ("10/12/2026", [("C", "ALFA3", 100, "24,00")]),
    ("11/12/2026", [("C", "BETA4", 50, "68,00"), ("V", "ALFA3", 200, "25,10")]),
    ("09/12/2026", [("V", "BETA4", 100, "62,00"), ("C", "GAMA", 5, "1.000,00")]),
]

for numero, (data, linhas) in enumerate(NOTAS, start=1):
    pdf = canvas.Canvas(str(Path(__file__).with_name(f"nota-{numero}.pdf")))
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 790, "NOTA DE CORRETAGEM - DOCUMENTO FICTICIO")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 765, "Corretora Exemplo (inexistente) - apenas para testes")
    pdf.drawString(50, 745, f"Data do pregao: {data}")
    y = 710
    for x, titulo in zip((50, 120, 220, 330), ("C/V", "Titulo", "Qtde", "Preco (R$)")):
        pdf.drawString(x, y, titulo)
    for linha in linhas:
        y -= 20
        for x, valor in zip((50, 120, 220, 330), linha):
            pdf.drawString(x, y, str(valor))
    pdf.save()
