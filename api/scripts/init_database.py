#!/usr/bin/env python3
"""
Script para inicializar o banco de dados.
"""
import os
import sys
import argparse

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import init_db, get_session, create_default_users
from app.config import get_config
import structlog

logger = structlog.get_logger()

def main():
    """Função principal para inicializar o banco de dados."""
    parser = argparse.ArgumentParser(description='Inicializar banco de dados')
    parser.add_argument('--env', default='development', 
                       choices=['development', 'production', 'testing'],
                       help='Ambiente de configuração')
    parser.add_argument('--create-users', action='store_true',
                       help='Criar usuários padrão')
    parser.add_argument('--reset', action='store_true',
                       help='Resetar banco de dados (cuidado!)')
    
    args = parser.parse_args()
    
    # Obtém configuração
    config = get_config(args.env)
    
    print(f"🗄️  Inicializando banco de dados...")
    print(f"📍 Ambiente: {args.env}")
    print(f"🔗 URL: {config.DATABASE_URL}")
    
    if args.reset:
        confirm = input("⚠️  ATENÇÃO: Isso irá apagar todos os dados! Continuar? (y/N): ")
        if confirm.lower() != 'y':
            print("❌ Operação cancelada")
            return
    
    try:
        # Inicializa o banco
        init_db(config.DATABASE_URL)
        print("✅ Banco de dados inicializado com sucesso")
        
        # Cria usuários padrão se solicitado
        if args.create_users:
            session = get_session(config.DATABASE_URL)
            create_default_users(session)
            session.close()
            print("✅ Usuários padrão criados")
        
        print("🎉 Inicialização concluída!")
        
    except Exception as e:
        logger.error("Erro ao inicializar banco de dados", error=str(e))
        print(f"❌ Erro: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main() 