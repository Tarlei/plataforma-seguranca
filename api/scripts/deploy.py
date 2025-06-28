#!/usr/bin/env python3
"""
Script para Blue-Green Deployments.
"""
import os
import sys
import time
import subprocess
import argparse
import requests
import json
from pathlib import Path
from typing import Dict, List, Optional

class BlueGreenDeployer:
    """Gerenciador de Blue-Green Deployments."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.current_color = self.get_current_color()
        self.new_color = 'blue' if self.current_color == 'green' else 'green'
        
    def get_current_color(self) -> str:
        """Determina a cor atual do deployment."""
        try:
            # Verificar qual ambiente está ativo
            response = requests.get(f"{self.config['load_balancer_url']}/health")
            if response.status_code == 200:
                # Verificar headers ou resposta para determinar cor
                if 'blue' in response.headers.get('X-Environment', ''):
                    return 'blue'
                elif 'green' in response.headers.get('X-Environment', ''):
                    return 'green'
            
            # Fallback: verificar variável de ambiente
            return os.environ.get('CURRENT_ENVIRONMENT', 'blue')
            
        except Exception as e:
            print(f"Erro ao determinar cor atual: {e}")
            return 'blue'
    
    def deploy_new_environment(self) -> bool:
        """Deploy da nova versão no ambiente inativo."""
        try:
            print(f"🚀 Deployando nova versão no ambiente {self.new_color}...")
            
            # Build da nova imagem
            image_tag = f"security-platform-api:{self.new_color}-{int(time.time())}"
            build_cmd = [
                'docker', 'build', '-t', image_tag, '.'
            ]
            
            result = subprocess.run(build_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Erro no build: {result.stderr}")
                return False
            
            # Deploy no ambiente inativo
            deploy_cmd = [
                'docker-compose', '-f', f'docker-compose.{self.new_color}.yml',
                'up', '-d', '--force-recreate'
            ]
            
            result = subprocess.run(deploy_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Erro no deploy: {result.stderr}")
                return False
            
            print(f"✅ Deploy no ambiente {self.new_color} concluído")
            return True
            
        except Exception as e:
            print(f"❌ Erro no deploy: {e}")
            return False
    
    def health_check(self, environment: str) -> bool:
        """Verifica saúde do ambiente."""
        try:
            url = f"{self.config['load_balancer_url']}/health/{environment}"
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('status') == 'healthy'
            
            return False
            
        except Exception as e:
            print(f"❌ Erro no health check do ambiente {environment}: {e}")
            return False
    
    def wait_for_health(self, environment: str, max_attempts: int = 30) -> bool:
        """Aguarda até o ambiente estar saudável."""
        print(f"🔍 Aguardando saúde do ambiente {environment}...")
        
        for attempt in range(max_attempts):
            if self.health_check(environment):
                print(f"✅ Ambiente {environment} está saudável")
                return True
            
            print(f"⏳ Tentativa {attempt + 1}/{max_attempts}...")
            time.sleep(10)
        
        print(f"❌ Ambiente {environment} não ficou saudável após {max_attempts} tentativas")
        return False
    
    def switch_traffic(self) -> bool:
        """Muda o tráfego para o novo ambiente."""
        try:
            print(f"🔄 Mudando tráfego para ambiente {self.new_color}...")
            
            # Atualizar configuração do load balancer
            switch_cmd = [
                'curl', '-X', 'POST',
                f"{self.config['load_balancer_url']}/switch",
                '-H', 'Content-Type: application/json',
                '-d', json.dumps({'environment': self.new_color})
            ]
            
            result = subprocess.run(switch_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Erro ao mudar tráfego: {result.stderr}")
                return False
            
            # Aguardar propagação
            time.sleep(10)
            
            # Verificar se o switch foi bem-sucedido
            if self.get_current_color() == self.new_color:
                print(f"✅ Tráfego mudado para ambiente {self.new_color}")
                return True
            else:
                print(f"❌ Falha ao mudar tráfego")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao mudar tráfego: {e}")
            return False
    
    def rollback(self) -> bool:
        """Faz rollback para o ambiente anterior."""
        try:
            print(f"🔄 Fazendo rollback para ambiente {self.current_color}...")
            
            # Mudar tráfego de volta
            rollback_cmd = [
                'curl', '-X', 'POST',
                f"{self.config['load_balancer_url']}/switch",
                '-H', 'Content-Type: application/json',
                '-d', json.dumps({'environment': self.current_color})
            ]
            
            result = subprocess.run(rollback_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Erro no rollback: {result.stderr}")
                return False
            
            print(f"✅ Rollback concluído")
            return True
            
        except Exception as e:
            print(f"❌ Erro no rollback: {e}")
            return False
    
    def cleanup_old_environment(self) -> bool:
        """Remove o ambiente antigo."""
        try:
            print(f"🧹 Removendo ambiente {self.current_color}...")
            
            cleanup_cmd = [
                'docker-compose', '-f', f'docker-compose.{self.current_color}.yml',
                'down', '--volumes', '--remove-orphans'
            ]
            
            result = subprocess.run(cleanup_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"⚠️ Aviso no cleanup: {result.stderr}")
                return False
            
            print(f"✅ Cleanup concluído")
            return True
            
        except Exception as e:
            print(f"⚠️ Erro no cleanup: {e}")
            return False
    
    def deploy(self, auto_rollback: bool = True) -> bool:
        """Executa o deployment completo."""
        print(f"🚀 Iniciando Blue-Green Deployment")
        print(f"📊 Ambiente atual: {self.current_color}")
        print(f"🎯 Novo ambiente: {self.new_color}")
        
        # 1. Deploy no novo ambiente
        if not self.deploy_new_environment():
            print("❌ Falha no deploy do novo ambiente")
            return False
        
        # 2. Health check do novo ambiente
        if not self.wait_for_health(self.new_color):
            print("❌ Novo ambiente não está saudável")
            if auto_rollback:
                self.rollback()
            return False
        
        # 3. Mudar tráfego
        if not self.switch_traffic():
            print("❌ Falha ao mudar tráfego")
            if auto_rollback:
                self.rollback()
            return False
        
        # 4. Health check final
        if not self.health_check(self.new_color):
            print("❌ Ambiente não está saudável após switch")
            if auto_rollback:
                self.rollback()
            return False
        
        # 5. Cleanup do ambiente antigo
        self.cleanup_old_environment()
        
        print("🎉 Blue-Green Deployment concluído com sucesso!")
        return True

def load_config(config_file: str) -> Dict:
    """Carrega configuração do arquivo."""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Erro ao carregar configuração: {e}")
        return {}

def main():
    """Função principal."""
    parser = argparse.ArgumentParser(description="Blue-Green Deployment")
    parser.add_argument(
        '--config',
        default='deploy-config.json',
        help='Arquivo de configuração'
    )
    parser.add_argument(
        '--no-rollback',
        action='store_true',
        help='Desabilitar rollback automático'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Simular deployment sem executar'
    )
    
    args = parser.parse_args()
    
    # Carregar configuração
    config = load_config(args.config)
    if not config:
        sys.exit(1)
    
    # Criar deployer
    deployer = BlueGreenDeployer(config)
    
    if args.dry_run:
        print("🔍 DRY RUN - Simulando deployment...")
        print(f"Ambiente atual: {deployer.current_color}")
        print(f"Novo ambiente: {deployer.new_color}")
        print("✅ Simulação concluída")
        return
    
    # Executar deployment
    success = deployer.deploy(auto_rollback=not args.no_rollback)
    
    if success:
        print("✅ Deployment concluído com sucesso!")
        sys.exit(0)
    else:
        print("❌ Deployment falhou!")
        sys.exit(1)

if __name__ == "__main__":
    main() 