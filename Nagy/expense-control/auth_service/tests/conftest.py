"""
Configurações compartilhadas para testes.
"""
import pytest
import sqlite3
import os
from repository import UserRepository


@pytest.fixture
def temp_db(tmp_path):
    """Cria banco de dados temporário em memória para testes."""
    db_path = str(tmp_path / "test.db")
    repo = UserRepository(db_path)
    yield repo
    if os.path.exists(db_path):
        os.remove(db_path)
