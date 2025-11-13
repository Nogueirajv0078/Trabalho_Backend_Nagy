"""
Geração de relatórios em PDF.
"""
from typing import List, Dict
import pandas as pd
from fpdf import FPDF


class ReportGenerator:
    """Gera relatórios em PDF a partir de transações."""

    def __init__(self, title: str = "Relatório Financeiro"):
        self.title = title

    def _build_summary(self, transactions: List[Dict]) -> pd.DataFrame:
        df = pd.DataFrame(transactions)
        if df.empty:
            return pd.DataFrame([{"category": "(vazio)", "income": 0.0, "expense": 0.0, "balance": 0.0}])
        # Validar e converter amount para float, tratando valores inválidos
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0.0)
        df['income'] = df.apply(lambda r: float(r['amount']) if r['type'] == 'income' else 0.0, axis=1)
        df['expense'] = df.apply(lambda r: float(r['amount']) if r['type'] == 'expense' else 0.0, axis=1)
        grouped = df.groupby('category', as_index=False)[['income', 'expense']].sum()
        grouped['balance'] = grouped['income'] - grouped['expense']
        # Garantir que não há NaN
        grouped = grouped.fillna(0.0)
        return grouped.sort_values('category')

    def generate_pdf(self, transactions: List[Dict], period: str) -> bytes:
        """Gera PDF com resumo por categoria e totais.

        Args:
            transactions: lista de transações como dicionários
            period: string representando o período (ex: 2024-01-01 a 2024-01-31)

        Returns:
            bytes: conteúdo do PDF
        """
        summary = self._build_summary(transactions)
        # Garantir que totais não sejam NaN
        income_sum = summary['income'].sum() if not summary.empty else 0.0
        expense_sum = summary['expense'].sum() if not summary.empty else 0.0
        total_income = float(income_sum) if pd.notna(income_sum) else 0.0
        total_expense = float(expense_sum) if pd.notna(expense_sum) else 0.0
        total_balance = total_income - total_expense

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Header
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, self.title, ln=True)
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 8, f"Período: {period}", ln=True)
        pdf.ln(4)

        # Totals
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Totais:", ln=True)
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 6, f"Receitas: R$ {total_income:,.2f}", ln=True)
        pdf.cell(0, 6, f"Despesas: R$ {total_expense:,.2f}", ln=True)
        pdf.cell(0, 6, f"Saldo: R$ {total_balance:,.2f}", ln=True)
        pdf.ln(6)

        # Table header
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(60, 8, "Categoria", border=1)
        pdf.cell(40, 8, "Receita", border=1)
        pdf.cell(40, 8, "Despesa", border=1)
        pdf.cell(40, 8, "Saldo", border=1, ln=True)

        pdf.set_font("Helvetica", size=12)
        # Rows
        for _, row in summary.iterrows():
            # Garantir que valores não sejam NaN antes da formatação
            income_val = float(row['income']) if pd.notna(row['income']) else 0.0
            expense_val = float(row['expense']) if pd.notna(row['expense']) else 0.0
            balance_val = float(row['balance']) if pd.notna(row['balance']) else 0.0
            
            pdf.cell(60, 8, str(row['category']), border=1)
            pdf.cell(40, 8, f"R$ {income_val:,.2f}", border=1)
            pdf.cell(40, 8, f"R$ {expense_val:,.2f}", border=1)
            pdf.cell(40, 8, f"R$ {balance_val:,.2f}", border=1, ln=True)

        # fpdf2 output(dest='S') retorna bytes, garantir tipo correto
        output = pdf.output(dest='S')
        # Garantir que sempre retorna bytes (fpdf2 pode retornar bytes, bytearray, ou memoryview)
        if isinstance(output, bytes):
            return output
        elif isinstance(output, (bytearray, memoryview)):
            return bytes(output)
        elif isinstance(output, str):
            # Se retornar string, converter para bytes
            return output.encode('latin-1')
        else:
            # Fallback: tentar converter para bytes de forma segura
            try:
                return bytes(output) if output else b''
            except (TypeError, ValueError):
                # Se tudo falhar, retornar bytes vazios (melhor que quebrar)
                return b''
