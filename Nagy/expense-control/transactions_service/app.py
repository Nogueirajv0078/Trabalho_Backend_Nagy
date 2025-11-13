"""
Serviço de Transações (porta 5002).
"""
import logging
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from repository import TransactionRepository
from service import TransactionService

load_dotenv()
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
tx_repo = TransactionRepository('transactions.db')
tx_service = TransactionService(tx_repo)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route('/transactions', methods=['POST'])
def create_transaction():
    """
    Cria nova transação.
    
    Body JSON:
        {
            "user_id": 1,
            "type": "expense",
            "amount": 50.00,
            "category": "Alimentação",
            "description": "Almoço",
            "date": "2024-01-15"
        }
    
    Returns:
        201: {"tx_id": 1, "message": "Transação criada"}
        400: {"error": "..."}
    """
    try:
        data = request.get_json()
        
        required = ['user_id', 'type', 'amount', 'category', 'description', 'date']
        if not data or not all(k in data for k in required):
            return jsonify({'error': f'Campos obrigatórios: {", ".join(required)}'}), 400
        
        user_id = data.get('user_id')
        tx_type = data.get('type')
        amount = data.get('amount')
        category = data.get('category', '').strip()
        description = data.get('description', '').strip()
        date = data.get('date', '').strip()
        
        tx_service.validate_transaction(tx_type, amount)
        
        if not category or not description:
            return jsonify({'error': 'Categoria e descrição não podem estar vazias'}), 400
        
        tx_id = tx_repo.create_transaction(user_id, tx_type, amount, category, description, date)
        
        return jsonify({
            'tx_id': tx_id,
            'message': 'Transação criada com sucesso'
        }), 201
    
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating transaction: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/transactions', methods=['GET'])
def list_transactions():
    """
    Lista transações de um usuário.
    
    Query params:
        user_id (int): ID do usuário (obrigatório).
        start (str): Data inicial (YYYY-MM-DD, opcional).
        end (str): Data final (YYYY-MM-DD, opcional).
    
    Returns:
        200: {"transactions": [...]} 
        400: {"error": "..."}
    """
    try:
        user_id = request.args.get('user_id', type=int)
        start = request.args.get('start', '').strip()
        end = request.args.get('end', '').strip()
        
        if not user_id:
            return jsonify({'error': 'user_id é obrigatório'}), 400
        
        if start and end:
            transactions = tx_repo.get_transactions_by_user_range(user_id, start, end)
        else:
            transactions = tx_repo.get_transactions_by_user(user_id)
        
        return jsonify({
            'transactions': [tx.to_dict() for tx in transactions]
        }), 200
    
    except Exception as e:
        logger.error(f"Error listing transactions: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/transactions/<int:tx_id>', methods=['GET'])
def get_transaction(tx_id):
    """
    Obtém uma transação específica.
    
    Returns:
        200: {"transaction": {...}}
        404: {"error": "Transação não encontrada"}
    """
    try:
        tx = tx_repo.get_by_id(tx_id)
        
        if not tx:
            return jsonify({'error': 'Transação não encontrada'}), 404
        
        return jsonify({'transaction': tx.to_dict()}), 200
    
    except Exception as e:
        logger.error(f"Error getting transaction: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/transactions/<int:tx_id>', methods=['PUT'])
def update_transaction(tx_id):
    """
    Atualiza uma transação.
    
    Body JSON (todos opcionais):
        {
            "type": "income",
            "amount": 100.00,
            "category": "Salário",
            "description": "Salário mensal",
            "date": "2024-01-15"
        }
    
    Returns:
        200: {"message": "Transação atualizada"}
        404: {"error": "Transação não encontrada"}
        400: {"error": "..."}
    """
    try:
        data = request.get_json() or {}
        
        tx = tx_repo.get_by_id(tx_id)
        if not tx:
            return jsonify({'error': 'Transação não encontrada'}), 404
        
        tx_type = data.get('type')
        amount = data.get('amount')
        category = data.get('category')
        description = data.get('description')
        date = data.get('date')
        
        if amount is not None:
            tx_service.validate_transaction(tx_type or tx.tx_type, amount)
        
        tx_repo.update_transaction(tx_id, tx_type, amount, category, description, date)
        
        return jsonify({'message': 'Transação atualizada com sucesso'}), 200
    
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error updating transaction: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/transactions/<int:tx_id>', methods=['DELETE'])
def delete_transaction(tx_id):
    """
    Deleta uma transação.
    
    Returns:
        200: {"message": "Transação deletada"}
        404: {"error": "Transação não encontrada"}
    """
    try:
        deleted = tx_repo.delete_transaction(tx_id)
        
        if not deleted:
            return jsonify({'error': 'Transação não encontrada'}), 404
        
        return jsonify({'message': 'Transação deletada com sucesso'}), 200
    
    except Exception as e:
        logger.error(f"Error deleting transaction: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=False)
