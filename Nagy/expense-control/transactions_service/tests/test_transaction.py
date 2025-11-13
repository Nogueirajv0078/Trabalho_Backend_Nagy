"""
Testes para transações.
"""
import pytest
from models import Transaction


def test_transaction_validation():
    with pytest.raises(ValueError):
        Transaction(None, 1, 'invalid', 10, 'Cat', 'Desc', '2024-01-01')
    with pytest.raises(ValueError):
        Transaction(None, 1, 'income', 0, 'Cat', 'Desc', '2024-01-01')

    tx = Transaction(None, 1, 'income', 10.5, 'Salário', 'Janeiro', '2024-01-01')
    assert tx.is_income() is True
    assert tx.is_expense() is False
    d = tx.to_dict()
    assert d['type'] == 'income'
    assert d['amount'] == 10.5


def test_repository_crud(temp_tx_db):
    repo = temp_tx_db
    tx_id = repo.create_transaction(1, 'expense', 50.0, 'Alimentação', 'Almoço', '2024-01-02')
    assert tx_id > 0

    tx = repo.get_by_id(tx_id)
    assert tx is not None
    assert tx.category == 'Alimentação'

    updated = repo.update_transaction(tx_id, amount=60.0)
    assert updated is True
    tx2 = repo.get_by_id(tx_id)
    assert tx2.amount == 60.0

    listed = repo.get_transactions_by_user(1)
    assert any(t.tx_id == tx_id for t in listed)

    deleted = repo.delete_transaction(tx_id)
    assert deleted is True
    assert repo.get_by_id(tx_id) is None
