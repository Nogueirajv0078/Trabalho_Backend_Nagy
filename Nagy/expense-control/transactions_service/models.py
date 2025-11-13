"""
Modelos de transações.
"""
from datetime import datetime


class Transaction:
    """Representa uma transação financeira."""
    
    TYPES = ['income', 'expense']
    
    def __init__(self, tx_id, user_id, tx_type, amount, category, description, date=None):
        """
        Inicializa uma transação.
        
        Args:
            tx_id (int): ID único da transação.
            user_id (int): ID do usuário proprietário.
            tx_type (str): 'income' ou 'expense'.
            amount (float): Valor da transação.
            category (str): Categoria (ex: 'Alimentação', 'Salário').
            description (str): Descrição.
            date (str): Data ISO (YYYY-MM-DD) ou None para hoje.
        """
        if tx_type not in self.TYPES:
            raise ValueError(f"Tipo deve ser um de {self.TYPES}")
        if amount <= 0:
            raise ValueError("Valor deve ser positivo")
        
        self.tx_id = tx_id
        self.user_id = user_id
        self.tx_type = tx_type
        self.amount = float(amount)
        self.category = category
        self.description = description
        self.date = date or datetime.now().strftime('%Y-%m-%d')
    
    def is_income(self):
        """
        Verifica se é uma receita.
        
        Returns:
            bool: True se é receita.
        """
        return self.tx_type == 'income'
    
    def is_expense(self):
        """
        Verifica se é uma despesa.
        
        Returns:
            bool: True se é despesa.
        """
        return self.tx_type == 'expense'
    
    def to_dict(self):
        """
        Converte transação para dicionário.
        
        Returns:
            dict: Representação da transação.
        """
        return {
            'tx_id': self.tx_id,
            'user_id': self.user_id,
            'type': self.tx_type,
            'amount': self.amount,
            'category': self.category,
            'description': self.description,
            'date': self.date
        }
