"""
Módulo de monitoramento avançado e alertas.
"""
import time
import psutil
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
import structlog
from prometheus_client import Counter, Histogram, Gauge, Summary
from prometheus_client.exposition import start_http_server

logger = structlog.get_logger()

# Métricas Prometheus
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
ACTIVE_USERS = Gauge('active_users', 'Number of active users')
SYSTEM_MEMORY = Gauge('system_memory_bytes', 'System memory usage')
SYSTEM_CPU = Gauge('system_cpu_percent', 'System CPU usage')
PREDICTION_COUNT = Counter('predictions_total', 'Total predictions made', ['type', 'result'])
ERROR_COUNT = Counter('errors_total', 'Total errors', ['type', 'endpoint'])

class AlertManager:
    """Gerenciador de alertas."""
    
    def __init__(self):
        self.alerts: List[Dict] = []
        self.alert_handlers: List[Callable] = []
        self.thresholds = {
            'cpu_percent': 80.0,
            'memory_percent': 85.0,
            'error_rate': 5.0,
            'response_time': 2.0,  # segundos
            'active_users': 1000
        }
    
    def add_alert_handler(self, handler: Callable):
        """Adiciona um handler de alerta."""
        self.alert_handlers.append(handler)
    
    def check_thresholds(self, metrics: Dict):
        """Verifica se os thresholds foram ultrapassados."""
        alerts = []
        
        if metrics.get('cpu_percent', 0) > self.thresholds['cpu_percent']:
            alerts.append({
                'type': 'high_cpu',
                'message': f'CPU usage is {metrics["cpu_percent"]:.1f}%',
                'severity': 'warning',
                'timestamp': datetime.now()
            })
        
        if metrics.get('memory_percent', 0) > self.thresholds['memory_percent']:
            alerts.append({
                'type': 'high_memory',
                'message': f'Memory usage is {metrics["memory_percent"]:.1f}%',
                'severity': 'warning',
                'timestamp': datetime.now()
            })
        
        if metrics.get('error_rate', 0) > self.thresholds['error_rate']:
            alerts.append({
                'type': 'high_error_rate',
                'message': f'Error rate is {metrics["error_rate"]:.1f}%',
                'severity': 'critical',
                'timestamp': datetime.now()
            })
        
        if metrics.get('avg_response_time', 0) > self.thresholds['response_time']:
            alerts.append({
                'type': 'slow_response',
                'message': f'Average response time is {metrics["avg_response_time"]:.2f}s',
                'severity': 'warning',
                'timestamp': datetime.now()
            })
        
        # Enviar alertas
        for alert in alerts:
            self.send_alert(alert)
    
    def send_alert(self, alert: Dict):
        """Envia um alerta para todos os handlers."""
        self.alerts.append(alert)
        
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                logger.error("Failed to send alert", handler=str(handler), error=str(e))
        
        logger.warning("Alert triggered", alert=alert)

class SystemMonitor:
    """Monitor do sistema."""
    
    def __init__(self, alert_manager: AlertManager):
        self.alert_manager = alert_manager
        self.metrics_history: List[Dict] = []
        self.max_history_size = 1000
        self.monitoring_thread: Optional[threading.Thread] = None
        self._stop_monitoring = False
    
    def start_monitoring(self, interval: int = 30):
        """Inicia o monitoramento em background."""
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            return
        
        self._stop_monitoring = False
        self.monitoring_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitoring_thread.start()
        logger.info("System monitoring started", interval=interval)
    
    def stop_monitoring(self):
        """Para o monitoramento."""
        self._stop_monitoring = True
        if self.monitoring_thread:
            self.monitoring_thread.join()
        logger.info("System monitoring stopped")
    
    def _monitor_loop(self, interval: int):
        """Loop principal de monitoramento."""
        while not self._stop_monitoring:
            try:
                metrics = self.collect_metrics()
                self.update_prometheus_metrics(metrics)
                self.alert_manager.check_thresholds(metrics)
                self.store_metrics(metrics)
                
                time.sleep(interval)
            except Exception as e:
                logger.error("Error in monitoring loop", error=str(e))
                time.sleep(interval)
    
    def collect_metrics(self) -> Dict:
        """Coleta métricas do sistema."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        metrics = {
            'timestamp': datetime.now(),
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'memory_used': memory.used,
            'memory_total': memory.total,
            'disk_percent': disk.percent,
            'disk_used': disk.used,
            'disk_total': disk.total,
            'load_average': psutil.getloadavg() if hasattr(psutil, 'getloadavg') else None
        }
        
        # Atualizar métricas Prometheus
        SYSTEM_CPU.set(cpu_percent)
        SYSTEM_MEMORY.set(memory.used)
        
        return metrics
    
    def update_prometheus_metrics(self, metrics: Dict):
        """Atualiza métricas do Prometheus."""
        # Métricas já são atualizadas em collect_metrics
        pass
    
    def store_metrics(self, metrics: Dict):
        """Armazena métricas no histórico."""
        self.metrics_history.append(metrics)
        
        # Manter apenas as métricas mais recentes
        if len(self.metrics_history) > self.max_history_size:
            self.metrics_history = self.metrics_history[-self.max_history_size:]
    
    def get_metrics_summary(self, hours: int = 24) -> Dict:
        """Retorna resumo das métricas das últimas horas."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [
            m for m in self.metrics_history 
            if m['timestamp'] > cutoff_time
        ]
        
        if not recent_metrics:
            return {}
        
        cpu_values = [m['cpu_percent'] for m in recent_metrics]
        memory_values = [m['memory_percent'] for m in recent_metrics]
        
        return {
            'period_hours': hours,
            'cpu_avg': sum(cpu_values) / len(cpu_values),
            'cpu_max': max(cpu_values),
            'cpu_min': min(cpu_values),
            'memory_avg': sum(memory_values) / len(memory_values),
            'memory_max': max(memory_values),
            'memory_min': min(memory_values),
            'total_measurements': len(recent_metrics)
        }

class PerformanceMonitor:
    """Monitor de performance da aplicação."""
    
    def __init__(self):
        self.request_times: List[float] = []
        self.error_counts: Dict[str, int] = {}
        self.prediction_counts: Dict[str, int] = {}
        self.max_history_size = 1000
    
    def record_request(self, method: str, endpoint: str, status: int, duration: float):
        """Registra uma requisição HTTP."""
        REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=status).inc()
        REQUEST_DURATION.observe(duration)
        
        self.request_times.append(duration)
        if len(self.request_times) > self.max_history_size:
            self.request_times = self.request_times[-self.max_history_size:]
    
    def record_error(self, error_type: str, endpoint: str):
        """Registra um erro."""
        ERROR_COUNT.labels(type=error_type, endpoint=endpoint).inc()
        
        key = f"{error_type}:{endpoint}"
        self.error_counts[key] = self.error_counts.get(key, 0) + 1
    
    def record_prediction(self, prediction_type: str, result: str):
        """Registra uma predição."""
        PREDICTION_COUNT.labels(type=prediction_type, result=result).inc()
        
        key = f"{prediction_type}:{result}"
        self.prediction_counts[key] = self.prediction_counts.get(key, 0) + 1
    
    def get_performance_stats(self) -> Dict:
        """Retorna estatísticas de performance."""
        if not self.request_times:
            return {}
        
        return {
            'avg_response_time': sum(self.request_times) / len(self.request_times),
            'min_response_time': min(self.request_times),
            'max_response_time': max(self.request_times),
            'total_requests': len(self.request_times),
            'error_counts': self.error_counts.copy(),
            'prediction_counts': self.prediction_counts.copy()
        }

# Instâncias globais
alert_manager = AlertManager()
system_monitor = SystemMonitor(alert_manager)
performance_monitor = PerformanceMonitor()

def start_monitoring_server(port: int = 8000):
    """Inicia servidor de métricas do Prometheus."""
    try:
        start_http_server(port)
        logger.info("Prometheus metrics server started", port=port)
    except Exception as e:
        logger.error("Failed to start metrics server", error=str(e))

def setup_default_alert_handlers():
    """Configura handlers de alerta padrão."""
    
    def log_alert(alert: Dict):
        """Handler que apenas loga o alerta."""
        logger.warning("System alert", alert=alert)
    
    def email_alert(alert: Dict):
        """Handler que envia email (implementação básica)."""
        # Aqui você implementaria o envio de email
        logger.info("Email alert would be sent", alert=alert)
    
    def slack_alert(alert: Dict):
        """Handler que envia para Slack (implementação básica)."""
        # Aqui você implementaria o envio para Slack
        logger.info("Slack alert would be sent", alert=alert)
    
    alert_manager.add_alert_handler(log_alert)
    alert_manager.add_alert_handler(email_alert)
    alert_manager.add_alert_handler(slack_alert)

def init_monitoring():
    """Inicializa o sistema de monitoramento."""
    setup_default_alert_handlers()
    system_monitor.start_monitoring()
    start_monitoring_server()
    logger.info("Monitoring system initialized") 