"""
Serviço de Autenticação (porta 5001).
"""
import os
import logging
from dotenv import load_dotenv
import uuid
from flask import Flask, request, jsonify
from repository import UserRepository

load_dotenv()
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
user_repo = UserRepository('users.db')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cria usuário padrão para desenvolvimento se não existir
DEFAULT_USER_EMAIL = 'teste@example.com'
DEFAULT_USER_PASSWORD = 'senha123'
DEFAULT_USER_NAME = 'Usuário Teste'

try:
    existing = user_repo.get_by_email(DEFAULT_USER_EMAIL)
    if not existing:
        user_repo.create_user(DEFAULT_USER_NAME, DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD)
        logger.info("Default user created: teste@example.com / senha123")
    else:
        logger.info("Default user already exists: teste@example.com")
except Exception as e:
    logger.error(f"Failed to ensure default user: {e}")


def _ensure_default_user():
    """Cria usuário padrão para desenvolvimento, se não existir."""
    try:
        default_email = os.getenv('DEFAULT_USER_EMAIL', 'teste@example.com')
        default_password = os.getenv('DEFAULT_USER_PASSWORD', 'senha123')
        if not user_repo.get_by_email(default_email):
            user_repo.create_user('Usuário Teste', default_email, default_password)
            logger.info("Default user created: %s", default_email)
        else:
            logger.info("Default user already exists: %s", default_email)
    except Exception as e:
        logger.error("Failed to ensure default user: %s", e)


@app.route('/register', methods=['POST'])
def register():
    """
    Registra novo usuário.
    
    Body JSON:
        {
            "name": "João Silva",
            "email": "joao@example.com",
            "password": "senha123"
        }
    
    Returns:
        201: {"user_id": 1, "message": "Usuário registrado com sucesso"}
        400: {"error": "Campos obrigatórios faltando"}
        409: {"error": "Email já cadastrado"}
    """
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ['name', 'email', 'password']):
            return jsonify({'error': 'Campos obrigatórios: name, email, password'}), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not name or not email or not password:
            return jsonify({'error': 'Campos não podem estar vazios'}), 400
        
        user_id = user_repo.create_user(name, email, password)
        
        return jsonify({
            'user_id': user_id,
            'message': 'Usuário registrado com sucesso'
        }), 201
    
    except ValueError as e:
        logger.warning(f"Registration error: {e}")
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/login', methods=['POST'])
def login():
    """
    Autentica usuário.
    
    Body JSON:
        {
            "email": "joao@example.com",
            "password": "senha123"
        }
    
    Returns:
        200: {"user_id": 1, "token": "uuid-token"}
        400: {"error": "Email e password obrigatórios"}
        401: {"error": "Email ou senha inválidos"}
    """
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ['email', 'password']):
            return jsonify({'error': 'Email e password obrigatórios'}), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        user = user_repo.get_by_email(email)
        
        if not user or not user.check_password(password):
            logger.warning(f"Failed login attempt for {email}")
            return jsonify({'error': 'Email ou senha inválidos'}), 401
        
        token = str(uuid.uuid4())
        
        return jsonify({
            'user_id': user.user_id,
            'token': token,
            'message': 'Login realizado com sucesso'
        }), 200
    
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    _ensure_default_user()
    app.run(host='0.0.0.0', port=5001, debug=False)
