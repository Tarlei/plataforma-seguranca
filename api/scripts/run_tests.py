#!/usr/bin/env python3
"""
Script para executar testes da aplicação.
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path

def run_command(command, cwd=None):
    """Executa um comando e retorna o resultado."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True
        )
        print(f"✅ {command}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"Erro: {e.stderr}")
        return None

def run_linting():
    """Executa linting do código."""
    print("\n🔍 Executando linting...")
    
    # Flake8
    run_command("flake8 app/ tests/ --max-line-length=88 --count --show-source --statistics")
    
    # Black check
    run_command("black --check app/ tests/ --line-length=88")
    
    # isort check
    run_command("isort --check-only app/ tests/")

def run_security_checks():
    """Executa verificações de segurança."""
    print("\n🔒 Executando verificações de segurança...")
    
    # Bandit
    run_command("bandit -r app/ -f json -o bandit-report.json")
    
    # Safety
    run_command("safety check --json --output safety-report.json")

def run_tests(test_type="all", coverage=True):
    """Executa testes."""
    print(f"\n🧪 Executando testes ({test_type})...")
    
    cmd = "pytest"
    
    if test_type == "unit":
        cmd += " -m unit"
    elif test_type == "integration":
        cmd += " -m integration"
    elif test_type == "auth":
        cmd += " -m auth"
    elif test_type == "fraud":
        cmd += " -m fraud"
    elif test_type == "blockchain":
        cmd += " -m blockchain"
    elif test_type == "vulnerability":
        cmd += " -m vulnerability"
    
    if coverage:
        cmd += " --cov=app --cov-report=term-missing --cov-report=html --cov-report=xml"
    
    result = run_command(cmd)
    
    if result:
        print("✅ Testes executados com sucesso!")
    else:
        print("❌ Alguns testes falharam!")
        sys.exit(1)

def main():
    """Função principal."""
    parser = argparse.ArgumentParser(description="Executa testes da aplicação")
    parser.add_argument(
        "--type",
        choices=["all", "unit", "integration", "auth", "fraud", "blockchain", "vulnerability"],
        default="all",
        help="Tipo de teste a executar"
    )
    parser.add_argument(
        "--no-lint",
        action="store_true",
        help="Pular linting"
    )
    parser.add_argument(
        "--no-security",
        action="store_true",
        help="Pular verificações de segurança"
    )
    parser.add_argument(
        "--no-coverage",
        action="store_true",
        help="Não gerar relatório de cobertura"
    )
    
    args = parser.parse_args()
    
    # Muda para o diretório da API
    api_dir = Path(__file__).parent.parent
    os.chdir(api_dir)
    
    print("🚀 Iniciando execução de testes...")
    
    # Linting
    if not args.no_lint:
        run_linting()
    
    # Verificações de segurança
    if not args.no_security:
        run_security_checks()
    
    # Testes
    run_tests(args.type, not args.no_coverage)
    
    print("\n🎉 Execução concluída!")

if __name__ == "__main__":
    main() 