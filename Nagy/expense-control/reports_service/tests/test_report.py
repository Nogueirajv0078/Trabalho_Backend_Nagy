"""
Testes para geração de relatórios.
"""
import io


def test_pdf_generation(generator):
    transactions = [
        {"type": "income", "amount": 1000.0, "category": "Salário"},
        {"type": "expense", "amount": 200.0, "category": "Alimentação"},
        {"type": "expense", "amount": 100.0, "category": "Transporte"},
    ]

    pdf_bytes = generator.generate_pdf(transactions, "2024-01-01 a 2024-01-31")
    assert isinstance(pdf_bytes, (bytes, bytearray))
    assert pdf_bytes[:4] == b"%PDF"


def test_pdf_empty(generator):
    pdf_bytes = generator.generate_pdf([], "-")
    assert pdf_bytes[:4] == b"%PDF"
