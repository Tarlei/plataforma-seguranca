"""
Analytics Dashboard Module
Dashboard de métricas de negócio
"""

import time
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import threading
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class AnalyticsDashboard:
    """Dashboard de analytics de negócio"""
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.kpis = {}
        self.reports = {}
        self.lock = threading.RLock()
        
        # Inicializar KPIs
        self._initialize_kpis()
    
    def _initialize_kpis(self):
        """Inicializa KPIs padrão"""
        self.kpis = {
            'user_engagement': {
                'name': 'User Engagement',
                'description': 'Daily active users and session duration',
                'target': 1000,
                'current': 0,
                'unit': 'users'
            },
            'security_incidents': {
                'name': 'Security Incidents',
                'description': 'Number of security incidents per month',
                'target': 0,
                'current': 0,
                'unit': 'incidents'
            },
            'system_uptime': {
                'name': 'System Uptime',
                'description': 'System availability percentage',
                'target': 99.9,
                'current': 99.5,
                'unit': '%'
            },
            'response_time': {
                'name': 'Average Response Time',
                'description': 'Average API response time',
                'target': 200,
                'current': 150,
                'unit': 'ms'
            },
            'fraud_detection_rate': {
                'name': 'Fraud Detection Rate',
                'description': 'Percentage of fraud attempts detected',
                'target': 95.0,
                'current': 92.5,
                'unit': '%'
            }
        }
    
    def record_metric(self, metric_name: str, value: float, category: str = 'general', 
                     metadata: Dict = None):
        """Registra métrica"""
        with self.lock:
            metric_record = {
                'timestamp': time.time(),
                'value': value,
                'category': category,
                'metadata': metadata or {}
            }
            self.metrics[metric_name].append(metric_record)
            
            # Manter apenas os últimos 10000 registros por métrica
            if len(self.metrics[metric_name]) > 10000:
                self.metrics[metric_name] = self.metrics[metric_name][-10000:]
    
    def update_kpi(self, kpi_name: str, value: float):
        """Atualiza KPI"""
        with self.lock:
            if kpi_name in self.kpis:
                self.kpis[kpi_name]['current'] = value
                self.kpis[kpi_name]['last_updated'] = time.time()
    
    def get_metric_summary(self, metric_name: str, hours: int = 24) -> Dict[str, Any]:
        """Retorna resumo de métrica"""
        with self.lock:
            if metric_name not in self.metrics:
                return {'error': 'Metric not found'}
            
            cutoff_time = time.time() - (hours * 3600)
            recent_metrics = [
                m for m in self.metrics[metric_name]
                if m['timestamp'] >= cutoff_time
            ]
            
            if not recent_metrics:
                return {'error': 'No data available'}
            
            values = [m['value'] for m in recent_metrics]
            
            return {
                'metric_name': metric_name,
                'period_hours': hours,
                'count': len(values),
                'min': min(values),
                'max': max(values),
                'avg': sum(values) / len(values),
                'latest': values[-1] if values else 0
            }
    
    def get_kpi_dashboard(self) -> Dict[str, Any]:
        """Retorna dashboard de KPIs"""
        with self.lock:
            dashboard = {
                'timestamp': time.time(),
                'kpis': {},
                'overall_health': 'good'
            }
            
            total_kpis = len(self.kpis)
            healthy_kpis = 0
            
            for kpi_name, kpi_data in self.kpis.items():
                current = kpi_data['current']
                target = kpi_data['target']
                
                # Calcular status do KPI
                if target > 0:
                    if current >= target:
                        status = 'good'
                        healthy_kpis += 1
                    elif current >= target * 0.8:
                        status = 'warning'
                    else:
                        status = 'critical'
                else:
                    # Para métricas onde menor é melhor (ex: incidentes)
                    if current <= target:
                        status = 'good'
                        healthy_kpis += 1
                    elif current <= target * 1.2:
                        status = 'warning'
                    else:
                        status = 'critical'
                
                dashboard['kpis'][kpi_name] = {
                    **kpi_data,
                    'status': status,
                    'completion_rate': (current / target * 100) if target > 0 else 0
                }
            
            # Calcular saúde geral
            health_percentage = (healthy_kpis / total_kpis * 100) if total_kpis > 0 else 0
            if health_percentage >= 80:
                dashboard['overall_health'] = 'good'
            elif health_percentage >= 60:
                dashboard['overall_health'] = 'warning'
            else:
                dashboard['overall_health'] = 'critical'
            
            dashboard['health_percentage'] = health_percentage
            
            return dashboard
    
    def generate_report(self, report_type: str, parameters: Dict = None) -> Dict[str, Any]:
        """Gera relatório específico"""
        if report_type == 'security_summary':
            return self._generate_security_summary(parameters or {})
        elif report_type == 'performance_summary':
            return self._generate_performance_summary(parameters or {})
        elif report_type == 'user_activity':
            return self._generate_user_activity_report(parameters or {})
        elif report_type == 'trend_analysis':
            return self._generate_trend_analysis(parameters or {})
        else:
            return {'error': 'Unknown report type'}
    
    def _generate_security_summary(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de segurança"""
        days = parameters.get('days', 30)
        cutoff_time = time.time() - (days * 24 * 3600)
        
        # Coletar métricas de segurança
        security_metrics = [
            m for m in self.metrics.get('security_incidents', [])
            if m['timestamp'] >= cutoff_time
        ]
        
        threat_metrics = [
            m for m in self.metrics.get('threat_detections', [])
            if m['timestamp'] >= cutoff_time
        ]
        
        return {
            'report_type': 'security_summary',
            'period_days': days,
            'total_incidents': len(security_metrics),
            'total_threats': len(threat_metrics),
            'incident_trend': self._calculate_trend(security_metrics),
            'threat_trend': self._calculate_trend(threat_metrics),
            'top_threat_types': self._get_top_categories(threat_metrics, 'threat_type'),
            'incident_severity_distribution': self._get_severity_distribution(security_metrics)
        }
    
    def _generate_performance_summary(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de performance"""
        hours = parameters.get('hours', 24)
        cutoff_time = time.time() - (hours * 3600)
        
        # Coletar métricas de performance
        response_times = [
            m for m in self.metrics.get('response_time', [])
            if m['timestamp'] >= cutoff_time
        ]
        
        uptime_metrics = [
            m for m in self.metrics.get('uptime', [])
            if m['timestamp'] >= cutoff_time
        ]
        
        return {
            'report_type': 'performance_summary',
            'period_hours': hours,
            'avg_response_time': sum(m['value'] for m in response_times) / len(response_times) if response_times else 0,
            'uptime_percentage': sum(m['value'] for m in uptime_metrics) / len(uptime_metrics) if uptime_metrics else 0,
            'response_time_trend': self._calculate_trend(response_times),
            'slowest_endpoints': self._get_slowest_endpoints(response_times)
        }
    
    def _generate_user_activity_report(self, parameters: Dict) -> Dict[str, Any]:
        """Gera relatório de atividade do usuário"""
        days = parameters.get('days', 7)
        cutoff_time = time.time() - (days * 24 * 3600)
        
        # Coletar métricas de usuário
        user_activity = [
            m for m in self.metrics.get('user_activity', [])
            if m['timestamp'] >= cutoff_time
        ]
        
        return {
            'report_type': 'user_activity',
            'period_days': days,
            'total_sessions': len(user_activity),
            'unique_users': len(set(m['metadata'].get('user_id') for m in user_activity if m['metadata'].get('user_id'))),
            'avg_session_duration': sum(m['value'] for m in user_activity) / len(user_activity) if user_activity else 0,
            'most_active_hours': self._get_most_active_hours(user_activity),
            'user_engagement_trend': self._calculate_trend(user_activity)
        }
    
    def _generate_trend_analysis(self, parameters: Dict) -> Dict[str, Any]:
        """Gera análise de tendências"""
        metric_name = parameters.get('metric')
        days = parameters.get('days', 30)
        
        if not metric_name or metric_name not in self.metrics:
            return {'error': 'Invalid metric name'}
        
        cutoff_time = time.time() - (days * 24 * 3600)
        recent_metrics = [
            m for m in self.metrics[metric_name]
            if m['timestamp'] >= cutoff_time
        ]
        
        return {
            'report_type': 'trend_analysis',
            'metric_name': metric_name,
            'period_days': days,
            'trend': self._calculate_trend(recent_metrics),
            'seasonality': self._detect_seasonality(recent_metrics),
            'forecast': self._generate_forecast(recent_metrics)
        }
    
    def _calculate_trend(self, metrics: List[Dict]) -> str:
        """Calcula tendência dos dados"""
        if len(metrics) < 2:
            return 'insufficient_data'
        
        # Dividir em duas metades
        mid_point = len(metrics) // 2
        first_half = [m['value'] for m in metrics[:mid_point]]
        second_half = [m['value'] for m in metrics[mid_point:]]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        change_percentage = ((avg_second - avg_first) / avg_first * 100) if avg_first > 0 else 0
        
        if change_percentage > 10:
            return 'increasing'
        elif change_percentage < -10:
            return 'decreasing'
        else:
            return 'stable'
    
    def _get_top_categories(self, metrics: List[Dict], category_key: str, top_n: int = 5) -> Dict[str, int]:
        """Retorna top categorias"""
        categories = defaultdict(int)
        for metric in metrics:
            category = metric['metadata'].get(category_key, 'unknown')
            categories[category] += 1
        
        return dict(sorted(categories.items(), key=lambda x: x[1], reverse=True)[:top_n])
    
    def _get_severity_distribution(self, metrics: List[Dict]) -> Dict[str, int]:
        """Retorna distribuição de severidade"""
        distribution = defaultdict(int)
        for metric in metrics:
            severity = metric['metadata'].get('severity', 'unknown')
            distribution[severity] += 1
        
        return dict(distribution)
    
    def _get_slowest_endpoints(self, metrics: List[Dict], top_n: int = 5) -> List[Dict]:
        """Retorna endpoints mais lentos"""
        endpoint_times = defaultdict(list)
        for metric in metrics:
            endpoint = metric['metadata'].get('endpoint', 'unknown')
            endpoint_times[endpoint].append(metric['value'])
        
        slowest = []
        for endpoint, times in endpoint_times.items():
            avg_time = sum(times) / len(times)
            slowest.append({
                'endpoint': endpoint,
                'avg_response_time': avg_time,
                'request_count': len(times)
            })
        
        return sorted(slowest, key=lambda x: x['avg_response_time'], reverse=True)[:top_n]
    
    def _get_most_active_hours(self, metrics: List[Dict]) -> Dict[int, int]:
        """Retorna horas mais ativas"""
        hour_counts = defaultdict(int)
        for metric in metrics:
            timestamp = datetime.fromtimestamp(metric['timestamp'])
            hour = timestamp.hour
            hour_counts[hour] += 1
        
        return dict(sorted(hour_counts.items(), key=lambda x: x[1], reverse=True))
    
    def _detect_seasonality(self, metrics: List[Dict]) -> Dict[str, Any]:
        """Detecta sazonalidade nos dados"""
        # Implementação simplificada
        return {
            'has_seasonality': False,
            'pattern': 'none'
        }
    
    def _generate_forecast(self, metrics: List[Dict]) -> Dict[str, Any]:
        """Gera previsão simples"""
        if len(metrics) < 7:
            return {'error': 'Insufficient data for forecasting'}
        
        # Média móvel simples
        recent_values = [m['value'] for m in metrics[-7:]]
        forecast_value = sum(recent_values) / len(recent_values)
        
        return {
            'forecast_value': forecast_value,
            'confidence': 0.7,
            'method': 'simple_moving_average'
        }
    
    def export_data(self, format_type: str = 'json') -> str:
        """Exporta dados do dashboard"""
        with self.lock:
            export_data = {
                'timestamp': time.time(),
                'kpis': self.kpis,
                'metrics_summary': {
                    name: self.get_metric_summary(name)
                    for name in self.metrics.keys()
                }
            }
            
            if format_type == 'json':
                return json.dumps(export_data, indent=2)
            else:
                return str(export_data)

# Instância global do Analytics Dashboard
analytics_dashboard = AnalyticsDashboard()

def track_metric(metric_name: str, category: str = 'general'):
    """Decorator para tracking de métricas"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = f(*args, **kwargs)
                
                # Registrar métrica de sucesso
                duration = (time.time() - start_time) * 1000  # em ms
                analytics_dashboard.record_metric(
                    metric_name=metric_name,
                    value=duration,
                    category=category,
                    metadata={
                        'endpoint': f.__name__,
                        'status': 'success'
                    }
                )
                
                return result
            except Exception as e:
                # Registrar métrica de erro
                duration = (time.time() - start_time) * 1000
                analytics_dashboard.record_metric(
                    metric_name=metric_name,
                    value=duration,
                    category=category,
                    metadata={
                        'endpoint': f.__name__,
                        'status': 'error',
                        'error': str(e)
                    }
                )
                raise
        
        return decorated_function
    return decorator 