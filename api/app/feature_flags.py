"""
Sistema de Feature Flags para controle de funcionalidades.
"""
import os
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from enum import Enum
import structlog

logger = structlog.get_logger()

class FeatureFlagType(Enum):
    """Tipos de feature flags."""
    BOOLEAN = "boolean"
    PERCENTAGE = "percentage"
    USER_LIST = "user_list"
    TIME_BASED = "time_based"

class FeatureFlag:
    """Representa uma feature flag."""
    
    def __init__(
        self,
        name: str,
        flag_type: FeatureFlagType,
        enabled: bool = False,
        description: str = "",
        **kwargs
    ):
        self.name = name
        self.flag_type = flag_type
        self.enabled = enabled
        self.description = description
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        
        # Configurações específicas por tipo
        if flag_type == FeatureFlagType.PERCENTAGE:
            self.percentage = kwargs.get('percentage', 0)
        elif flag_type == FeatureFlagType.USER_LIST:
            self.user_list = kwargs.get('user_list', [])
        elif flag_type == FeatureFlagType.TIME_BASED:
            self.start_time = kwargs.get('start_time')
            self.end_time = kwargs.get('end_time')
    
    def is_enabled_for_user(self, user_id: str = None, user_role: str = None) -> bool:
        """Verifica se a flag está habilitada para um usuário específico."""
        if not self.enabled:
            return False
        
        if self.flag_type == FeatureFlagType.BOOLEAN:
            return True
        
        elif self.flag_type == FeatureFlagType.PERCENTAGE:
            if user_id:
                # Hash simples do user_id para determinar se está no percentual
                hash_value = hash(user_id) % 100
                return hash_value < self.percentage
            return False
        
        elif self.flag_type == FeatureFlagType.USER_LIST:
            return user_id in self.user_list if user_id else False
        
        elif self.flag_type == FeatureFlagType.TIME_BASED:
            now = datetime.now()
            if self.start_time and now < self.start_time:
                return False
            if self.end_time and now > self.end_time:
                return False
            return True
        
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        data = {
            'name': self.name,
            'type': self.flag_type.value,
            'enabled': self.enabled,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        
        if self.flag_type == FeatureFlagType.PERCENTAGE:
            data['percentage'] = self.percentage
        elif self.flag_type == FeatureFlagType.USER_LIST:
            data['user_list'] = self.user_list
        elif self.flag_type == FeatureFlagType.TIME_BASED:
            data['start_time'] = self.start_time.isoformat() if self.start_time else None
            data['end_time'] = self.end_time.isoformat() if self.end_time else None
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FeatureFlag':
        """Cria a partir de dicionário."""
        flag_type = FeatureFlagType(data['type'])
        
        kwargs = {}
        if flag_type == FeatureFlagType.PERCENTAGE:
            kwargs['percentage'] = data.get('percentage', 0)
        elif flag_type == FeatureFlagType.USER_LIST:
            kwargs['user_list'] = data.get('user_list', [])
        elif flag_type == FeatureFlagType.TIME_BASED:
            start_time = data.get('start_time')
            end_time = data.get('end_time')
            if start_time:
                kwargs['start_time'] = datetime.fromisoformat(start_time)
            if end_time:
                kwargs['end_time'] = datetime.fromisoformat(end_time)
        
        flag = cls(
            name=data['name'],
            flag_type=flag_type,
            enabled=data.get('enabled', False),
            description=data.get('description', ''),
            **kwargs
        )
        
        flag.created_at = datetime.fromisoformat(data['created_at'])
        flag.updated_at = datetime.fromisoformat(data['updated_at'])
        
        return flag

class FeatureFlagManager:
    """Gerenciador de feature flags."""
    
    def __init__(self, config_file: str = None):
        self.flags: Dict[str, FeatureFlag] = {}
        self.config_file = config_file or 'feature_flags.json'
        self.load_flags()
        self.setup_default_flags()
    
    def setup_default_flags(self):
        """Configura flags padrão do sistema."""
        default_flags = [
            FeatureFlag(
                name="advanced_fraud_detection",
                flag_type=FeatureFlagType.BOOLEAN,
                enabled=True,
                description="Habilita detecção avançada de fraude"
            ),
            FeatureFlag(
                name="real_time_monitoring",
                flag_type=FeatureFlagType.PERCENTAGE,
                enabled=True,
                description="Monitoramento em tempo real para 50% dos usuários",
                percentage=50
            ),
            FeatureFlag(
                name="beta_features",
                flag_type=FeatureFlagType.USER_LIST,
                enabled=True,
                description="Funcionalidades beta para usuários específicos",
                user_list=["admin"]
            ),
            FeatureFlag(
                name="maintenance_mode",
                flag_type=FeatureFlagType.TIME_BASED,
                enabled=False,
                description="Modo de manutenção programado",
                start_time=datetime.now() + timedelta(hours=1),
                end_time=datetime.now() + timedelta(hours=2)
            )
        ]
        
        for flag in default_flags:
            if flag.name not in self.flags:
                self.flags[flag.name] = flag
        
        self.save_flags()
    
    def add_flag(self, flag: FeatureFlag) -> bool:
        """Adiciona uma nova feature flag."""
        try:
            self.flags[flag.name] = flag
            self.save_flags()
            logger.info("Feature flag adicionada", flag_name=flag.name)
            return True
        except Exception as e:
            logger.error("Erro ao adicionar feature flag", flag_name=flag.name, error=str(e))
            return False
    
    def update_flag(self, name: str, **kwargs) -> bool:
        """Atualiza uma feature flag existente."""
        if name not in self.flags:
            return False
        
        try:
            flag = self.flags[name]
            
            for key, value in kwargs.items():
                if hasattr(flag, key):
                    setattr(flag, key, value)
            
            flag.updated_at = datetime.now()
            self.save_flags()
            
            logger.info("Feature flag atualizada", flag_name=name)
            return True
        except Exception as e:
            logger.error("Erro ao atualizar feature flag", flag_name=name, error=str(e))
            return False
    
    def remove_flag(self, name: str) -> bool:
        """Remove uma feature flag."""
        try:
            if name in self.flags:
                del self.flags[name]
                self.save_flags()
                logger.info("Feature flag removida", flag_name=name)
                return True
            return False
        except Exception as e:
            logger.error("Erro ao remover feature flag", flag_name=name, error=str(e))
            return False
    
    def get_flag(self, name: str) -> Optional[FeatureFlag]:
        """Obtém uma feature flag por nome."""
        return self.flags.get(name)
    
    def is_enabled(self, flag_name: str, user_id: str = None, user_role: str = None) -> bool:
        """Verifica se uma feature flag está habilitada."""
        flag = self.get_flag(flag_name)
        if not flag:
            return False
        
        return flag.is_enabled_for_user(user_id, user_role)
    
    def get_all_flags(self) -> List[FeatureFlag]:
        """Retorna todas as feature flags."""
        return list(self.flags.values())
    
    def load_flags(self):
        """Carrega flags do arquivo de configuração."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                self.flags = {}
                for flag_data in data.get('flags', []):
                    flag = FeatureFlag.from_dict(flag_data)
                    self.flags[flag.name] = flag
                
                logger.info("Feature flags carregadas", count=len(self.flags))
        except Exception as e:
            logger.error("Erro ao carregar feature flags", error=str(e))
    
    def save_flags(self):
        """Salva flags no arquivo de configuração."""
        try:
            data = {
                'flags': [flag.to_dict() for flag in self.flags.values()],
                'updated_at': datetime.now().isoformat()
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.info("Feature flags salvas", count=len(self.flags))
        except Exception as e:
            logger.error("Erro ao salvar feature flags", error=str(e))

# Instância global
feature_manager = FeatureFlagManager()

def feature_flag(flag_name: str, user_id: str = None, user_role: str = None):
    """Decorator para feature flags."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if feature_manager.is_enabled(flag_name, user_id, user_role):
                return func(*args, **kwargs)
            else:
                logger.info("Feature flag desabilitada", flag_name=flag_name, function=func.__name__)
                return None
        return wrapper
    return decorator

def require_feature_flag(flag_name: str, user_id: str = None, user_role: str = None):
    """Decorator que requer feature flag habilitada."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if feature_manager.is_enabled(flag_name, user_id, user_role):
                return func(*args, **kwargs)
            else:
                raise Exception(f"Feature flag '{flag_name}' não está habilitada")
        return wrapper
    return decorator 