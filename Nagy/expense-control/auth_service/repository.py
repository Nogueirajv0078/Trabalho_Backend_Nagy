"""
Repositório de usuários (DAO).
"""
import sqlite3
import logging
from models import User

logger = logging.getLogger(__name__)


class UserRepository:
    """Gerencia persistência de usuários em SQLite."""
    
    def __init__(self, db_path='users.db'):
        """
        Inicializa repositório.
        
        Args:
            db_path (str): Caminho do arquivo SQLite.
        """
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Cria tabela de usuários se não existir."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            conn.close()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise
    
    def create_user(self, name, email, password):
        """
        Cria novo usuário.
        
        Args:
            name (str): Nome do usuário.
            email (str): Email único.
            password (str): Senha em texto plano.
            
        Returns:
            int: ID do usuário criado.
            
        Raises:
            ValueError: Se email já existe.
        """
        try:
            password_hash = User.hash_password(password)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)',
                (name, email, password_hash)
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            logger.info(f"User created: {user_id}")
            return user_id
        except sqlite3.IntegrityError:
            logger.warning(f"Email already exists: {email}")
            raise ValueError("Email já cadastrado")
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def get_by_email(self, email):
        """
        Busca usuário por email.
        
        Args:
            email (str): Email do usuário.
            
        Returns:
            User: Objeto usuário ou None.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'SELECT user_id, name, email, password_hash FROM users WHERE email = ?',
                (email,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return User(row[0], row[1], row[2], row[3])
            return None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
    
    def get_by_id(self, user_id):
        """
        Busca usuário por ID.
        
        Args:
            user_id (int): ID do usuário.
            
        Returns:
            User: Objeto usuário ou None.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'SELECT user_id, name, email, password_hash FROM users WHERE user_id = ?',
                (user_id,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return User(row[0], row[1], row[2], row[3])
            return None
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
