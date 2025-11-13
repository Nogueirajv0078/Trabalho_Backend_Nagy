"""
Configuração de testes para reports_service.
"""
import pytest
from report_generator import ReportGenerator


@pytest.fixture
def generator():
    return ReportGenerator("Relatório Teste")
