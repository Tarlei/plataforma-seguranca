"""
Factory pattern para criação da aplicação Flask.
"""
from flask import Flask
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import structlog

from .config import get_config

def create_app(config_name=None):
    """
    Factory function para criar a aplicação Flask.
    
    Args:
        config_name: Nome da configuração a ser usada
        
    Returns:
        Flask app configurada
    """
    app = Flask(__name__)
    
    # Carrega configuração
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Configura logging estruturado
    setup_logging(app)
    
    # Configura CORS
    CORS(app, origins=config.CORS_ORIGINS)
    
    # Configura rate limiting
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=[f"{config.RATE_LIMIT_REQUESTS} per {config.RATE_LIMIT_WINDOW} seconds"]
    )
    
    # Registra blueprints
    register_blueprints(app)
    
    # Registra handlers de erro
    register_error_handlers(app)
    
    # Configura monitoramento se habilitado
    if config.ENABLE_METRICS:
        setup_monitoring(app)
    
    return app

def setup_logging(app):
    """Configura logging estruturado."""
    if app.config.get('LOG_FORMAT') == 'json':
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    else:
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.dev.ConsoleRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )

def register_blueprints(app):
    """Registra os blueprints da aplicação."""
    from .routes import api_bp
    
    app.register_blueprint(api_bp, url_prefix='/api')

def register_error_handlers(app):
    """Registra handlers de erro personalizados."""
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Endpoint não encontrado'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return {'error': 'Erro interno do servidor'}, 500
    
    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return {'error': 'Limite de requisições excedido'}, 429

def setup_monitoring(app):
    """Configura monitoramento com Prometheus."""
    try:
        from prometheus_client import Counter, Histogram
        from flask_prometheus_metrics import register_metrics
        
        # Métricas personalizadas
        request_counter = Counter(
            'http_requests_total',
            'Total de requisições HTTP',
            ['method', 'endpoint', 'status']
        )
        
        request_duration = Histogram(
            'http_request_duration_seconds',
            'Duração das requisições HTTP',
            ['method', 'endpoint']
        )
        
        # Registra métricas
        register_metrics(app, app_version="1.0.0", app_config="development")
        
        app.config['REQUEST_COUNTER'] = request_counter
        app.config['REQUEST_DURATION'] = request_duration
        
    except ImportError:
        # Prometheus não instalado, continuar sem monitoramento
        pass 