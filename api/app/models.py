"""
Modelos SQLAlchemy para o banco de dados.
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from werkzeug.security import generate_password_hash, check_password_hash
import structlog

logger = structlog.get_logger()

Base = declarative_base()

class User(Base):
    """Modelo de usuário."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default='user')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    audit_logs = relationship("AuditLog", back_populates="user")
    predictions = relationship("Prediction", back_populates="user")
    
    def set_password(self, password):
        """Define a senha do usuário."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica a senha do usuário."""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Converte para dicionário (sem senha)."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class AuditLog(Base):
    """Modelo de log de auditoria."""
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    action = Column(String(100), nullable=False)
    resource = Column(String(100), nullable=False)
    details = Column(Text)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    user = relationship("User", back_populates="audit_logs")
    
    def to_dict(self):
        """Converte para dicionário."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'resource': self.resource,
            'details': self.details,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Prediction(Base):
    """Modelo para armazenar predições."""
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    model_type = Column(String(50), nullable=False)  # 'fraud' ou 'intrusion'
    input_data = Column(Text, nullable=False)  # JSON string
    prediction_result = Column(String(50), nullable=False)
    confidence = Column(Float)
    processing_time = Column(Float)  # em segundos
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    user = relationship("User", back_populates="predictions")
    
    def to_dict(self):
        """Converte para dicionário."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'model_type': self.model_type,
            'input_data': self.input_data,
            'prediction_result': self.prediction_result,
            'confidence': self.confidence,
            'processing_time': self.processing_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class BlockchainBlock(Base):
    """Modelo para armazenar blocos da blockchain."""
    __tablename__ = 'blockchain_blocks'
    
    id = Column(Integer, primary_key=True)
    block_index = Column(Integer, unique=True, nullable=False)
    timestamp = Column(Float, nullable=False)
    data = Column(Text, nullable=False)
    previous_hash = Column(String(64), nullable=False)
    hash = Column(String(64), unique=True, nullable=False)
    nonce = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Converte para dicionário."""
        return {
            'id': self.id,
            'block_index': self.block_index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'hash': self.hash,
            'nonce': self.nonce,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class VulnerabilityScan(Base):
    """Modelo para armazenar scans de vulnerabilidade."""
    __tablename__ = 'vulnerability_scans'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    url = Column(String(500), nullable=False)
    scan_results = Column(Text, nullable=False)  # JSON string
    vulnerabilities_found = Column(Integer, default=0)
    scan_duration = Column(Float)  # em segundos
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Converte para dicionário."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'url': self.url,
            'scan_results': self.scan_results,
            'vulnerabilities_found': self.vulnerabilities_found,
            'scan_duration': self.scan_duration,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class SystemMetrics(Base):
    """Modelo para armazenar métricas do sistema."""
    __tablename__ = 'system_metrics'
    
    id = Column(Integer, primary_key=True)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(20))
    tags = Column(Text)  # JSON string para tags adicionais
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Converte para dicionário."""
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'metric_unit': self.metric_unit,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Funções utilitárias para o banco de dados
def init_db(database_url):
    """
    Inicializa o banco de dados.
    
    Args:
        database_url: URL de conexão com o banco
    """
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    logger.info("Banco de dados inicializado", database_url=database_url)

def get_session(database_url):
    """
    Cria uma sessão do banco de dados.
    
    Args:
        database_url: URL de conexão com o banco
        
    Returns:
        Sessão do SQLAlchemy
    """
    engine = create_engine(database_url)
    Session = sessionmaker(bind=engine)
    return Session()

def create_default_users(session):
    """
    Cria usuários padrão se não existirem.
    
    Args:
        session: Sessão do banco de dados
    """
    # Verifica se já existem usuários
    if session.query(User).count() == 0:
        # Cria usuário admin
        admin = User(
            username='admin',
            email='admin@security.com',
            role='admin'
        )
        admin.set_password('admin123')
        
        # Cria usuário padrão
        user = User(
            username='user',
            email='user@security.com',
            role='user'
        )
        user.set_password('user123')
        
        session.add(admin)
        session.add(user)
        session.commit()
        
        logger.info("Usuários padrão criados")
    else:
        logger.info("Usuários já existem, pulando criação") 