"""
Repositório de transações (DAO).
"""
import sqlite3
import logging
from models import Transaction

logger = logging.getLogger(__name__)


class TransactionRepository:
    """Gerencia persistência de transações em SQLite."""
    
    def __init__(self, db_path='transactions.db'):
        """
        Inicializa repositório.
        
        Args:
            db_path (str): Caminho do arquivo SQLite.
        """
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Cria tabela de transações se não existir."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    date TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            conn.close()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise
    
    def create_transaction(self, user_id, tx_type, amount, category, description, date):
        """
        Cria nova transação.
        
        Args:
            user_id (int): ID do usuário.
            tx_type (str): 'income' ou 'expense'.
            amount (float): Valor.
            category (str): Categoria.
            description (str): Descrição.
            date (str): Data ISO.
            
        Returns:
            int: ID da transação criada.
        """
        try:
            tx = Transaction(None, user_id, tx_type, amount, category, description, date)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transactions (user_id, type, amount, category, description, date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, tx.tx_type, tx.amount, category, description, tx.date))
            conn.commit()
            tx_id = cursor.lastrowid
            conn.close()
            logger.info(f"Transaction created: {tx_id}")
            return tx_id
        except ValueError as e:
            logger.warning(f"Validation error: {e}")
            raise
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def get_by_id(self, tx_id):
        """
        Busca transação por ID.
        
        Args:
            tx_id (int): ID da transação.
            
        Returns:
            Transaction: Objeto transação ou None.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'SELECT tx_id, user_id, type, amount, category, description, date FROM transactions WHERE tx_id = ?',
                (tx_id,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return Transaction(row[0], row[1], row[2], row[3], row[4], row[5], row[6])
            return None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def get_transactions_by_user(self, user_id):
        """
        Busca todas as transações de um usuário.
        
        Args:
            user_id (int): ID do usuário.
            
        Returns:
            list: Lista de Transaction.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'SELECT tx_id, user_id, type, amount, category, description, date FROM transactions WHERE user_id = ? ORDER BY date DESC',
                (user_id,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            return [Transaction(row[0], row[1], row[2], row[3], row[4], row[5], row[6]) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def get_transactions_by_user_range(self, user_id, start_date, end_date):
        """
        Busca transações de um usuário em um período.
        
        Args:
            user_id (int): ID do usuário.
            start_date (str): Data inicial (YYYY-MM-DD).
            end_date (str): Data final (YYYY-MM-DD).
            
        Returns:
            list: Lista de Transaction.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT tx_id, user_id, type, amount, category, description, date
                FROM transactions
                WHERE user_id = ? AND date BETWEEN ? AND ?
                ORDER BY date DESC
            ''', (user_id, start_date, end_date))
            rows = cursor.fetchall()
            conn.close()
            
            return [Transaction(row[0], row[1], row[2], row[3], row[4], row[5], row[6]) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def update_transaction(self, tx_id, tx_type=None, amount=None, category=None, description=None, date=None):
        """
        Atualiza uma transação.
        
        Args:
            tx_id (int): ID da transação.
            tx_type (str): Novo tipo (opcional).
            amount (float): Novo valor (opcional).
            category (str): Nova categoria (opcional).
            description (str): Nova descrição (opcional).
            date (str): Nova data (opcional).
            
        Returns:
            bool: True se atualizado.
        """
        try:
            tx = self.get_by_id(tx_id)
            if not tx:
                return False
            
            new_type = tx_type or tx.tx_type
            new_amount = amount or tx.amount
            new_category = category or tx.category
            new_description = description or tx.description
            new_date = date or tx.date
            
            # Validar
            if new_type not in Transaction.TYPES:
                raise ValueError(f"Tipo deve ser um de {Transaction.TYPES}")
            if new_amount <= 0:
                raise ValueError("Valor deve ser positivo")
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE transactions
                SET type = ?, amount = ?, category = ?, description = ?, date = ?
                WHERE tx_id = ?
            ''', (new_type, new_amount, new_category, new_description, new_date, tx_id))
            conn.commit()
            conn.close()
            logger.info(f"Transaction updated: {tx_id}")
            return True
        except ValueError as e:
            logger.warning(f"Validation error: {e}")
            raise
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def delete_transaction(self, tx_id):
        """
        Deleta uma transação.
        
        Args:
            tx_id (int): ID da transação.
            
        Returns:
            bool: True se deletado.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM transactions WHERE tx_id = ?', (tx_id,))
            conn.commit()
            deleted = cursor.rowcount > 0
            conn.close()
            if deleted:
                logger.info(f"Transaction deleted: {tx_id}")
            return deleted
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
