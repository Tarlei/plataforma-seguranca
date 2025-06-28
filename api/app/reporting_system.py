"""
Reporting System Module
Sistema de relatórios automatizados
"""

import time
import json
import csv
import io
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import threading
import logging
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

logger = logging.getLogger(__name__)

class ReportTemplate:
    """Template de relatório"""
    
    def __init__(self, template_id: str, name: str, description: str, 
                 query_type: str, parameters: Dict, schedule: str = None):
        self.template_id = template_id
        self.name = name
        self.description = description
        self.query_type = query_type
        self.parameters = parameters
        self.schedule = schedule  # Cron expression
        self.created_at = time.time()
        self.last_run = None

class ReportingSystem:
    """Sistema de relatórios"""
    
    def __init__(self):
        self.templates = {}
        self.reports = {}
        self.scheduled_reports = {}
        self.lock = threading.RLock()
        
        # Configurações de email
        self.email_config = {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'username': 'reports@security-platform.com',
            'password': 'your_password_here'
        }
        
        # Carregar templates padrão
        self._load_default_templates()
    
    def _load_default_templates(self):
        """Carrega templates de relatório padrão"""
        default_templates = [
            {
                'id': 'security_daily',
                'name': 'Daily Security Report',
                'description': 'Daily summary of security events and incidents',
                'query_type': 'security_summary',
                'parameters': {'days': 1},
                'schedule': '0 8 * * *'  # 8 AM daily
            },
            {
                'id': 'performance_weekly',
                'name': 'Weekly Performance Report',
                'description': 'Weekly performance metrics and trends',
                'query_type': 'performance_summary',
                'parameters': {'days': 7},
                'schedule': '0 9 * * 1'  # 9 AM Monday
            },
            {
                'id': 'compliance_monthly',
                'name': 'Monthly Compliance Report',
                'description': 'Monthly compliance status and audit results',
                'query_type': 'compliance_summary',
                'parameters': {'days': 30},
                'schedule': '0 10 1 * *'  # 10 AM 1st of month
            },
            {
                'id': 'user_activity_weekly',
                'name': 'Weekly User Activity Report',
                'description': 'Weekly user engagement and activity metrics',
                'query_type': 'user_activity',
                'parameters': {'days': 7},
                'schedule': '0 11 * * 1'  # 11 AM Monday
            }
        ]
        
        for template_data in default_templates:
            template = ReportTemplate(**template_data)
            self.templates[template.template_id] = template
    
    def create_report(self, template_id: str, parameters: Dict = None, 
                     format_type: str = 'json') -> str:
        """Cria relatório baseado em template"""
        if template_id not in self.templates:
            raise ValueError(f"Template {template_id} not found")
        
        template = self.templates[template_id]
        report_params = {**template.parameters, **(parameters or {})}
        
        # Gerar relatório
        report_data = self._generate_report_data(template.query_type, report_params)
        
        # Formatar relatório
        if format_type == 'json':
            formatted_report = json.dumps(report_data, indent=2)
        elif format_type == 'csv':
            formatted_report = self._format_as_csv(report_data)
        elif format_type == 'html':
            formatted_report = self._format_as_html(report_data, template)
        else:
            formatted_report = str(report_data)
        
        # Armazenar relatório
        report_id = f"REP-{int(time.time())}"
        report_record = {
            'report_id': report_id,
            'template_id': template_id,
            'parameters': report_params,
            'format_type': format_type,
            'data': report_data,
            'formatted_content': formatted_report,
            'created_at': time.time(),
            'created_by': getattr(g, 'user_id', 'system')
        }
        
        with self.lock:
            self.reports[report_id] = report_record
            template.last_run = time.time()
        
        logger.info(f"Report created: {report_id} using template {template_id}")
        
        return report_id
    
    def _generate_report_data(self, query_type: str, parameters: Dict) -> Dict[str, Any]:
        """Gera dados do relatório"""
        if query_type == 'security_summary':
            return self._generate_security_report(parameters)
        elif query_type == 'performance_summary':
            return self._generate_performance_report(parameters)
        elif query_type == 'compliance_summary':
            return self._generate_compliance_report(parameters)
        elif query_type == 'user_activity':
            return self._generate_user_activity_report(parameters)
        else:
            return {'error': 'Unknown query type'}
    
    def _generate_security_report(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de segurança"""
        days = parameters.get('days', 1)
        end_time = time.time()
        start_time = end_time - (days * 24 * 3600)
        
        # Coletar dados de segurança
        from .threat_intelligence import threat_intelligence
        from .security_automation import security_automation
        
        active_threats = threat_intelligence.get_active_threats()
        active_incidents = security_automation.get_active_incidents()
        
        return {
            'report_type': 'security_summary',
            'period_days': days,
            'generated_at': datetime.now().isoformat(),
            'active_threats': len(active_threats),
            'active_incidents': len(active_incidents),
            'threat_details': active_threats[:10],  # Top 10
            'incident_details': active_incidents[:10],  # Top 10
            'risk_level': self._calculate_risk_level(active_threats, active_incidents)
        }
    
    def _generate_performance_report(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de performance"""
        days = parameters.get('days', 7)
        
        from .analytics_dashboard import analytics_dashboard
        
        kpi_dashboard = analytics_dashboard.get_kpi_dashboard()
        performance_summary = analytics_dashboard.generate_report('performance_summary', parameters)
        
        return {
            'report_type': 'performance_summary',
            'period_days': days,
            'generated_at': datetime.now().isoformat(),
            'kpi_dashboard': kpi_dashboard,
            'performance_metrics': performance_summary
        }
    
    def _generate_compliance_report(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de conformidade"""
        days = parameters.get('days', 30)
        
        from .compliance_monitoring import compliance_monitor, ComplianceFramework
        
        gdpr_report = compliance_monitor.generate_compliance_report(ComplianceFramework.GDPR)
        soc2_report = compliance_monitor.generate_compliance_report(ComplianceFramework.SOC2)
        
        return {
            'report_type': 'compliance_summary',
            'period_days': days,
            'generated_at': datetime.now().isoformat(),
            'gdpr_compliance': gdpr_report,
            'soc2_compliance': soc2_report,
            'overall_compliance_score': self._calculate_compliance_score(gdpr_report, soc2_report)
        }
    
    def _generate_user_activity_report(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de atividade do usuário"""
        days = parameters.get('days', 7)
        
        from .analytics_dashboard import analytics_dashboard
        
        user_activity = analytics_dashboard.generate_report('user_activity', parameters)
        
        return {
            'report_type': 'user_activity',
            'period_days': days,
            'generated_at': datetime.now().isoformat(),
            'user_activity': user_activity
        }
    
    def _format_as_csv(self, data: Dict) -> str:
        """Formata dados como CSV"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Escrever cabeçalho
        if 'report_type' in data:
            writer.writerow(['Report Type', data['report_type']])
            writer.writerow(['Generated At', data['generated_at']])
            writer.writerow([])
        
        # Escrever dados principais
        self._write_dict_as_csv(writer, data)
        
        return output.getvalue()
    
    def _write_dict_as_csv(self, writer, data: Dict, prefix: str = ''):
        """Escreve dicionário como CSV"""
        for key, value in data.items():
            if key in ['report_type', 'generated_at']:
                continue  # Já escritos no cabeçalho
            
            if isinstance(value, dict):
                if prefix:
                    writer.writerow([f"{prefix}.{key}", "OBJECT"])
                else:
                    writer.writerow([key, "OBJECT"])
                self._write_dict_as_csv(writer, value, f"{prefix}.{key}" if prefix else key)
            elif isinstance(value, list):
                if prefix:
                    writer.writerow([f"{prefix}.{key}", f"ARRAY ({len(value)} items)"])
                else:
                    writer.writerow([key, f"ARRAY ({len(value)} items)"])
                
                if value and isinstance(value[0], dict):
                    # Escrever cabeçalhos do array
                    headers = list(value[0].keys())
                    writer.writerow([f"{prefix}.{key}.headers" if prefix else f"{key}.headers"] + headers)
                    
                    # Escrever dados do array
                    for i, item in enumerate(value[:10]):  # Limitar a 10 itens
                        row = [f"{prefix}.{key}.{i}" if prefix else f"{key}.{i}"]
                        row.extend([item.get(h, '') for h in headers])
                        writer.writerow(row)
            else:
                if prefix:
                    writer.writerow([f"{prefix}.{key}", value])
                else:
                    writer.writerow([key, value])
    
    def _format_as_html(self, data: Dict, template: ReportTemplate) -> str:
        """Formata dados como HTML"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{template.name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric {{ display: inline-block; margin: 10px; padding: 10px; background-color: #e8f4f8; border-radius: 3px; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #2c5aa0; }}
                .metric-label {{ font-size: 12px; color: #666; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{template.name}</h1>
                <p>{template.description}</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        """
        
        # Adicionar seções baseadas no tipo de relatório
        if data.get('report_type') == 'security_summary':
            html += self._format_security_html(data)
        elif data.get('report_type') == 'performance_summary':
            html += self._format_performance_html(data)
        elif data.get('report_type') == 'compliance_summary':
            html += self._format_compliance_html(data)
        elif data.get('report_type') == 'user_activity':
            html += self._format_user_activity_html(data)
        
        html += """
        </body>
        </html>
        """
        
        return html
    
    def _format_security_html(self, data: Dict) -> str:
        """Formata relatório de segurança como HTML"""
        html = f"""
        <div class="section">
            <h2>Security Overview</h2>
            <div class="metric">
                <div class="metric-value">{data.get('active_threats', 0)}</div>
                <div class="metric-label">Active Threats</div>
            </div>
            <div class="metric">
                <div class="metric-value">{data.get('active_incidents', 0)}</div>
                <div class="metric-label">Active Incidents</div>
            </div>
            <div class="metric">
                <div class="metric-value">{data.get('risk_level', 'Unknown')}</div>
                <div class="metric-label">Risk Level</div>
            </div>
        </div>
        """
        return html
    
    def _format_performance_html(self, data: Dict) -> str:
        """Formata relatório de performance como HTML"""
        kpi_dashboard = data.get('kpi_dashboard', {})
        html = f"""
        <div class="section">
            <h2>Performance Overview</h2>
            <div class="metric">
                <div class="metric-value">{kpi_dashboard.get('health_percentage', 0):.1f}%</div>
                <div class="metric-label">System Health</div>
            </div>
        </div>
        """
        return html
    
    def _format_compliance_html(self, data: Dict) -> str:
        """Formata relatório de conformidade como HTML"""
        html = f"""
        <div class="section">
            <h2>Compliance Overview</h2>
            <div class="metric">
                <div class="metric-value">{data.get('overall_compliance_score', 0):.1f}%</div>
                <div class="metric-label">Overall Compliance</div>
            </div>
        </div>
        """
        return html
    
    def _format_user_activity_html(self, data: Dict) -> str:
        """Formata relatório de atividade do usuário como HTML"""
        user_activity = data.get('user_activity', {})
        html = f"""
        <div class="section">
            <h2>User Activity Overview</h2>
            <div class="metric">
                <div class="metric-value">{user_activity.get('total_sessions', 0)}</div>
                <div class="metric-label">Total Sessions</div>
            </div>
            <div class="metric">
                <div class="metric-value">{user_activity.get('unique_users', 0)}</div>
                <div class="metric-label">Unique Users</div>
            </div>
        </div>
        """
        return html
    
    def _calculate_risk_level(self, threats: List, incidents: List) -> str:
        """Calcula nível de risco"""
        total_risk = len(threats) + len(incidents)
        
        if total_risk == 0:
            return 'Low'
        elif total_risk <= 5:
            return 'Medium'
        elif total_risk <= 15:
            return 'High'
        else:
            return 'Critical'
    
    def _calculate_compliance_score(self, gdpr_report: Dict, soc2_report: Dict) -> float:
        """Calcula score geral de conformidade"""
        gdpr_score = gdpr_report.get('compliance_percentage', 0)
        soc2_score = soc2_report.get('compliance_percentage', 0)
        
        return (gdpr_score + soc2_score) / 2
    
    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        """Retorna relatório específico"""
        return self.reports.get(report_id)
    
    def list_reports(self, template_id: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Lista relatórios"""
        with self.lock:
            reports = list(self.reports.values())
            
            if template_id:
                reports = [r for r in reports if r['template_id'] == template_id]
            
            # Ordenar por data de criação (mais recente primeiro)
            reports.sort(key=lambda x: x['created_at'], reverse=True)
            
            return reports[:limit]
    
    def schedule_report(self, template_id: str, schedule: str, 
                       recipients: List[str], format_type: str = 'html'):
        """Agenda relatório para envio automático"""
        if template_id not in self.templates:
            raise ValueError(f"Template {template_id} not found")
        
        schedule_id = f"SCH-{int(time.time())}"
        
        with self.lock:
            self.scheduled_reports[schedule_id] = {
                'schedule_id': schedule_id,
                'template_id': template_id,
                'schedule': schedule,
                'recipients': recipients,
                'format_type': format_type,
                'created_at': time.time(),
                'last_run': None,
                'next_run': self._calculate_next_run(schedule)
            }
        
        logger.info(f"Report scheduled: {schedule_id} for template {template_id}")
        return schedule_id
    
    def _calculate_next_run(self, schedule: str) -> float:
        """Calcula próxima execução baseada no cron expression"""
        # Implementação simplificada - em produção usar biblioteca cron
        return time.time() + 86400  # Próximo dia
    
    def send_report_email(self, report_id: str, recipients: List[str], 
                         subject: str = None, message: str = None):
        """Envia relatório por email"""
        report = self.get_report(report_id)
        if not report:
            raise ValueError(f"Report {report_id} not found")
        
        if not subject:
            template = self.templates[report['template_id']]
            subject = f"Security Platform Report: {template.name}"
        
        if not message:
            message = f"Please find attached the {template.name}."
        
        # Criar email
        msg = MIMEMultipart()
        msg['From'] = self.email_config['username']
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        
        # Adicionar corpo da mensagem
        msg.attach(MIMEText(message, 'plain'))
        
        # Adicionar anexo
        if report['format_type'] == 'csv':
            attachment = MIMEText(report['formatted_content'])
            attachment.add_header('Content-Disposition', 'attachment', 
                                filename=f"{report_id}.csv")
        elif report['format_type'] == 'html':
            attachment = MIMEText(report['formatted_content'], 'html')
            attachment.add_header('Content-Disposition', 'attachment', 
                                filename=f"{report_id}.html")
        else:
            attachment = MIMEText(report['formatted_content'])
            attachment.add_header('Content-Disposition', 'attachment', 
                                filename=f"{report_id}.txt")
        
        msg.attach(attachment)
        
        # Enviar email
        try:
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['username'], self.email_config['password'])
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Report {report_id} sent to {recipients}")
        except Exception as e:
            logger.error(f"Failed to send report {report_id}: {e}")
            raise

# Instância global do Reporting System
reporting_system = ReportingSystem()

def generate_report(template_id: str, format_type: str = 'json'):
    """Decorator para gerar relatório"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            result = f(*args, **kwargs)
            
            # Gerar relatório
            report_id = reporting_system.create_report(template_id, format_type=format_type)
            
            # Adicionar ID do relatório ao resultado
            if isinstance(result, dict):
                result['report_id'] = report_id
            else:
                result = {'data': result, 'report_id': report_id}
            
            return result
        return decorated_function
    return decorator 