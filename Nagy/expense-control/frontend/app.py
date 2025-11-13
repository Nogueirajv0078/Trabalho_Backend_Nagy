import os
from dotenv import load_dotenv
import logging
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
import requests
from io import BytesIO

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

AUTH_URL = os.getenv('AUTH_URL', 'http://localhost:5001')
TX_URL = os.getenv('TX_URL', 'http://localhost:5002')
REPORTS_URL = os.getenv('REPORTS_URL', 'http://localhost:5003')


@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        try:
            resp = requests.post(f"{AUTH_URL}/login", json={'email': email, 'password': password}, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                session['user_id'] = data['user_id']
                session['token'] = data['token']
                flash('Login efetuado com sucesso', 'success')
                return redirect(url_for('index'))
            else:
                flash(resp.json().get('error', 'Falha no login'), 'danger')
        except Exception as e:
            logger.error(f"Erro de login: {e}")
            flash('Erro interno ao tentar logar', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/transactions', methods=['GET', 'POST'])
def transactions():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    if request.method == 'POST':
        payload = {
            'user_id': user_id,
            'type': request.form.get('type'),
            'amount': float(request.form.get('amount', 0) or 0),
            'category': request.form.get('category', '').strip(),
            'description': request.form.get('description', '').strip(),
            'date': request.form.get('date', '').strip(),
        }
        try:
            resp = requests.post(f"{TX_URL}/transactions", json=payload, timeout=10)
            if resp.status_code == 201:
                flash('Transação criada', 'success')
            else:
                flash(resp.json().get('error', 'Erro ao criar'), 'danger')
        except Exception as e:
            logger.error(f"Erro ao criar transação: {e}")
            flash('Erro interno', 'danger')
        return redirect(url_for('transactions'))

    # GET
    params = {'user_id': user_id}
    start = request.args.get('start', '').strip()
    end = request.args.get('end', '').strip()
    if start:
        params['start'] = start
    if end:
        params['end'] = end

    try:
        resp = requests.get(f"{TX_URL}/transactions", params=params, timeout=10)
        txs = resp.json().get('transactions', []) if resp.status_code == 200 else []
    except Exception as e:
        logger.error(f"Erro ao listar transações: {e}")
        txs = []

    return render_template('transactions.html', transactions=txs, start=start, end=end)


@app.route('/transactions/<int:tx_id>/delete', methods=['POST'])
def delete_transaction(tx_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        requests.delete(f"{TX_URL}/transactions/{tx_id}", timeout=10)
        flash('Transação removida', 'success')
    except Exception as e:
        logger.error(f"Erro ao remover transação: {e}")
        flash('Erro ao remover', 'danger')
    return redirect(url_for('transactions'))


@app.route('/report/download')
def download_report():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    start = request.args.get('start', '').strip()
    end = request.args.get('end', '').strip()

    params = {'user_id': user_id}
    if start:
        params['start'] = start
    if end:
        params['end'] = end

    try:
        resp = requests.get(f"{REPORTS_URL}/report", params=params, timeout=20)
        if resp.status_code == 200:
            return send_file(BytesIO(resp.content), download_name='relatorio.pdf', as_attachment=True)
        else:
            flash('Falha ao gerar relatório', 'danger')
    except Exception as e:
        logger.error(f"Erro ao baixar relatório: {e}")
        flash('Erro interno', 'danger')
    return redirect(url_for('transactions'))


@app.route('/health')
def health():
    return {'status': 'ok'}, 200


if __name__ == '__main__':
    # Em Docker, as URLs devem apontar para os nomes dos serviços
    app.run(host='0.0.0.0', port=5000, debug=False)
