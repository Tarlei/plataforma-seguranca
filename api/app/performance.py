"""
Performance Optimization Module
Otimizações de performance para a API
"""

import time
import functools
import asyncio
from typing import Any, Callable, Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading
import multiprocessing
from cachetools import TTLCache, LRUCache
import psutil
import gc
from flask import current_app, request, g
import logging

logger = logging.getLogger(__name__)

class PerformanceMonitor:
    """Monitor de performance da aplicação"""
    
    def __init__(self):
        self.metrics = {
            'response_times': [],
            'memory_usage': [],
            'cpu_usage': [],
            'cache_hits': 0,
            'cache_misses': 0,
            'db_queries': 0,
            'slow_queries': []
        }
        self.lock = threading.Lock()
    
    def record_response_time(self, endpoint: str, duration: float):
        """Registra tempo de resposta"""
        with self.lock:
            self.metrics['response_times'].append({
                'endpoint': endpoint,
                'duration': duration,
                'timestamp': time.time()
            })
            # Manter apenas os últimos 1000 registros
            if len(self.metrics['response_times']) > 1000:
                self.metrics['response_times'] = self.metrics['response_times'][-1000:]
    
    def record_memory_usage(self):
        """Registra uso de memória"""
        with self.lock:
            process = psutil.Process()
            memory_info = process.memory_info()
            self.metrics['memory_usage'].append({
                'rss': memory_info.rss,
                'vms': memory_info.vms,
                'timestamp': time.time()
            })
    
    def record_cpu_usage(self):
        """Registra uso de CPU"""
        with self.lock:
            process = psutil.Process()
            cpu_percent = process.cpu_percent()
            self.metrics['cpu_usage'].append({
                'cpu_percent': cpu_percent,
                'timestamp': time.time()
            })
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de performance"""
        with self.lock:
            response_times = [rt['duration'] for rt in self.metrics['response_times']]
            
            return {
                'response_times': {
                    'count': len(response_times),
                    'avg': sum(response_times) / len(response_times) if response_times else 0,
                    'min': min(response_times) if response_times else 0,
                    'max': max(response_times) if response_times else 0,
                    'p95': sorted(response_times)[int(len(response_times) * 0.95)] if response_times else 0,
                    'p99': sorted(response_times)[int(len(response_times) * 0.99)] if response_times else 0
                },
                'memory_usage': {
                    'current_rss': self.metrics['memory_usage'][-1]['rss'] if self.metrics['memory_usage'] else 0,
                    'current_vms': self.metrics['memory_usage'][-1]['vms'] if self.metrics['memory_usage'] else 0,
                    'avg_rss': sum(m['rss'] for m in self.metrics['memory_usage']) / len(self.metrics['memory_usage']) if self.metrics['memory_usage'] else 0
                },
                'cpu_usage': {
                    'current': self.metrics['cpu_usage'][-1]['cpu_percent'] if self.metrics['cpu_usage'] else 0,
                    'avg': sum(c['cpu_percent'] for c in self.metrics['cpu_usage']) / len(self.metrics['cpu_usage']) if self.metrics['cpu_usage'] else 0
                },
                'cache': {
                    'hits': self.metrics['cache_hits'],
                    'misses': self.metrics['cache_misses'],
                    'hit_rate': self.metrics['cache_hits'] / (self.metrics['cache_hits'] + self.metrics['cache_misses']) if (self.metrics['cache_hits'] + self.metrics['cache_misses']) > 0 else 0
                },
                'database': {
                    'total_queries': self.metrics['db_queries'],
                    'slow_queries_count': len(self.metrics['slow_queries'])
                }
            }

# Instância global do monitor
performance_monitor = PerformanceMonitor()

class CacheManager:
    """Gerenciador de cache otimizado"""
    
    def __init__(self):
        # Cache em memória com TTL
        self.memory_cache = TTLCache(maxsize=10000, ttl=3600)  # 1 hora
        # Cache LRU para dados frequentemente acessados
        self.lru_cache = LRUCache(maxsize=5000)
        # Cache para resultados de ML
        self.ml_cache = TTLCache(maxsize=1000, ttl=1800)  # 30 minutos
        # Cache para dados de blockchain
        self.blockchain_cache = TTLCache(maxsize=500, ttl=7200)  # 2 horas
        
        self.lock = threading.RLock()
    
    def get(self, key: str, cache_type: str = 'memory') -> Optional[Any]:
        """Obtém valor do cache"""
        cache = self._get_cache(cache_type)
        if cache is None:
            return None
        
        with self.lock:
            value = cache.get(key)
            if value is not None:
                performance_monitor.metrics['cache_hits'] += 1
                return value
            else:
                performance_monitor.metrics['cache_misses'] += 1
                return None
    
    def set(self, key: str, value: Any, cache_type: str = 'memory'):
        """Define valor no cache"""
        cache = self._get_cache(cache_type)
        if cache is not None:
            with self.lock:
                cache[key] = value
    
    def delete(self, key: str, cache_type: str = 'memory'):
        """Remove valor do cache"""
        cache = self._get_cache(cache_type)
        if cache is not None:
            with self.lock:
                cache.pop(key, None)
    
    def clear(self, cache_type: str = 'memory'):
        """Limpa cache específico"""
        cache = self._get_cache(cache_type)
        if cache is not None:
            with self.lock:
                cache.clear()
    
    def _get_cache(self, cache_type: str):
        """Retorna cache específico"""
        caches = {
            'memory': self.memory_cache,
            'lru': self.lru_cache,
            'ml': self.ml_cache,
            'blockchain': self.blockchain_cache
        }
        return caches.get(cache_type)
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas dos caches"""
        return {
            'memory_cache': {
                'size': len(self.memory_cache),
                'maxsize': self.memory_cache.maxsize,
                'ttl': self.memory_cache.ttl
            },
            'lru_cache': {
                'size': len(self.lru_cache),
                'maxsize': self.lru_cache.maxsize
            },
            'ml_cache': {
                'size': len(self.ml_cache),
                'maxsize': self.ml_cache.maxsize,
                'ttl': self.ml_cache.ttl
            },
            'blockchain_cache': {
                'size': len(self.blockchain_cache),
                'maxsize': self.blockchain_cache.maxsize,
                'ttl': self.blockchain_cache.ttl
            }
        }

# Instância global do cache manager
cache_manager = CacheManager()

class DatabaseOptimizer:
    """Otimizador de consultas de banco de dados"""
    
    def __init__(self):
        self.query_cache = TTLCache(maxsize=1000, ttl=1800)  # 30 minutos
        self.slow_query_threshold = 1.0  # 1 segundo
        self.lock = threading.Lock()
    
    def optimize_query(self, query: str) -> str:
        """Otimiza query SQL"""
        # Implementar otimizações básicas
        optimized = query.strip()
        
        # Adicionar LIMIT se não existir
        if 'LIMIT' not in optimized.upper() and 'SELECT' in optimized.upper():
            optimized += ' LIMIT 1000'
        
        # Adicionar índices sugeridos
        if 'WHERE' in optimized.upper() and 'id' in optimized.lower():
            # Sugerir índice para colunas id
            pass
        
        return optimized
    
    def record_query(self, query: str, duration: float):
        """Registra execução de query"""
        with self.lock:
            performance_monitor.metrics['db_queries'] += 1
            
            if duration > self.slow_query_threshold:
                performance_monitor.metrics['slow_queries'].append({
                    'query': query,
                    'duration': duration,
                    'timestamp': time.time()
                })
                
                # Manter apenas as últimas 100 queries lentas
                if len(performance_monitor.metrics['slow_queries']) > 100:
                    performance_monitor.metrics['slow_queries'] = performance_monitor.metrics['slow_queries'][-100:]
    
    def get_slow_queries(self) -> List[Dict[str, Any]]:
        """Retorna queries lentas"""
        with self.lock:
            return performance_monitor.metrics['slow_queries'].copy()

# Instância global do otimizador de banco
db_optimizer = DatabaseOptimizer()

class AsyncProcessor:
    """Processador assíncrono para tarefas pesadas"""
    
    def __init__(self):
        self.thread_pool = ThreadPoolExecutor(max_workers=multiprocessing.cpu_count() * 2)
        self.process_pool = ProcessPoolExecutor(max_workers=multiprocessing.cpu_count())
        self.tasks = {}
    
    async def process_async(self, func: Callable, *args, **kwargs) -> Any:
        """Processa função de forma assíncrona"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.thread_pool, func, *args, **kwargs)
    
    def process_heavy_task(self, func: Callable, *args, **kwargs) -> Any:
        """Processa tarefa pesada em processo separado"""
        return self.process_pool.submit(func, *args, **kwargs)
    
    def shutdown(self):
        """Desliga os pools"""
        self.thread_pool.shutdown(wait=True)
        self.process_pool.shutdown(wait=True)

# Instância global do processador assíncrono
async_processor = AsyncProcessor()

def performance_decorator(func: Callable) -> Callable:
    """Decorator para monitorar performance de funções"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            duration = time.time() - start_time
            endpoint = f"{func.__module__}.{func.__name__}"
            performance_monitor.record_response_time(endpoint, duration)
            
            # Log de performance
            if duration > 1.0:  # Log de funções lentas
                logger.warning(f"Slow function: {endpoint} took {duration:.2f}s")
    
    return wrapper

def cache_result(ttl: int = 3600, cache_type: str = 'memory'):
    """Decorator para cachear resultados"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Criar chave única para o cache
            cache_key = f"{func.__module__}.{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
            
            # Tentar obter do cache
            cached_result = cache_manager.get(cache_key, cache_type)
            if cached_result is not None:
                return cached_result
            
            # Executar função e cachear resultado
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, cache_type)
            
            return result
        
        return wrapper
    return decorator

def optimize_memory():
    """Otimiza uso de memória"""
    # Forçar garbage collection
    gc.collect()
    
    # Limpar caches antigos
    cache_manager.clear('memory')
    
    # Registrar uso de memória
    performance_monitor.record_memory_usage()
    
    logger.info("Memory optimization completed")

def get_performance_metrics() -> Dict[str, Any]:
    """Retorna métricas de performance"""
    return {
        'performance': performance_monitor.get_performance_stats(),
        'cache': cache_manager.get_stats(),
        'system': {
            'cpu_count': multiprocessing.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'memory_available': psutil.virtual_memory().available,
            'disk_usage': psutil.disk_usage('/').percent
        }
    }

# Middleware para monitorar requests
def performance_middleware():
    """Middleware para monitorar performance de requests"""
    start_time = time.time()
    
    def after_request(response):
        duration = time.time() - start_time
        endpoint = request.endpoint or 'unknown'
        performance_monitor.record_response_time(endpoint, duration)
        
        # Adicionar headers de performance
        response.headers['X-Response-Time'] = f"{duration:.3f}s"
        response.headers['X-Cache-Hit-Rate'] = f"{performance_monitor.get_performance_stats()['cache']['hit_rate']:.2%}"
        
        return response
    
    return after_request 