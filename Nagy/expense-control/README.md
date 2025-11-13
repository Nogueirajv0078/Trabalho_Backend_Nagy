# Expense Control (Microsserviços)

Sistema de controle de despesas pessoais com 4 microsserviços em Flask e SQLite.

- auth_service (porta 5001): cadastro e login de usuários
- transactions_service (porta 5002): CRUD de transações
- reports_service (porta 5003): geração de relatório PDF
- frontend (porta 5000): interface web simples (Bootstrap)

## Requisitos
- Python 3.10+
- Pip atualizado: `python -m pip install --upgrade pip`

## Execução local (sem Docker)
As variáveis de ambiente são lidas de um arquivo `.env` em cada serviço (via `python-dotenv`). Exemplos estão em `.env.example`.

Abra 4 terminais e execute os serviços:

1) auth_service
```bash
cd auth_service
pip install -r requirements.txt
python app.py
```

2) transactions_service
```bash
cd transactions_service
pip install -r requirements.txt
python seed.py  # opcional
python app.py
```

3) reports_service
```bash
cd reports_service
pip install -r requirements.txt
# Linux/macOS:
#   export TRANSACTIONS_URL=http://localhost:5002
# Windows PowerShell:
#   $env:TRANSACTIONS_URL="http://localhost:5002"
# Ou crie um arquivo .env baseado em .env.example
python app.py
```

4) frontend
```bash
cd frontend
pip install -r requirements.txt
# Linux/macOS:
#   export AUTH_URL=http://localhost:5001
#   export TX_URL=http://localhost:5002
#   export REPORTS_URL=http://localhost:5003
# Windows PowerShell:
#   $env:AUTH_URL="http://localhost:5001"
#   $env:TX_URL="http://localhost:5002"
#   $env:REPORTS_URL="http://localhost:5003"
# Ou crie um arquivo .env baseado em .env.example
python app.py
```

Acesse: http://localhost:5000

## Exemplos (curl)

- Registrar usuário:
```bash
curl -s -X POST http://localhost:5001/register \
  -H 'Content-Type: application/json' \
  -d '{"name":"João Silva","email":"joao@example.com","password":"senha123"}'
```

- Login:
```bash
curl -s -X POST http://localhost:5001/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"joao@example.com","password":"senha123"}'
```

- Criar transação:
```bash
curl -s -X POST 'http://localhost:5002/transactions' \
  -H 'Content-Type: application/json' \
  -d '{"user_id":1,"type":"expense","amount":50.0,"category":"Alimentação","description":"Almoço","date":"2024-01-15"}'
```

- Listar transações:
```bash
curl -s 'http://localhost:5002/transactions?user_id=1'
```

- Baixar relatório PDF:
```bash
curl -L -o relatorio.pdf 'http://localhost:5003/report?user_id=1&start=2024-01-01&end=2024-12-31'
```

## Testes
Rode os testes de cada serviço:
```bash
cd auth_service && pytest -q
cd ../transactions_service && pytest -q
cd ../reports_service && pytest -q
```

## Notas de Arquitetura
- Comunicação via HTTP REST (Flask)
- Persistência com SQLite (um arquivo por serviço)
- Padrões: modelos POO (`User`, `Transaction`), repositórios DAO, `ReportGenerator`
- Tratamento de erros com respostas JSON padronizadas (400/404/500) e logging básico
- Frontend utiliza Jinja + Bootstrap, sem JS complexo

## Variáveis de Ambiente
- reports_service: `TRANSACTIONS_URL` (default `http://localhost:5002`)
- frontend: `AUTH_URL`, `TX_URL`, `REPORTS_URL`, `SECRET_KEY` (defaults localhost/dev)

> Observação: Toda a configuração de Docker foi removida. Use execução local conforme instruções acima.
