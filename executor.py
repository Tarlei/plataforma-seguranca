#!/usr/bin/env python3
"""
Plataforma de Cibersegurança - Executor Python
Versão 3.0 - Enterprise Edition

Este script gerencia a execução da plataforma de cibersegurança,
incluindo backend, frontend e aplicação desktop.
"""

import os
import sys
import time
import json
import subprocess
import threading
import psutil
import requests
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('executor.log'),
        logging.StreamHandler()
    ]
)

class SecurityPlatformExecutor:
    """Executor principal da plataforma de cibersegurança"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config = {
            'backend_port': 5000,
            'frontend_port': 3000,
            'desktop_app': 'desktop_app',
            'backend_app': 'api',
            'frontend_app': 'frontend',
            'log_file': 'executor.log'
        }
        
        self.processes = {}
        self.running = False
        
        # Cores para output
        self.colors = {
            'success': '\033[92m',
            'error': '\033[91m',
            'warning': '\033[93m',
            'info': '\033[94m',
            'header': '\033[95m',
            'reset': '\033[0m'
        }
    
    def print_colored(self, message: str, color: str = 'info'):
        """Imprime mensagem colorida"""
        color_code = self.colors.get(color, self.colors['info'])
        print(f"{color_code}{message}{self.colors['reset']}")
    
    def log(self, message: str, level: str = 'INFO'):
        """Registra log"""
        logging.log(getattr(logging, level), message)
        self.print_colored(f"[{level}] {message}", 'info' if level == 'INFO' else level.lower())
    
    def check_dependencies(self) -> bool:
        """Verifica se todas as dependências estão instaladas"""
        self.log("Verificando dependências...")
        
        dependencies = {
            'Python': self._check_python(),
            'Node.js': self._check_nodejs(),
            'npm': self._check_npm(),
            'Git': self._check_git()
        }
        
        all_installed = all(dependencies.values())
        
        for dep, installed in dependencies.items():
            status = "✓" if installed else "✗"
            color = 'success' if installed else 'error'
            self.print_colored(f"{status} {dep}", color)
        
        return all_installed
    
    def _check_python(self) -> bool:
        """Verifica se Python está instalado"""
        try:
            result = subprocess.run([sys.executable, '--version'], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def _check_nodejs(self) -> bool:
        """Verifica se Node.js está instalado"""
        try:
            result = subprocess.run(['node', '--version'], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def _check_npm(self) -> bool:
        """Verifica se npm está instalado"""
        try:
            result = subprocess.run(['npm', '--version'], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def _check_git(self) -> bool:
        """Verifica se Git está instalado"""
        try:
            result = subprocess.run(['git', '--version'], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def check_integrity(self) -> bool:
        """Verifica integridade dos arquivos"""
        self.log("Verificando integridade dos arquivos...")
        
        critical_files = [
            'api/app/main.py',
            'frontend/package.json',
            'desktop_app/package.json',
            'docs/PLANO_CONTINUACAO.md'
        ]
        
        security_modules = [
            'api/app/zero_trust.py',
            'api/app/threat_intelligence.py',
            'api/app/security_automation.py',
            'api/app/compliance_monitoring.py',
            'api/app/analytics_dashboard.py',
            'api/app/data_warehouse.py',
            'api/app/reporting_system.py',
            'api/app/ai_engine.py',
            'api/app/behavioral_analysis.py',
            'api/app/enterprise_integration.py'
        ]
        
        all_files = critical_files + security_modules
        missing_files = []
        
        for file_path in all_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                self.print_colored(f"✓ {file_path}", 'success')
            else:
                self.print_colored(f"✗ {file_path}", 'error')
                missing_files.append(file_path)
        
        if missing_files:
            self.log(f"Arquivos faltando: {len(missing_files)}", 'WARNING')
            return False
        
        self.log("Integridade verificada com sucesso", 'INFO')
        return True
    
    def is_port_in_use(self, port: int) -> bool:
        """Verifica se uma porta está em uso"""
        try:
            with requests.get(f"http://localhost:{port}", timeout=1) as response:
                return True
        except:
            return False
    
    def is_process_running(self, process_name: str) -> bool:
        """Verifica se um processo está rodando"""
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if process_name.lower() in proc.info['name'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return False
    
    def start_backend(self) -> bool:
        """Inicia o backend"""
        self.log("Iniciando backend...")
        
        if not self.check_dependencies():
            self.log("Dependências não atendidas", 'ERROR')
            return False
        
        backend_path = self.project_root / self.config['backend_app']
        if not backend_path.exists():
            self.log("Diretório do backend não encontrado", 'ERROR')
            return False
        
        if self.is_port_in_use(self.config['backend_port']):
            self.log(f"Porta {self.config['backend_port']} já está em uso", 'WARNING')
            return False
        
        try:
            # Instalar dependências Python se necessário
            requirements_file = backend_path / 'requirements.txt'
            if requirements_file.exists():
                self.log("Instalando dependências Python...")
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                             cwd=backend_path, check=True)
            
            # Iniciar backend
            process = subprocess.Popen(
                [sys.executable, 'app/main.py'],
                cwd=backend_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes['backend'] = process
            self.log(f"Backend iniciado (PID: {process.pid})", 'INFO')
            
            # Aguardar inicialização
            time.sleep(3)
            
            if self.is_port_in_use(self.config['backend_port']):
                self.log("Backend iniciado com sucesso", 'INFO')
                return True
            else:
                self.log("Backend não conseguiu inicializar", 'ERROR')
                return False
                
        except Exception as e:
            self.log(f"Erro ao iniciar backend: {e}", 'ERROR')
            return False
    
    def start_frontend(self) -> bool:
        """Inicia o frontend"""
        self.log("Iniciando frontend...")
        
        if not self.check_dependencies():
            self.log("Dependências não atendidas", 'ERROR')
            return False
        
        frontend_path = self.project_root / self.config['frontend_app']
        if not frontend_path.exists():
            self.log("Diretório do frontend não encontrado", 'ERROR')
            return False
        
        if self.is_port_in_use(self.config['frontend_port']):
            self.log(f"Porta {self.config['frontend_port']} já está em uso", 'WARNING')
            return False
        
        try:
            # Instalar dependências se necessário
            node_modules = frontend_path / 'node_modules'
            if not node_modules.exists():
                self.log("Instalando dependências do frontend...")
                subprocess.run(['npm', 'install'], cwd=frontend_path, check=True)
            
            # Iniciar frontend
            process = subprocess.Popen(
                ['npm', 'start'],
                cwd=frontend_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes['frontend'] = process
            self.log(f"Frontend iniciado (PID: {process.pid})", 'INFO')
            
            # Aguardar inicialização
            time.sleep(5)
            
            if self.is_port_in_use(self.config['frontend_port']):
                self.log("Frontend iniciado com sucesso", 'INFO')
                return True
            else:
                self.log("Frontend não conseguiu inicializar", 'ERROR')
                return False
                
        except Exception as e:
            self.log(f"Erro ao iniciar frontend: {e}", 'ERROR')
            return False
    
    def start_desktop_app(self) -> bool:
        """Inicia a aplicação desktop"""
        self.log("Iniciando aplicação desktop...")
        
        if not self.check_dependencies():
            self.log("Dependências não atendidas", 'ERROR')
            return False
        
        desktop_path = self.project_root / self.config['desktop_app']
        if not desktop_path.exists():
            self.log("Diretório da aplicação desktop não encontrado", 'ERROR')
            return False
        
        try:
            # Instalar dependências se necessário
            node_modules = desktop_path / 'node_modules'
            if not node_modules.exists():
                self.log("Instalando dependências do desktop...")
                subprocess.run(['npm', 'install'], cwd=desktop_path, check=True)
            
            # Iniciar aplicação desktop
            process = subprocess.Popen(
                ['npm', 'start'],
                cwd=desktop_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes['desktop'] = process
            self.log(f"Aplicação desktop iniciada (PID: {process.pid})", 'INFO')
            
            # Aguardar inicialização
            time.sleep(3)
            
            if self.is_process_running('electron'):
                self.log("Aplicação desktop iniciada com sucesso", 'INFO')
                return True
            else:
                self.log("Aplicação desktop não conseguiu inicializar", 'ERROR')
                return False
                
        except Exception as e:
            self.log(f"Erro ao iniciar aplicação desktop: {e}", 'ERROR')
            return False
    
    def stop_all_services(self):
        """Para todos os serviços"""
        self.log("Parando todos os serviços...")
        
        # Parar processos gerenciados
        for name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                self.log(f"Processo {name} parado", 'INFO')
            except subprocess.TimeoutExpired:
                process.kill()
                self.log(f"Processo {name} forçado a parar", 'WARNING')
            except Exception as e:
                self.log(f"Erro ao parar processo {name}: {e}", 'ERROR')
        
        self.processes.clear()
        
        # Parar processos por nome
        process_names = ['python', 'node', 'electron']
        for proc_name in process_names:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc_name.lower() in proc.info['name'].lower():
                        proc.terminate()
                        self.log(f"Processo {proc.info['name']} parado", 'INFO')
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        
        self.log("Todos os serviços foram parados", 'INFO')
    
    def show_status(self):
        """Mostra status dos serviços"""
        self.log("Verificando status dos serviços...")
        
        self.print_colored("\n=== STATUS DOS SERVIÇOS ===", 'header')
        
        # Status do Backend
        if self.is_port_in_use(self.config['backend_port']):
            self.print_colored(f"✓ Backend rodando na porta {self.config['backend_port']}", 'success')
        else:
            self.print_colored("✗ Backend não está rodando", 'error')
        
        # Status do Frontend
        if self.is_port_in_use(self.config['frontend_port']):
            self.print_colored(f"✓ Frontend rodando na porta {self.config['frontend_port']}", 'success')
        else:
            self.print_colored("✗ Frontend não está rodando", 'error')
        
        # Status da aplicação Desktop
        if self.is_process_running('electron'):
            self.print_colored("✓ Aplicação desktop rodando", 'success')
        else:
            self.print_colored("✗ Aplicação desktop não está rodando", 'error')
        
        self.print_colored("\n=== DEPENDÊNCIAS ===", 'header')
        if self.check_dependencies():
            self.print_colored("✓ Todas as dependências estão instaladas", 'success')
        else:
            self.print_colored("✗ Algumas dependências estão faltando", 'error')
        
        self.print_colored("\n=== INTEGRIDADE ===", 'header')
        if self.check_integrity():
            self.print_colored("✓ Integridade dos arquivos verificada", 'success')
        else:
            self.print_colored("✗ Problemas de integridade detectados", 'error')
    
    def show_menu(self):
        """Mostra menu principal"""
        while True:
            self.print_colored("\n" + "="*40, 'header')
            self.print_colored("    PLATAFORMA DE CIBERSEGURANÇA", 'header')
            self.print_colored("    Executor Python v3.0", 'header')
            self.print_colored("="*40, 'header')
            self.print_colored("\nEscolha uma opção:", 'info')
            self.print_colored("\n[1] Iniciar Aplicação Desktop (Recomendado)", 'info')
            self.print_colored("[2] Iniciar Backend + Frontend Web", 'info')
            self.print_colored("[3] Iniciar Apenas Backend", 'info')
            self.print_colored("[4] Verificar Status dos Serviços", 'info')
            self.print_colored("[5] Parar Todos os Serviços", 'info')
            self.print_colored("[6] Instalar Dependências", 'info')
            self.print_colored("[7] Verificar Integridade", 'info')
            self.print_colored("[8] Sair", 'info')
            self.print_colored("\n")
            
            try:
                choice = input("Digite sua escolha (1-8): ").strip()
                
                if choice == "1":
                    self.start_desktop_app()
                elif choice == "2":
                    if self.start_backend():
                        time.sleep(3)
                        self.start_frontend()
                elif choice == "3":
                    self.start_backend()
                elif choice == "4":
                    self.show_status()
                elif choice == "5":
                    self.stop_all_services()
                elif choice == "6":
                    self.log("Executando instalação...")
                    subprocess.run([str(self.project_root / "install_all.bat")])
                elif choice == "7":
                    self.check_integrity()
                elif choice == "8":
                    self.log("Encerrando executor...")
                    self.stop_all_services()
                    break
                else:
                    self.print_colored("Opção inválida!", 'error')
                
                if choice != "8":
                    input("\nPressione Enter para continuar...")
                    
            except KeyboardInterrupt:
                self.log("Interrompido pelo usuário", 'WARNING')
                self.stop_all_services()
                break
            except Exception as e:
                self.log(f"Erro: {e}", 'ERROR')
                input("\nPressione Enter para continuar...")

def main():
    """Função principal"""
    executor = SecurityPlatformExecutor()
    
    if len(sys.argv) > 1:
        action = sys.argv[1].lower()
        
        if action == "desktop":
            executor.start_desktop_app()
        elif action == "backend":
            executor.start_backend()
        elif action == "frontend":
            executor.start_frontend()
        elif action == "web":
            if executor.start_backend():
                time.sleep(3)
                executor.start_frontend()
        elif action == "stop":
            executor.stop_all_services()
        elif action == "status":
            executor.show_status()
        elif action == "integrity":
            executor.check_integrity()
        elif action == "install":
            subprocess.run([str(executor.project_root / "install_all.bat")])
        else:
            executor.log(f"Ação desconhecida: {action}", 'ERROR')
            executor.show_menu()
    else:
        executor.show_menu()

if __name__ == "__main__":
    main() 