"""
Script para popular banco de dados com dados de exemplo.
"""
from repository import TransactionRepository
from datetime import datetime, timedelta


def seed_data():
    """Popula banco com transações de exemplo."""
    repo = TransactionRepository('transactions.db')
    
    user_id = 1
    base_date = datetime.now()
    
    transactions = [
        ('income', 3000.00, 'Salário', 'Salário mensal', (base_date - timedelta(days=15)).strftime('%Y-%m-%d')),
        ('expense', 50.00, 'Alimentação', 'Supermercado', (base_date - timedelta(days=10)).strftime('%Y-%m-%d')),
        ('expense', 30.00, 'Transporte', 'Uber', (base_date - timedelta(days=8)).strftime('%Y-%m-%d')),
        ('expense', 150.00, 'Saúde', 'Farmácia', (base_date - timedelta(days=5)).strftime('%Y-%m-%d')),
        ('income', 200.00, 'Freelance', 'Projeto freelance', (base_date - timedelta(days=3)).strftime('%Y-%m-%d')),
        ('expense', 80.00, 'Alimentação', 'Restaurante', base_date.strftime('%Y-%m-%d')),
    ]
    
    for tx_type, amount, category, description, date in transactions:
        try:
            tx_id = repo.create_transaction(user_id, tx_type, amount, category, description, date)
            print(f"✓ Transação criada: ID {tx_id} - {category} ({tx_type})")
        except Exception as e:
            print(f"✗ Erro ao criar transação: {e}")


if __name__ == '__main__':
    seed_data()
    print("\nSeed concluído.")
