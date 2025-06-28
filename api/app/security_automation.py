"""
Security Automation Module
Automação de resposta a incidentes de segurança
"""

import time
import json
import threading
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class IncidentSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class IncidentStatus(Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    CONTAINED = "contained"
    RESOLVED = "resolved"
    CLOSED = "closed"

class SecurityIncident:
    """Representa um incidente de segurança"""
    
    def __init__(self, incident_id: str, title: str, description: str, severity: IncidentSeverity):
        self.incident_id = incident_id
        self.title = title
        self.description = description
        self.severity = severity
        self.status = IncidentStatus.OPEN
        self.created_at = time.time()
        self.updated_at = time.time()
        self.evidence = []
        self.actions_taken = []
        self.assigned_to = None
        self.resolution_time = None
        self.tags = []

class SecurityAutomation:
    """Sistema de automação de segurança"""
    
    def __init__(self):
        self.incidents = {}
        self.playbooks = {}
        self.automation_rules = []
        self.response_actions = {}
        self.lock = threading.RLock()
        
        # Carregar playbooks padrão
        self._load_default_playbooks()
        self._load_automation_rules()
    
    def _load_default_playbooks(self):
        """Carrega playbooks padrão de resposta"""
        self.playbooks = {
            'brute_force_attack': {
                'name': 'Brute Force Attack Response',
                'steps': [
                    {
                        'name': 'Block IP',
                        'action': 'block_ip',
                        'parameters': {'duration': 3600}
                    },
                    {
                        'name': 'Increase Monitoring',
                        'action': 'increase_monitoring',
                        'parameters': {'level': 'high'}
                    },
                    {
                        'name': 'Notify Security Team',
                        'action': 'notify_team',
                        'parameters': {'team': 'security', 'priority': 'high'}
                    }
                ]
            },
            'sql_injection_attempt': {
                'name': 'SQL Injection Response',
                'steps': [
                    {
                        'name': 'Block IP',
                        'action': 'block_ip',
                        'parameters': {'duration': 7200}
                    },
                    {
                        'name': 'Log Incident',
                        'action': 'log_incident',
                        'parameters': {'category': 'sql_injection'}
                    },
                    {
                        'name': 'Scan for Vulnerabilities',
                        'action': 'vulnerability_scan',
                        'parameters': {'target': 'affected_endpoint'}
                    }
                ]
            },
            'ddos_attack': {
                'name': 'DDoS Attack Response',
                'steps': [
                    {
                        'name': 'Enable DDoS Protection',
                        'action': 'enable_ddos_protection',
                        'parameters': {'level': 'maximum'}
                    },
                    {
                        'name': 'Scale Infrastructure',
                        'action': 'scale_infrastructure',
                        'parameters': {'scale_factor': 2}
                    },
                    {
                        'name': 'Notify ISP',
                        'action': 'notify_isp',
                        'parameters': {'priority': 'urgent'}
                    }
                ]
            },
            'data_breach': {
                'name': 'Data Breach Response',
                'steps': [
                    {
                        'name': 'Isolate Affected Systems',
                        'action': 'isolate_systems',
                        'parameters': {'systems': 'affected'}
                    },
                    {
                        'name': 'Preserve Evidence',
                        'action': 'preserve_evidence',
                        'parameters': {'retention': 'forensic'}
                    },
                    {
                        'name': 'Notify Legal Team',
                        'action': 'notify_legal',
                        'parameters': {'priority': 'critical'}
                    },
                    {
                        'name': 'Assess Data Impact',
                        'action': 'assess_data_impact',
                        'parameters': {'scope': 'full'}
                    }
                ]
            }
        }
    
    def _load_automation_rules(self):
        """Carrega regras de automação"""
        self.automation_rules = [
            {
                'name': 'High Threat Score',
                'condition': lambda data: data.get('threat_score', 0) > 80,
                'action': 'create_incident',
                'parameters': {
                    'title': 'High Threat Score Detected',
                    'severity': IncidentSeverity.HIGH,
                    'playbook': 'high_threat_response'
                }
            },
            {
                'name': 'Multiple Failed Logins',
                'condition': lambda data: data.get('failed_logins', 0) > 5,
                'action': 'create_incident',
                'parameters': {
                    'title': 'Multiple Failed Login Attempts',
                    'severity': IncidentSeverity.MEDIUM,
                    'playbook': 'brute_force_attack'
                }
            },
            {
                'name': 'Suspicious File Upload',
                'condition': lambda data: data.get('file_type') in ['exe', 'bat', 'sh'],
                'action': 'create_incident',
                'parameters': {
                    'title': 'Suspicious File Upload Detected',
                    'severity': IncidentSeverity.HIGH,
                    'playbook': 'malware_response'
                }
            }
        ]
    
    def create_incident(self, title: str, description: str, severity: IncidentSeverity, 
                       evidence: List[Dict] = None, tags: List[str] = None) -> str:
        """Cria um novo incidente"""
        with self.lock:
            incident_id = f"INC-{int(time.time())}"
            
            incident = SecurityIncident(incident_id, title, description, severity)
            if evidence:
                incident.evidence = evidence
            if tags:
                incident.tags = tags
            
            self.incidents[incident_id] = incident
            
            logger.info(f"Security incident created: {incident_id} - {title}")
            
            # Executar playbook automático se disponível
            self._execute_playbook(incident)
            
            return incident_id
    
    def _execute_playbook(self, incident: SecurityIncident):
        """Executa playbook para o incidente"""
        # Determinar playbook baseado no tipo de incidente
        playbook_name = self._determine_playbook(incident)
        
        if playbook_name in self.playbooks:
            playbook = self.playbooks[playbook_name]
            logger.info(f"Executing playbook: {playbook['name']} for incident {incident.incident_id}")
            
            for step in playbook['steps']:
                try:
                    self._execute_action(step['action'], step['parameters'], incident)
                    incident.actions_taken.append({
                        'action': step['action'],
                        'timestamp': time.time(),
                        'status': 'completed'
                    })
                except Exception as e:
                    logger.error(f"Failed to execute action {step['action']}: {e}")
                    incident.actions_taken.append({
                        'action': step['action'],
                        'timestamp': time.time(),
                        'status': 'failed',
                        'error': str(e)
                    })
    
    def _determine_playbook(self, incident: SecurityIncident) -> str:
        """Determina qual playbook usar baseado no incidente"""
        title_lower = incident.title.lower()
        
        if 'brute force' in title_lower or 'failed login' in title_lower:
            return 'brute_force_attack'
        elif 'sql injection' in title_lower:
            return 'sql_injection_attempt'
        elif 'ddos' in title_lower:
            return 'ddos_attack'
        elif 'data breach' in title_lower or 'data leak' in title_lower:
            return 'data_breach'
        else:
            return 'default_response'
    
    def _execute_action(self, action: str, parameters: Dict, incident: SecurityIncident):
        """Executa uma ação de resposta"""
        if action == 'block_ip':
            self._block_ip(parameters.get('ip'), parameters.get('duration', 3600))
        elif action == 'increase_monitoring':
            self._increase_monitoring(parameters.get('level', 'medium'))
        elif action == 'notify_team':
            self._notify_team(parameters.get('team'), parameters.get('priority', 'medium'), incident)
        elif action == 'log_incident':
            self._log_incident(parameters.get('category'), incident)
        elif action == 'vulnerability_scan':
            self._vulnerability_scan(parameters.get('target'))
        elif action == 'enable_ddos_protection':
            self._enable_ddos_protection(parameters.get('level', 'standard'))
        elif action == 'scale_infrastructure':
            self._scale_infrastructure(parameters.get('scale_factor', 1.5))
        elif action == 'isolate_systems':
            self._isolate_systems(parameters.get('systems'))
        elif action == 'preserve_evidence':
            self._preserve_evidence(parameters.get('retention', 'standard'))
        else:
            logger.warning(f"Unknown action: {action}")
    
    def _block_ip(self, ip: str, duration: int):
        """Bloqueia IP por determinado tempo"""
        logger.info(f"Blocking IP {ip} for {duration} seconds")
        # Implementar bloqueio real aqui
    
    def _increase_monitoring(self, level: str):
        """Aumenta nível de monitoramento"""
        logger.info(f"Increasing monitoring level to {level}")
        # Implementar aumento de monitoramento aqui
    
    def _notify_team(self, team: str, priority: str, incident: SecurityIncident):
        """Notifica equipe sobre incidente"""
        logger.info(f"Notifying {team} team about incident {incident.incident_id} with priority {priority}")
        # Implementar notificação real aqui
    
    def _log_incident(self, category: str, incident: SecurityIncident):
        """Registra incidente no sistema de logs"""
        logger.info(f"Logging incident {incident.incident_id} in category {category}")
        # Implementar logging real aqui
    
    def _vulnerability_scan(self, target: str):
        """Executa scan de vulnerabilidades"""
        logger.info(f"Running vulnerability scan on {target}")
        # Implementar scan real aqui
    
    def _enable_ddos_protection(self, level: str):
        """Ativa proteção DDoS"""
        logger.info(f"Enabling DDoS protection at level {level}")
        # Implementar proteção DDoS real aqui
    
    def _scale_infrastructure(self, scale_factor: float):
        """Escala infraestrutura"""
        logger.info(f"Scaling infrastructure by factor {scale_factor}")
        # Implementar scaling real aqui
    
    def _isolate_systems(self, systems: str):
        """Isola sistemas afetados"""
        logger.info(f"Isolating systems: {systems}")
        # Implementar isolamento real aqui
    
    def _preserve_evidence(self, retention: str):
        """Preserva evidências"""
        logger.info(f"Preserving evidence with retention {retention}")
        # Implementar preservação real aqui
    
    def update_incident_status(self, incident_id: str, status: IncidentStatus, 
                              notes: str = None, assigned_to: str = None):
        """Atualiza status do incidente"""
        with self.lock:
            if incident_id in self.incidents:
                incident = self.incidents[incident_id]
                incident.status = status
                incident.updated_at = time.time()
                
                if status == IncidentStatus.RESOLVED:
                    incident.resolution_time = time.time()
                
                if assigned_to:
                    incident.assigned_to = assigned_to
                
                if notes:
                    incident.actions_taken.append({
                        'action': 'status_update',
                        'notes': notes,
                        'timestamp': time.time(),
                        'status': 'completed'
                    })
                
                logger.info(f"Incident {incident_id} status updated to {status.value}")
    
    def add_evidence(self, incident_id: str, evidence: Dict[str, Any]):
        """Adiciona evidência ao incidente"""
        with self.lock:
            if incident_id in self.incidents:
                self.incidents[incident_id].evidence.append({
                    **evidence,
                    'timestamp': time.time()
                })
    
    def get_incident(self, incident_id: str) -> Optional[SecurityIncident]:
        """Retorna incidente específico"""
        return self.incidents.get(incident_id)
    
    def get_active_incidents(self) -> List[SecurityIncident]:
        """Retorna incidentes ativos"""
        with self.lock:
            return [inc for inc in self.incidents.values() 
                   if inc.status not in [IncidentStatus.RESOLVED, IncidentStatus.CLOSED]]
    
    def get_incident_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de incidentes"""
        with self.lock:
            total_incidents = len(self.incidents)
            active_incidents = len(self.get_active_incidents())
            
            severity_counts = {}
            status_counts = {}
            
            for incident in self.incidents.values():
                severity_counts[incident.severity.value] = severity_counts.get(incident.severity.value, 0) + 1
                status_counts[incident.status.value] = status_counts.get(incident.status.value, 0) + 1
            
            return {
                'total_incidents': total_incidents,
                'active_incidents': active_incidents,
                'severity_distribution': severity_counts,
                'status_distribution': status_counts
            }
    
    def add_automation_rule(self, name: str, condition: Callable, action: str, parameters: Dict):
        """Adiciona regra de automação customizada"""
        self.automation_rules.append({
            'name': name,
            'condition': condition,
            'action': action,
            'parameters': parameters
        })
    
    def process_automation_rules(self, data: Dict[str, Any]):
        """Processa regras de automação com dados"""
        for rule in self.automation_rules:
            try:
                if rule['condition'](data):
                    if rule['action'] == 'create_incident':
                        self.create_incident(
                            rule['parameters']['title'],
                            f"Automated incident based on rule: {rule['name']}",
                            rule['parameters']['severity']
                        )
            except Exception as e:
                logger.error(f"Error processing automation rule {rule['name']}: {e}")

# Instância global do Security Automation
security_automation = SecurityAutomation()

def security_automation_required():
    """Decorator para automação de segurança"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # Processar regras de automação
            request_data = {
                'ip': request.remote_addr,
                'user_id': g.get('user_id'),
                'method': request.method,
                'path': request.path,
                'threat_score': getattr(g, 'threat_analysis', {}).get('threat_score', 0)
            }
            
            security_automation.process_automation_rules(request_data)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator 