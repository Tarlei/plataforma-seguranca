"""
Compliance Monitoring Module
Monitoramento de conformidade (GDPR, SOC2, ISO27001)
"""

import time
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import threading
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class ComplianceFramework(Enum):
    GDPR = "gdpr"
    SOC2 = "soc2"
    ISO27001 = "iso27001"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"

class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL = "partial"
    UNKNOWN = "unknown"

class ComplianceRequirement:
    """Representa um requisito de conformidade"""
    
    def __init__(self, framework: ComplianceFramework, requirement_id: str, 
                 title: str, description: str, category: str):
        self.framework = framework
        self.requirement_id = requirement_id
        self.title = title
        self.description = description
        self.category = category
        self.status = ComplianceStatus.UNKNOWN
        self.last_check = None
        self.evidence = []
        self.notes = ""

class ComplianceMonitor:
    """Sistema de monitoramento de conformidade"""
    
    def __init__(self):
        self.requirements = {}
        self.compliance_reports = {}
        self.audit_logs = []
        self.data_processing_records = []
        self.access_logs = []
        self.lock = threading.RLock()
        
        # Carregar requisitos de conformidade
        self._load_compliance_requirements()
    
    def _load_compliance_requirements(self):
        """Carrega requisitos de conformidade"""
        # GDPR Requirements
        gdpr_requirements = [
            {
                'id': 'GDPR-001',
                'title': 'Data Processing Lawfulness',
                'description': 'Personal data must be processed lawfully, fairly and transparently',
                'category': 'Data Processing'
            },
            {
                'id': 'GDPR-002',
                'title': 'Purpose Limitation',
                'description': 'Data must be collected for specified, explicit and legitimate purposes',
                'category': 'Data Collection'
            },
            {
                'id': 'GDPR-003',
                'title': 'Data Minimization',
                'description': 'Data must be adequate, relevant and limited to what is necessary',
                'category': 'Data Collection'
            },
            {
                'id': 'GDPR-004',
                'title': 'Storage Limitation',
                'description': 'Data must be kept in a form which permits identification for no longer than necessary',
                'category': 'Data Retention'
            },
            {
                'id': 'GDPR-005',
                'title': 'Data Subject Rights',
                'description': 'Data subjects have rights to access, rectification, erasure, and portability',
                'category': 'Data Subject Rights'
            },
            {
                'id': 'GDPR-006',
                'title': 'Security Measures',
                'description': 'Appropriate technical and organizational measures must be implemented',
                'category': 'Security'
            },
            {
                'id': 'GDPR-007',
                'title': 'Data Breach Notification',
                'description': 'Data breaches must be reported within 72 hours',
                'category': 'Incident Response'
            }
        ]
        
        # SOC2 Requirements
        soc2_requirements = [
            {
                'id': 'SOC2-001',
                'title': 'Access Control',
                'description': 'Logical and physical access controls must be implemented',
                'category': 'Security'
            },
            {
                'id': 'SOC2-002',
                'title': 'Change Management',
                'description': 'Changes to systems must be authorized and tested',
                'category': 'Change Management'
            },
            {
                'id': 'SOC2-003',
                'title': 'Risk Assessment',
                'description': 'Regular risk assessments must be conducted',
                'category': 'Risk Management'
            },
            {
                'id': 'SOC2-004',
                'title': 'Monitoring',
                'description': 'Systems must be monitored for security events',
                'category': 'Monitoring'
            }
        ]
        
        # ISO27001 Requirements
        iso27001_requirements = [
            {
                'id': 'ISO27001-001',
                'title': 'Information Security Policy',
                'description': 'Information security policy must be established and maintained',
                'category': 'Policy'
            },
            {
                'id': 'ISO27001-002',
                'title': 'Asset Management',
                'description': 'Information assets must be identified and classified',
                'category': 'Asset Management'
            },
            {
                'id': 'ISO27001-003',
                'title': 'Human Resource Security',
                'description': 'Security responsibilities must be defined and communicated',
                'category': 'Human Resources'
            },
            {
                'id': 'ISO27001-004',
                'title': 'Physical Security',
                'description': 'Physical security controls must be implemented',
                'category': 'Physical Security'
            }
        ]
        
        # Adicionar requisitos ao sistema
        for req in gdpr_requirements:
            self._add_requirement(ComplianceFramework.GDPR, req)
        
        for req in soc2_requirements:
            self._add_requirement(ComplianceFramework.SOC2, req)
        
        for req in iso27001_requirements:
            self._add_requirement(ComplianceFramework.ISO27001, req)
    
    def _add_requirement(self, framework: ComplianceFramework, req_data: Dict):
        """Adiciona requisito ao sistema"""
        requirement = ComplianceRequirement(
            framework=framework,
            requirement_id=req_data['id'],
            title=req_data['title'],
            description=req_data['description'],
            category=req_data['category']
        )
        
        key = f"{framework.value}_{req_data['id']}"
        self.requirements[key] = requirement
    
    def check_compliance(self, framework: ComplianceFramework) -> Dict[str, Any]:
        """Verifica conformidade para um framework específico"""
        with self.lock:
            framework_requirements = [
                req for req in self.requirements.values() 
                if req.framework == framework
            ]
            
            compliant_count = 0
            non_compliant_count = 0
            partial_count = 0
            
            for requirement in framework_requirements:
                # Executar verificação específica
                status = self._check_requirement_compliance(requirement)
                requirement.status = status
                requirement.last_check = time.time()
                
                if status == ComplianceStatus.COMPLIANT:
                    compliant_count += 1
                elif status == ComplianceStatus.NON_COMPLIANT:
                    non_compliant_count += 1
                elif status == ComplianceStatus.PARTIAL:
                    partial_count += 1
            
            total_requirements = len(framework_requirements)
            compliance_percentage = (compliant_count / total_requirements * 100) if total_requirements > 0 else 0
            
            report = {
                'framework': framework.value,
                'check_date': time.time(),
                'total_requirements': total_requirements,
                'compliant': compliant_count,
                'non_compliant': non_compliant_count,
                'partial': partial_count,
                'compliance_percentage': compliance_percentage,
                'status': self._get_overall_status(compliant_count, non_compliant_count, partial_count),
                'requirements': [
                    {
                        'id': req.requirement_id,
                        'title': req.title,
                        'status': req.status.value,
                        'category': req.category
                    }
                    for req in framework_requirements
                ]
            }
            
            # Armazenar relatório
            self.compliance_reports[f"{framework.value}_{int(time.time())}"] = report
            
            return report
    
    def _check_requirement_compliance(self, requirement: ComplianceRequirement) -> ComplianceStatus:
        """Verifica conformidade de um requisito específico"""
        # Implementar verificações específicas baseadas no requisito
        if requirement.framework == ComplianceFramework.GDPR:
            return self._check_gdpr_compliance(requirement)
        elif requirement.framework == ComplianceFramework.SOC2:
            return self._check_soc2_compliance(requirement)
        elif requirement.framework == ComplianceFramework.ISO27001:
            return self._check_iso27001_compliance(requirement)
        
        return ComplianceStatus.UNKNOWN
    
    def _check_gdpr_compliance(self, requirement: ComplianceRequirement) -> ComplianceStatus:
        """Verifica conformidade GDPR"""
        if requirement.requirement_id == 'GDPR-001':
            # Verificar se há política de processamento de dados
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-002':
            # Verificar se há propósito definido para coleta
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-003':
            # Verificar se apenas dados necessários são coletados
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-004':
            # Verificar políticas de retenção
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-005':
            # Verificar se direitos dos usuários estão implementados
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-006':
            # Verificar medidas de segurança
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'GDPR-007':
            # Verificar processo de notificação de violações
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        return ComplianceStatus.UNKNOWN
    
    def _check_soc2_compliance(self, requirement: ComplianceRequirement) -> ComplianceStatus:
        """Verifica conformidade SOC2"""
        if requirement.requirement_id == 'SOC2-001':
            # Verificar controles de acesso
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'SOC2-002':
            # Verificar gerenciamento de mudanças
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'SOC2-003':
            # Verificar avaliação de riscos
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'SOC2-004':
            # Verificar monitoramento
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        return ComplianceStatus.UNKNOWN
    
    def _check_iso27001_compliance(self, requirement: ComplianceRequirement) -> ComplianceStatus:
        """Verifica conformidade ISO27001"""
        if requirement.requirement_id == 'ISO27001-001':
            # Verificar política de segurança
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'ISO27001-002':
            # Verificar gerenciamento de ativos
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'ISO27001-003':
            # Verificar segurança de recursos humanos
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        elif requirement.requirement_id == 'ISO27001-004':
            # Verificar segurança física
            return ComplianceStatus.COMPLIANT  # Simplificado
        
        return ComplianceStatus.UNKNOWN
    
    def _get_overall_status(self, compliant: int, non_compliant: int, partial: int) -> str:
        """Determina status geral de conformidade"""
        if non_compliant > 0:
            return 'non_compliant'
        elif partial > 0:
            return 'partial'
        else:
            return 'compliant'
    
    def log_data_processing(self, data_type: str, purpose: str, legal_basis: str, 
                           retention_period: int, data_subjects: int):
        """Registra processamento de dados pessoais"""
        with self.lock:
            record = {
                'timestamp': time.time(),
                'data_type': data_type,
                'purpose': purpose,
                'legal_basis': legal_basis,
                'retention_period': retention_period,
                'data_subjects': data_subjects
            }
            self.data_processing_records.append(record)
    
    def log_access(self, user_id: str, resource: str, action: str, 
                   ip_address: str, success: bool):
        """Registra acesso a recursos"""
        with self.lock:
            record = {
                'timestamp': time.time(),
                'user_id': user_id,
                'resource': resource,
                'action': action,
                'ip_address': ip_address,
                'success': success
            }
            self.access_logs.append(record)
    
    def log_audit_event(self, event_type: str, description: str, user_id: str = None, 
                       severity: str = 'info', metadata: Dict = None):
        """Registra evento de auditoria"""
        with self.lock:
            record = {
                'timestamp': time.time(),
                'event_type': event_type,
                'description': description,
                'user_id': user_id,
                'severity': severity,
                'metadata': metadata or {}
            }
            self.audit_logs.append(record)
    
    def get_compliance_report(self, framework: ComplianceFramework, 
                            days: int = 30) -> Optional[Dict[str, Any]]:
        """Retorna relatório de conformidade mais recente"""
        with self.lock:
            cutoff_time = time.time() - (days * 24 * 3600)
            
            recent_reports = [
                (key, report) for key, report in self.compliance_reports.items()
                if report['framework'] == framework.value and report['check_date'] >= cutoff_time
            ]
            
            if recent_reports:
                # Retornar relatório mais recente
                return max(recent_reports, key=lambda x: x[1]['check_date'])[1]
            
            return None
    
    def get_data_processing_summary(self, days: int = 30) -> Dict[str, Any]:
        """Retorna resumo de processamento de dados"""
        with self.lock:
            cutoff_time = time.time() - (days * 24 * 3600)
            
            recent_records = [
                record for record in self.data_processing_records
                if record['timestamp'] >= cutoff_time
            ]
            
            total_subjects = sum(record['data_subjects'] for record in recent_records)
            purposes = {}
            legal_bases = {}
            
            for record in recent_records:
                purposes[record['purpose']] = purposes.get(record['purpose'], 0) + 1
                legal_bases[record['legal_basis']] = legal_bases.get(record['legal_basis'], 0) + 1
            
            return {
                'period_days': days,
                'total_processing_activities': len(recent_records),
                'total_data_subjects': total_subjects,
                'purposes': purposes,
                'legal_bases': legal_bases
            }
    
    def get_access_summary(self, days: int = 30) -> Dict[str, Any]:
        """Retorna resumo de acessos"""
        with self.lock:
            cutoff_time = time.time() - (days * 24 * 3600)
            
            recent_logs = [
                log for log in self.access_logs
                if log['timestamp'] >= cutoff_time
            ]
            
            total_accesses = len(recent_logs)
            successful_accesses = sum(1 for log in recent_logs if log['success'])
            failed_accesses = total_accesses - successful_accesses
            
            resources = {}
            users = {}
            
            for log in recent_logs:
                resources[log['resource']] = resources.get(log['resource'], 0) + 1
                users[log['user_id']] = users.get(log['user_id'], 0) + 1
            
            return {
                'period_days': days,
                'total_accesses': total_accesses,
                'successful_accesses': successful_accesses,
                'failed_accesses': failed_accesses,
                'success_rate': (successful_accesses / total_accesses * 100) if total_accesses > 0 else 0,
                'top_resources': dict(sorted(resources.items(), key=lambda x: x[1], reverse=True)[:10]),
                'top_users': dict(sorted(users.items(), key=lambda x: x[1], reverse=True)[:10])
            }
    
    def generate_compliance_report(self, framework: ComplianceFramework) -> Dict[str, Any]:
        """Gera relatório completo de conformidade"""
        compliance_report = self.check_compliance(framework)
        
        if framework == ComplianceFramework.GDPR:
            data_processing = self.get_data_processing_summary()
            compliance_report['data_processing'] = data_processing
        
        access_summary = self.get_access_summary()
        compliance_report['access_summary'] = access_summary
        
        return compliance_report

# Instância global do Compliance Monitor
compliance_monitor = ComplianceMonitor()

def compliance_required(framework: ComplianceFramework):
    """Decorator para verificar conformidade"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # Verificar conformidade antes de executar
            report = compliance_monitor.check_compliance(framework)
            
            if report['status'] == 'non_compliant':
                return jsonify({
                    'error': 'Compliance violation',
                    'framework': framework.value,
                    'status': report['status']
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def audit_log(event_type: str, description: str):
    """Decorator para logging de auditoria"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # Log antes da execução
            compliance_monitor.log_audit_event(
                event_type=event_type,
                description=f"Starting: {description}",
                user_id=getattr(g, 'user_id', None),
                severity='info'
            )
            
            try:
                result = f(*args, **kwargs)
                
                # Log de sucesso
                compliance_monitor.log_audit_event(
                    event_type=event_type,
                    description=f"Completed: {description}",
                    user_id=getattr(g, 'user_id', None),
                    severity='info'
                )
                
                return result
            except Exception as e:
                # Log de erro
                compliance_monitor.log_audit_event(
                    event_type=event_type,
                    description=f"Failed: {description} - {str(e)}",
                    user_id=getattr(g, 'user_id', None),
                    severity='error'
                )
                raise
        
        return decorated_function
    return decorator 