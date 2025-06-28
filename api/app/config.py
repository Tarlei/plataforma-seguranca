"""
Configuração centralizada da aplicação.
"""
import os
from typing import List, Optional

class Config:
    """Configuração base da aplicação."""
    
    # Configuração da API
    API_HOST = os.getenv('API_HOST', '0.0.0.0')
    API_PORT = int(os.getenv('API_PORT', 5000))
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Segurança
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 3600))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = os.getenv('LOG_FORMAT', 'text')
    
    # Monitoramento
    ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'True').lower() == 'true'
    METRICS_PORT = int(os.getenv('METRICS_PORT', 9090))
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///security_platform.db')
    
    # External APIs
    KAGGLE_API_KEY = os.getenv('KAGGLE_API_KEY')
    KAGGLE_USERNAME = os.getenv('KAGGLE_USERNAME')

class DevelopmentConfig(Config):
    """Configuração para desenvolvimento."""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configuração para produção."""
    DEBUG = False
    TESTING = False
    
    # Em produção, sempre usar HTTPS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '').split(',')
    
    # Logging estruturado em produção
    LOG_FORMAT = 'json'

class TestingConfig(Config):
    """Configuração para testes."""
    TESTING = True
    DEBUG = True
    
    # Usar banco de dados em memória para testes
    DATABASE_URL = 'sqlite:///:memory:'

# Mapeamento de configurações
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name: Optional[str] = None) -> Config:
    """Retorna a configuração baseada no ambiente."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default']) 