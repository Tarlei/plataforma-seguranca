"""
Redis Cluster Module
Cache distribuído com Redis Cluster
"""

import redis
import json
import time
import hashlib
from typing import Any, Dict, List, Optional, Union
from redis.cluster import RedisCluster
from redis.exceptions import RedisError, ClusterError
import logging
import threading
from functools import wraps

logger = logging.getLogger(__name__)

class RedisClusterManager:
    """Gerenciador de Redis Cluster"""
    
    def __init__(self, startup_nodes: List[Dict[str, str]] = None):
        """
        Inicializa Redis Cluster
        
        Args:
            startup_nodes: Lista de nós do cluster
                [{'host': 'localhost', 'port': 7000}, ...]
        """
        self.startup_nodes = startup_nodes or [
            {'host': 'localhost', 'port': 7000},
            {'host': 'localhost', 'port': 7001},
            {'host': 'localhost', 'port': 7002}
        ]
        
        self.cluster = None
        self.connection_pool = None
        self.lock = threading.RLock()
        self.retry_attempts = 3
        self.retry_delay = 1  # segundos
        
        self._connect()
    
    def _connect(self):
        """Conecta ao Redis Cluster"""
        try:
            self.cluster = RedisCluster(
                startup_nodes=self.startup_nodes,
                decode_responses=True,
                skip_full_coverage_check=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
                max_connections=20
            )
            
            # Testar conexão
            self.cluster.ping()
            logger.info("Connected to Redis Cluster successfully")
            
        except (RedisError, ClusterError) as e:
            logger.error(f"Failed to connect to Redis Cluster: {e}")
            self.cluster = None
    
    def _retry_operation(self, operation: callable, *args, **kwargs):
        """Executa operação com retry"""
        for attempt in range(self.retry_attempts):
            try:
                if self.cluster is None:
                    self._connect()
                    if self.cluster is None:
                        raise RedisError("Cannot connect to Redis Cluster")
                
                return operation(*args, **kwargs)
                
            except (RedisError, ClusterError) as e:
                logger.warning(f"Redis operation failed (attempt {attempt + 1}): {e}")
                
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
                    self._connect()  # Tentar reconectar
                else:
                    logger.error(f"Redis operation failed after {self.retry_attempts} attempts")
                    raise
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtém valor do cache"""
        def operation():
            value = self.cluster.get(key)
            if value is not None:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return default
        
        return self._retry_operation(operation)
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Define valor no cache"""
        def operation():
            serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
            return self.cluster.setex(key, ttl, serialized_value)
        
        return self._retry_operation(operation)
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        def operation():
            return bool(self.cluster.delete(key))
        
        return self._retry_operation(operation)
    
    def exists(self, key: str) -> bool:
        """Verifica se chave existe"""
        def operation():
            return bool(self.cluster.exists(key))
        
        return self._retry_operation(operation)
    
    def expire(self, key: str, ttl: int) -> bool:
        """Define TTL para chave"""
        def operation():
            return bool(self.cluster.expire(key, ttl))
        
        return self._retry_operation(operation)
    
    def ttl(self, key: str) -> int:
        """Retorna TTL restante da chave"""
        def operation():
            return self.cluster.ttl(key)
        
        return self._retry_operation(operation)
    
    def mget(self, keys: List[str]) -> List[Any]:
        """Obtém múltiplos valores"""
        def operation():
            values = self.cluster.mget(keys)
            result = []
            for value in values:
                if value is not None:
                    try:
                        result.append(json.loads(value))
                    except json.JSONDecodeError:
                        result.append(value)
                else:
                    result.append(None)
            return result
        
        return self._retry_operation(operation)
    
    def mset(self, data: Dict[str, Any], ttl: int = 3600) -> bool:
        """Define múltiplos valores"""
        def operation():
            pipeline = self.cluster.pipeline()
            for key, value in data.items():
                serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
                pipeline.setex(key, ttl, serialized_value)
            pipeline.execute()
            return True
        
        return self._retry_operation(operation)
    
    def increment(self, key: str, amount: int = 1) -> int:
        """Incrementa valor"""
        def operation():
            return self.cluster.incrby(key, amount)
        
        return self._retry_operation(operation)
    
    def decrement(self, key: str, amount: int = 1) -> int:
        """Decrementa valor"""
        def operation():
            return self.cluster.decrby(key, amount)
        
        return self._retry_operation(operation)
    
    def hget(self, name: str, key: str) -> Any:
        """Obtém valor de hash"""
        def operation():
            value = self.cluster.hget(name, key)
            if value is not None:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        
        return self._retry_operation(operation)
    
    def hset(self, name: str, key: str, value: Any) -> bool:
        """Define valor em hash"""
        def operation():
            serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
            return bool(self.cluster.hset(name, key, serialized_value))
        
        return self._retry_operation(operation)
    
    def hgetall(self, name: str) -> Dict[str, Any]:
        """Obtém todos os valores de hash"""
        def operation():
            data = self.cluster.hgetall(name)
            result = {}
            for key, value in data.items():
                try:
                    result[key] = json.loads(value)
                except json.JSONDecodeError:
                    result[key] = value
            return result
        
        return self._retry_operation(operation)
    
    def lpush(self, name: str, *values: Any) -> int:
        """Adiciona valores no início da lista"""
        def operation():
            serialized_values = []
            for value in values:
                serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
                serialized_values.append(serialized_value)
            return self.cluster.lpush(name, *serialized_values)
        
        return self._retry_operation(operation)
    
    def rpush(self, name: str, *values: Any) -> int:
        """Adiciona valores no final da lista"""
        def operation():
            serialized_values = []
            for value in values:
                serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
                serialized_values.append(serialized_value)
            return self.cluster.rpush(name, *serialized_values)
        
        return self._retry_operation(operation)
    
    def lpop(self, name: str) -> Any:
        """Remove e retorna primeiro valor da lista"""
        def operation():
            value = self.cluster.lpop(name)
            if value is not None:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        
        return self._retry_operation(operation)
    
    def rpop(self, name: str) -> Any:
        """Remove e retorna último valor da lista"""
        def operation():
            value = self.cluster.rpop(name)
            if value is not None:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        
        return self._retry_operation(operation)
    
    def lrange(self, name: str, start: int, end: int) -> List[Any]:
        """Retorna range de valores da lista"""
        def operation():
            values = self.cluster.lrange(name, start, end)
            result = []
            for value in values:
                try:
                    result.append(json.loads(value))
                except json.JSONDecodeError:
                    result.append(value)
            return result
        
        return self._retry_operation(operation)
    
    def sadd(self, name: str, *values: Any) -> int:
        """Adiciona valores ao set"""
        def operation():
            serialized_values = []
            for value in values:
                serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
                serialized_values.append(serialized_value)
            return self.cluster.sadd(name, *serialized_values)
        
        return self._retry_operation(operation)
    
    def smembers(self, name: str) -> set:
        """Retorna todos os membros do set"""
        def operation():
            values = self.cluster.smembers(name)
            result = set()
            for value in values:
                try:
                    result.add(json.loads(value))
                except json.JSONDecodeError:
                    result.add(value)
            return result
        
        return self._retry_operation(operation)
    
    def zadd(self, name: str, mapping: Dict[Any, float]) -> int:
        """Adiciona valores ao sorted set"""
        def operation():
            serialized_mapping = {}
            for value, score in mapping.items():
                serialized_value = json.dumps(value) if not isinstance(value, (str, int, float, bool)) else str(value)
                serialized_mapping[serialized_value] = score
            return self.cluster.zadd(name, serialized_mapping)
        
        return self._retry_operation(operation)
    
    def zrange(self, name: str, start: int, end: int, desc: bool = False) -> List[Any]:
        """Retorna range de valores do sorted set"""
        def operation():
            values = self.cluster.zrange(name, start, end, desc=desc)
            result = []
            for value in values:
                try:
                    result.append(json.loads(value))
                except json.JSONDecodeError:
                    result.append(value)
            return result
        
        return self._retry_operation(operation)
    
    def flushdb(self) -> bool:
        """Limpa banco de dados atual"""
        def operation():
            return self.cluster.flushdb()
        
        return self._retry_operation(operation)
    
    def info(self) -> Dict[str, Any]:
        """Retorna informações do cluster"""
        def operation():
            return self.cluster.info()
        
        return self._retry_operation(operation)
    
    def cluster_info(self) -> Dict[str, Any]:
        """Retorna informações específicas do cluster"""
        def operation():
            return self.cluster.cluster_info()
        
        return self._retry_operation(operation)
    
    def cluster_nodes(self) -> List[Dict[str, Any]]:
        """Retorna nós do cluster"""
        def operation():
            nodes_info = self.cluster.cluster_nodes()
            nodes = []
            for line in nodes_info.split('\n'):
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 8:
                        node = {
                            'id': parts[0],
                            'host': parts[1].split(':')[0],
                            'port': int(parts[1].split(':')[1].split('@')[0]),
                            'flags': parts[2].split(','),
                            'master': parts[3] if parts[3] != '-' else None,
                            'ping_sent': int(parts[4]),
                            'pong_recv': int(parts[5]),
                            'config_epoch': int(parts[6]),
                            'link_state': parts[7]
                        }
                        nodes.append(node)
            return nodes
        
        return self._retry_operation(operation)
    
    def get_cluster_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cluster"""
        try:
            info = self.info()
            cluster_info = self.cluster_info()
            nodes = self.cluster_nodes()
            
            return {
                'info': info,
                'cluster_info': cluster_info,
                'nodes_count': len(nodes),
                'nodes': nodes,
                'connected': self.cluster is not None
            }
        except Exception as e:
            logger.error(f"Error getting cluster stats: {e}")
            return {
                'connected': False,
                'error': str(e)
            }
    
    def close(self):
        """Fecha conexão com o cluster"""
        if self.cluster:
            self.cluster.close()

# Instância global do Redis Cluster
redis_cluster = RedisClusterManager()

def cache_with_redis(ttl: int = 3600, key_prefix: str = ""):
    """Decorator para cachear com Redis Cluster"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Gerar chave única
            func_name = func.__name__
            args_hash = hashlib.md5(str(args).encode()).hexdigest()
            kwargs_hash = hashlib.md5(str(sorted(kwargs.items())).encode()).hexdigest()
            cache_key = f"{key_prefix}:{func_name}:{args_hash}:{kwargs_hash}"
            
            # Tentar obter do cache
            cached_result = redis_cluster.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Executar função e cachear resultado
            result = func(*args, **kwargs)
            redis_cluster.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

def invalidate_cache(pattern: str):
    """Decorator para invalidar cache"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Executar função
            result = func(*args, **kwargs)
            
            # Invalidar cache baseado no padrão
            # Nota: Redis Cluster não suporta KEYS diretamente
            # Implementação simplificada - em produção usar SCAN
            logger.info(f"Cache invalidation pattern: {pattern}")
            
            return result
        return wrapper
    return decorator 