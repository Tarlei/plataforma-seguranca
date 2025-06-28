#!/usr/bin/env python3
"""
Monitor de Processos - Plataforma de Cibersegurança
Detecta e previne loops infinitos e processos órfãos
"""

import os
import sys
import time
import psutil
import tempfile
import json
import logging
from datetime import datetime
from pathlib import Path

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('process_monitor.log'),
        logging.StreamHandler()
    ]
)

class ProcessMonitor:
    """Monitor de processos da plataforma de cibersegurança"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.lock_files = {
            'desktop': Path(tempfile.gettempdir()) / 'cybersecurity-platform.lock',
            'portable': Path(tempfile.gettempdir()) / 'cybersecurity_portable.lock'
        }
        self.monitor_config = {
            'max_cpu_percent': 80.0,
            'max_memory_percent': 80.0,
            'max_process_count': 10,
            'check_interval': 30,  # segundos
            'max_runtime': 3600,   # 1 hora
            'auto_cleanup': True
        }
        self.process_history = {}
        
    def check_lock_files(self):
        """Verifica arquivos de lock e remove os órfãos"""
        for lock_type, lock_file in self.lock_files.items():
            if lock_file.exists():
                try:
                    with open(lock_file, 'r') as f:
                        pid = int(f.read().strip())
                    
                    # Verificar se o processo ainda está rodando
                    if psutil.pid_exists(pid):
                        logging.info(f"Arquivo de lock {lock_type} válido (PID: {pid})")
                    else:
                        logging.warning(f"Processo órfão detectado, removendo lock {lock_type} (PID: {pid})")
                        lock_file.unlink()
                        
                except (ValueError, IOError) as e:
                    logging.error(f"Erro ao ler arquivo de lock {lock_type}: {e}")
                    lock_file.unlink()
            else:
                logging.debug(f"Arquivo de lock {lock_type} não encontrado")
    
    def find_platform_processes(self):
        """Encontra todos os processos relacionados à plataforma"""
        platform_processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent']):
            try:
                proc_info = proc.info
                
                # Verificar se é um processo da plataforma
                if self._is_platform_process(proc_info):
                    platform_processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'cmdline': ' '.join(proc_info['cmdline']) if proc_info['cmdline'] else '',
                        'cpu_percent': proc_info['cpu_percent'],
                        'memory_percent': proc_info['memory_percent'],
                        'create_time': proc.create_time(),
                        'runtime': time.time() - proc.create_time()
                    })
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return platform_processes
    
    def _is_platform_process(self, proc_info):
        """Verifica se um processo pertence à plataforma"""
        name = proc_info['name'].lower()
        cmdline = ' '.join(proc_info['cmdline']).lower() if proc_info['cmdline'] else ''
        
        # Processos Python relacionados
        if name == 'python.exe' and any(keyword in cmdline for keyword in [
            'main.py', 'executor.py', 'cybersecurity', 'api', 'app'
        ]):
            return True
        
        # Processos Node.js relacionados
        if name == 'node.exe' and any(keyword in cmdline for keyword in [
            'npm', 'start', 'desktop_app', 'frontend'
        ]):
            return True
        
        # Aplicação Electron
        if name == 'electron.exe':
            return True
        
        return False
    
    def detect_anomalies(self, processes):
        """Detecta anomalias nos processos"""
        anomalies = []
        
        for proc in processes:
            # Verificar uso excessivo de CPU
            if proc['cpu_percent'] > self.monitor_config['max_cpu_percent']:
                anomalies.append({
                    'type': 'high_cpu',
                    'pid': proc['pid'],
                    'value': proc['cpu_percent'],
                    'threshold': self.monitor_config['max_cpu_percent']
                })
            
            # Verificar uso excessivo de memória
            if proc['memory_percent'] > self.monitor_config['max_memory_percent']:
                anomalies.append({
                    'type': 'high_memory',
                    'pid': proc['pid'],
                    'value': proc['memory_percent'],
                    'threshold': self.monitor_config['max_memory_percent']
                })
            
            # Verificar tempo de execução excessivo
            if proc['runtime'] > self.monitor_config['max_runtime']:
                anomalies.append({
                    'type': 'long_runtime',
                    'pid': proc['pid'],
                    'value': proc['runtime'],
                    'threshold': self.monitor_config['max_runtime']
                })
        
        # Verificar número excessivo de processos
        if len(processes) > self.monitor_config['max_process_count']:
            anomalies.append({
                'type': 'too_many_processes',
                'value': len(processes),
                'threshold': self.monitor_config['max_process_count']
            })
        
        return anomalies
    
    def cleanup_orphaned_processes(self):
        """Remove processos órfãos"""
        cleaned = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                proc_info = proc.info
                
                if self._is_platform_process(proc_info):
                    # Verificar se o processo está respondendo
                    try:
                        proc.status()
                    except psutil.NoSuchProcess:
                        continue
                    
                    # Verificar se o processo está travado
                    if proc.status() == psutil.STATUS_ZOMBIE:
                        logging.warning(f"Processo zumbi detectado (PID: {proc_info['pid']})")
                        try:
                            proc.terminate()
                            cleaned.append(proc_info['pid'])
                        except psutil.NoSuchProcess:
                            pass
                    
                    # Verificar se o processo está usando recursos excessivos
                    try:
                        cpu_percent = proc.cpu_percent()
                        if cpu_percent > 90:  # CPU muito alta
                            logging.warning(f"Processo com CPU alta detectado (PID: {proc_info['pid']}, CPU: {cpu_percent}%)")
                            proc.terminate()
                            cleaned.append(proc_info['pid'])
                    except psutil.NoSuchProcess:
                        pass
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return cleaned
    
    def generate_report(self, processes, anomalies, cleaned):
        """Gera relatório de monitoramento"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_processes': len(processes),
            'anomalies': len(anomalies),
            'cleaned_processes': len(cleaned),
            'processes': processes,
            'anomalies_details': anomalies,
            'cleaned_pids': cleaned
        }
        
        # Salvar relatório
        report_file = self.project_root / 'monitor_report.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return report
    
    def monitor_once(self):
        """Executa uma verificação de monitoramento"""
        logging.info("Iniciando verificação de monitoramento...")
        
        # Verificar arquivos de lock
        self.check_lock_files()
        
        # Encontrar processos da plataforma
        processes = self.find_platform_processes()
        logging.info(f"Encontrados {len(processes)} processos da plataforma")
        
        # Detectar anomalias
        anomalies = self.detect_anomalies(processes)
        if anomalies:
            logging.warning(f"Detectadas {len(anomalies)} anomalias")
            for anomaly in anomalies:
                logging.warning(f"Anomalia: {anomaly}")
        
        # Limpar processos órfãos se habilitado
        cleaned = []
        if self.monitor_config['auto_cleanup']:
            cleaned = self.cleanup_orphaned_processes()
            if cleaned:
                logging.info(f"Limpos {len(cleaned)} processos órfãos")
        
        # Gerar relatório
        report = self.generate_report(processes, anomalies, cleaned)
        
        return report
    
    def start_monitoring(self, duration=None):
        """Inicia monitoramento contínuo"""
        logging.info("Iniciando monitoramento contínuo...")
        
        start_time = time.time()
        
        try:
            while True:
                # Verificar se deve parar
                if duration and (time.time() - start_time) > duration:
                    logging.info("Duração de monitoramento atingida, parando...")
                    break
                
                # Executar verificação
                self.monitor_once()
                
                # Aguardar próximo ciclo
                time.sleep(self.monitor_config['check_interval'])
                
        except KeyboardInterrupt:
            logging.info("Monitoramento interrompido pelo usuário")
        except Exception as e:
            logging.error(f"Erro durante monitoramento: {e}")
        finally:
            logging.info("Monitoramento finalizado")

def main():
    """Função principal"""
    monitor = ProcessMonitor()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "once":
            # Executar verificação única
            report = monitor.monitor_once()
            print(f"Verificação concluída: {report['total_processes']} processos, {report['anomalies']} anomalias")
            
        elif command == "monitor":
            # Iniciar monitoramento contínuo
            duration = int(sys.argv[2]) if len(sys.argv) > 2 else None
            monitor.start_monitoring(duration)
            
        elif command == "cleanup":
            # Limpar processos órfãos
            cleaned = monitor.cleanup_orphaned_processes()
            print(f"Processos limpos: {len(cleaned)}")
            
        elif command == "report":
            # Gerar relatório
            processes = monitor.find_platform_processes()
            anomalies = monitor.detect_anomalies(processes)
            report = monitor.generate_report(processes, anomalies, [])
            print(f"Relatório gerado: monitor_report.json")
            
        else:
            print("Comandos disponíveis:")
            print("  once     - Executar verificação única")
            print("  monitor  - Iniciar monitoramento contínuo")
            print("  cleanup  - Limpar processos órfãos")
            print("  report   - Gerar relatório")
    else:
        # Executar verificação única por padrão
        report = monitor.monitor_once()
        print(f"Verificação concluída: {report['total_processes']} processos, {report['anomalies']} anomalias")

if __name__ == "__main__":
    main() 