"""
Serviço de Relatórios (porta 5003).
"""
import os
from dotenv import load_dotenv
import logging
from flask import Flask, request, jsonify, Response
import requests
from report_generator import ReportGenerator

load_dotenv()
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

tx_service_url = os.getenv('TRANSACTIONS_URL', 'http://localhost:5002')

generator = ReportGenerator()


@app.route('/report', methods=['GET'])
def generate_report():
    """
    Gera relatório em PDF para um usuário e período.

    Query params:
        user_id (int) obrigatório
        start (str) opcional YYYY-MM-DD
        end (str) opcional YYYY-MM-DD

    Returns:
        application/pdf ou JSON de erro
    """
    try:
        user_id = request.args.get('user_id', type=int)
        start = request.args.get('start', '').strip()
        end = request.args.get('end', '').strip()

        if not user_id:
            return jsonify({'error': 'user_id é obrigatório'}), 400

        # Fetch transactions
        params = {'user_id': user_id}
        if start:
            params['start'] = start
        if end:
            params['end'] = end

        url = f"{tx_service_url}/transactions"
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            logger.warning(f"Erro ao obter transações: {resp.text}")
            return jsonify({'error': 'Falha ao consultar transações'}), 502

        data = resp.json()
        transactions = data.get('transactions', [])
        period_label = f"{start or '-'} a {end or '-'}"

        pdf_bytes = generator.generate_pdf(transactions, period_label)
        return Response(pdf_bytes, mimetype='application/pdf', headers={
            'Content-Disposition': 'attachment; filename="relatorio.pdf"'
        })
    except Exception as e:
        logger.error(f"Erro ao gerar relatório: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    # Em Docker, TRANSACTIONS_URL deve apontar para http://transactions_service:5002
    app.run(host='0.0.0.0', port=5003, debug=False)
