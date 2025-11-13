
import os
from report_generator import ReportGenerator

def test_generate_report_pdf():
    """
    Testa a geração de um relatório em PDF de forma isolada.
    """
    # Dados de transações de exemplo
    sample_transactions = [
        {'id': 1, 'user_id': 1, 'description': 'Salário', 'amount': 5000.0, 'type': 'income', 'category': 'Salário', 'date': '2024-01-10'},
        {'id': 2, 'user_id': 1, 'description': 'Aluguel', 'amount': 1500.0, 'type': 'expense', 'category': 'Moradia', 'date': '2024-01-12'},
        {'id': 3, 'user_id': 1, 'description': 'Supermercado', 'amount': 400.0, 'type': 'expense', 'category': 'Alimentação', 'date': '2024-01-15'},
        {'id': 4, 'user_id': 1, 'description': 'Freela', 'amount': 800.0, 'type': 'income', 'category': 'Extra', 'date': '2024-01-20'},
    ]
    period = "2024-01-01 a 2024-01-31"

    # Instanciar o gerador de relatório
    generator = ReportGenerator(title="Relatório de Teste")

    # Gerar o PDF
    pdf_bytes = generator.generate_pdf(sample_transactions, period)

    # Salvar o PDF para verificação
    output_filename = "relatorio_teste.pdf"
    with open(output_filename, "wb") as f:
        f.write(pdf_bytes)

    print(f"Relatório de teste gerado como '{output_filename}'")
    assert os.path.exists(output_filename), "O arquivo PDF não foi criado."
    assert len(pdf_bytes) > 0, "O conteúdo do PDF está vazio."

if __name__ == "__main__":
    test_generate_report_pdf()
