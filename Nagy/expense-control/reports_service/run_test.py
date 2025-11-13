import os

# Ativa o ambiente virtual no script Python
venv_activator = os.path.join('c:\\Users\\joaov\\Downloads\\Nagy\\Nagy\\expense-control\\reports_service\\.venv', 'Scripts', 'activate_this.py')
with open(venv_activator) as f:
    exec(f.read(), {'__file__': venv_activator})

# Agora, com o venv ativado, importe e execute o teste
import subprocess

result = subprocess.run(
    ['python', 'test_system_report_generation.py'],
    capture_output=True,
    text=True,
    cwd='c:\\Users\\joaov\\Downloads\\Nagy\\Nagy\\expense-control\\reports_service'
)

print(result.stdout)
print(result.stderr)


