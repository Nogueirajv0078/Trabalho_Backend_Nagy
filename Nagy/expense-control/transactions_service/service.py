"""
Lógica de negócio para transações.
"""
import logging

logger = logging.getLogger(__name__)


class TransactionService:
    """Serviço de lógica de transações."""
    
    def __init__(self, repository):
        """
        Inicializa serviço.
        
        Args:
            repository: TransactionRepository.
        """
        self.repository = repository
    
    def validate_transaction(self, tx_type, amount):
        """
        Valida dados de transação.
        
        Args:
            tx_type (str): Tipo de transação.
            amount (float): Valor.
            
        Raises:
            ValueError: Se inválido.
        """
        if tx_type not in ['income', 'expense']:
            raise ValueError("Tipo deve ser 'income' ou 'expense'")
        if amount <= 0:
            raise ValueError("Valor deve ser positivo")
