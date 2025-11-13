"""
Configurações de teste para transações.
"""
import pytest
import os
from repository import TransactionRepository


@pytest.fixture
def temp_tx_db(tmp_path):
    db_path = str(tmp_path / "tx.db")
    repo = TransactionRepository(db_path)
    yield repo
    if os.path.exists(db_path):
        os.remove(db_path)
