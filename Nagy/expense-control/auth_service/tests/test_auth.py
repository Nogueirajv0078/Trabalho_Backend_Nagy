"""
Testes unitários para autenticação.
"""
import pytest
from models import User
from repository import UserRepository


def test_user_hash_password():
    """Testa hashing de senha."""
    password = "senha123"
    hashed = User.hash_password(password)
    
    assert hashed != password
    assert len(hashed) > 0


def test_user_check_password():
    """Testa verificação de senha."""
    password = "senha123"
    hashed = User.hash_password(password)
    user = User(1, "João", "joao@example.com", hashed)
    
    assert user.check_password(password) is True
    assert user.check_password("wrongpassword") is False


def test_user_to_dict():
    """Testa conversão de usuário para dicionário."""
    user = User(1, "João Silva", "joao@example.com", "hash123")
    user_dict = user.to_dict()
    
    assert user_dict['user_id'] == 1
    assert user_dict['name'] == "João Silva"
    assert user_dict['email'] == "joao@example.com"
    assert 'password_hash' not in user_dict


def test_create_user(temp_db):
    """Testa criação de usuário."""
    user_id = temp_db.create_user("João", "joao@example.com", "senha123")
    
    assert user_id > 0
    
    user = temp_db.get_by_id(user_id)
    assert user is not None
    assert user.name == "João"
    assert user.email == "joao@example.com"


def test_get_user_by_email(temp_db):
    """Testa busca de usuário por email."""
    temp_db.create_user("João", "joao@example.com", "senha123")
    
    user = temp_db.get_by_email("joao@example.com")
    assert user is not None
    assert user.name == "João"


def test_duplicate_email(temp_db):
    """Testa rejeição de email duplicado."""
    temp_db.create_user("João", "joao@example.com", "senha123")
    
    with pytest.raises(ValueError, match="Email já cadastrado"):
        temp_db.create_user("João2", "joao@example.com", "senha456")


def test_get_nonexistent_user(temp_db):
    """Testa busca de usuário inexistente."""
    user = temp_db.get_by_id(999)
    assert user is None
