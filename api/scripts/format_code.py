#!/usr/bin/env python3
"""
Script para formatação de código.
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

def format_code():
    """Formata o código usando Black e isort."""
    print("🎨 Formatando código...")
    
    # Black
    run_command("black app/ tests/ --line-length=88")
    
    # isort
    run_command("isort app/ tests/")

def check_format():
    """Verifica se o código está formatado corretamente."""
    print("🔍 Verificando formatação...")
    
    # Black check
    result = run_command("black --check app/ tests/ --line-length=88")
    
    # isort check
    result2 = run_command("isort --check-only app/ tests/")
    
    if result and result2:
        print("✅ Código está formatado corretamente!")
        return True
    else:
        print("❌ Código precisa ser formatado!")
        return False

def main():
    """Função principal."""
    parser = argparse.ArgumentParser(description="Formata código da aplicação")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Apenas verificar formatação (não modificar)"
    )
    
    args = parser.parse_args()
    
    # Muda para o diretório da API
    api_dir = Path(__file__).parent.parent
    os.chdir(api_dir)
    
    if args.check:
        success = check_format()
        sys.exit(0 if success else 1)
    else:
        format_code()
        print("\n🎉 Formatação concluída!")

if __name__ == "__main__":
    main() 