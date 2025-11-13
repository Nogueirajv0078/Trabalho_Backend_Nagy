"""
Modelos de autenticação.
"""
from werkzeug.security import generate_password_hash, check_password_hash


class User:
    """Representa um usuário do sistema."""
    
    def __init__(self, user_id, name, email, password_hash):
        """
        Inicializa um usuário.
        
        Args:
            user_id (int): ID único do usuário.
            name (str): Nome completo.
            email (str): Email único.
            password_hash (str): Hash da senha.
        """
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = password_hash
    
    @staticmethod
    def hash_password(password):
        """
        Gera hash seguro da senha.
        
        Args:
            password (str): Senha em texto plano.
            
        Returns:
            str: Hash da senha.
        """
        return generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """
        Verifica se a senha fornecida corresponde ao hash.
        
        Args:
            password (str): Senha em texto plano.
            
        Returns:
            bool: True se a senha está correta.
        """
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """
        Converte usuário para dicionário.
        
        Returns:
            dict: Representação do usuário.
        """
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email
        }
