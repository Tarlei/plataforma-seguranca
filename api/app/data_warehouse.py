"""
Data Warehouse Module
Armazenamento centralizado de dados para analytics
"""

import time
import json
import sqlite3
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import threading
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class DataWarehouse:
    """Sistema de Data Warehouse"""
    
    def __init__(self, db_path: str = 'data_warehouse.db'):
        self.db_path = db_path
        self.lock = threading.RLock()
        
        # Inicializar banco de dados
        self._initialize_database()
    
    def _initialize_database(self):
        """Inicializa banco de dados do warehouse"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Tabela de eventos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    event_data TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    user_id TEXT,
                    session_id TEXT,
                    metadata TEXT
                )
            ''')
            
            # Tabela de métricas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    category TEXT,
                    timestamp REAL NOT NULL,
                    metadata TEXT
                )
            ''')
            
            # Tabela de dimensões
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS dimensions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dimension_name TEXT NOT NULL,
                    dimension_value TEXT NOT NULL,
                    timestamp REAL NOT NULL
                )
            ''')
            
            # Tabela de fatos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fact_type TEXT NOT NULL,
                    fact_data TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    user_id TEXT,
                    session_id TEXT
                )
            ''')
            
            # Índices para performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON metrics(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_metrics_name ON metrics(metric_name)')
            
            conn.commit()
    
    def store_event(self, event_type: str, event_data: Dict, user_id: str = None, 
                   session_id: str = None, metadata: Dict = None):
        """Armazena evento no warehouse"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO events (event_type, event_data, timestamp, user_id, session_id, metadata)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    event_type,
                    json.dumps(event_data),
                    time.time(),
                    user_id,
                    session_id,
                    json.dumps(metadata) if metadata else None
                ))
                conn.commit()
    
    def store_metric(self, metric_name: str, metric_value: float, category: str = None, 
                    metadata: Dict = None):
        """Armazena métrica no warehouse"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO metrics (metric_name, metric_value, category, timestamp, metadata)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    metric_name,
                    metric_value,
                    category,
                    time.time(),
                    json.dumps(metadata) if metadata else None
                ))
                conn.commit()
    
    def store_dimension(self, dimension_name: str, dimension_value: str):
        """Armazena dimensão no warehouse"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO dimensions (dimension_name, dimension_value, timestamp)
                    VALUES (?, ?, ?)
                ''', (dimension_name, dimension_value, time.time()))
                conn.commit()
    
    def store_fact(self, fact_type: str, fact_data: Dict, user_id: str = None, 
                  session_id: str = None):
        """Armazena fato no warehouse"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO facts (fact_type, fact_data, timestamp, user_id, session_id)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    fact_type,
                    json.dumps(fact_data),
                    time.time(),
                    user_id,
                    session_id
                ))
                conn.commit()
    
    def query_events(self, event_type: str = None, start_time: float = None, 
                    end_time: float = None, user_id: str = None, limit: int = 1000) -> List[Dict]:
        """Consulta eventos"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = 'SELECT * FROM events WHERE 1=1'
                params = []
                
                if event_type:
                    query += ' AND event_type = ?'
                    params.append(event_type)
                
                if start_time:
                    query += ' AND timestamp >= ?'
                    params.append(start_time)
                
                if end_time:
                    query += ' AND timestamp <= ?'
                    params.append(end_time)
                
                if user_id:
                    query += ' AND user_id = ?'
                    params.append(user_id)
                
                query += ' ORDER BY timestamp DESC LIMIT ?'
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                return [
                    {
                        'id': row['id'],
                        'event_type': row['event_type'],
                        'event_data': json.loads(row['event_data']),
                        'timestamp': row['timestamp'],
                        'user_id': row['user_id'],
                        'session_id': row['session_id'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else None
                    }
                    for row in rows
                ]
    
    def query_metrics(self, metric_name: str = None, category: str = None, 
                     start_time: float = None, end_time: float = None, 
                     aggregation: str = 'none') -> List[Dict]:
        """Consulta métricas"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                if aggregation == 'none':
                    query = 'SELECT * FROM metrics WHERE 1=1'
                else:
                    query = f'''
                        SELECT 
                            metric_name,
                            category,
                            {aggregation}(metric_value) as metric_value,
                            COUNT(*) as count,
                            MIN(timestamp) as start_time,
                            MAX(timestamp) as end_time
                        FROM metrics 
                        WHERE 1=1
                    '''
                
                params = []
                
                if metric_name:
                    query += ' AND metric_name = ?'
                    params.append(metric_name)
                
                if category:
                    query += ' AND category = ?'
                    params.append(category)
                
                if start_time:
                    query += ' AND timestamp >= ?'
                    params.append(start_time)
                
                if end_time:
                    query += ' AND timestamp <= ?'
                    params.append(end_time)
                
                if aggregation != 'none':
                    query += ' GROUP BY metric_name, category'
                
                query += ' ORDER BY timestamp DESC'
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                return [
                    {
                        'metric_name': row['metric_name'],
                        'metric_value': row['metric_value'],
                        'category': row['category'],
                        'timestamp': row.get('timestamp'),
                        'metadata': json.loads(row['metadata']) if row.get('metadata') else None,
                        'count': row.get('count'),
                        'start_time': row.get('start_time'),
                        'end_time': row.get('end_time')
                    }
                    for row in rows
                ]
    
    def get_aggregated_metrics(self, metric_name: str, aggregation: str, 
                             time_window: str = '1d') -> Dict[str, Any]:
        """Retorna métricas agregadas"""
        end_time = time.time()
        
        if time_window == '1h':
            start_time = end_time - 3600
        elif time_window == '1d':
            start_time = end_time - 86400
        elif time_window == '7d':
            start_time = end_time - 604800
        elif time_window == '30d':
            start_time = end_time - 2592000
        else:
            start_time = end_time - 86400  # Default 1 dia
        
        metrics = self.query_metrics(
            metric_name=metric_name,
            start_time=start_time,
            end_time=end_time,
            aggregation=aggregation
        )
        
        return {
            'metric_name': metric_name,
            'aggregation': aggregation,
            'time_window': time_window,
            'data': metrics
        }
    
    def get_user_activity_summary(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Retorna resumo de atividade do usuário"""
        start_time = time.time() - (days * 24 * 3600)
        
        events = self.query_events(
            user_id=user_id,
            start_time=start_time,
            limit=10000
        )
        
        event_counts = {}
        session_durations = {}
        
        for event in events:
            event_type = event['event_type']
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            if event['session_id']:
                if event['session_id'] not in session_durations:
                    session_durations[event['session_id']] = {
                        'start': event['timestamp'],
                        'end': event['timestamp']
                    }
                else:
                    session_durations[event['session_id']]['end'] = event['timestamp']
        
        # Calcular durações de sessão
        total_duration = 0
        session_count = len(session_durations)
        
        for session_data in session_durations.values():
            duration = session_data['end'] - session_data['start']
            total_duration += duration
        
        avg_session_duration = total_duration / session_count if session_count > 0 else 0
        
        return {
            'user_id': user_id,
            'period_days': days,
            'total_events': len(events),
            'event_types': event_counts,
            'total_sessions': session_count,
            'avg_session_duration': avg_session_duration,
            'most_active_day': self._get_most_active_day(events)
        }
    
    def _get_most_active_day(self, events: List[Dict]) -> str:
        """Retorna o dia mais ativo"""
        day_counts = {}
        
        for event in events:
            date = datetime.fromtimestamp(event['timestamp']).strftime('%Y-%m-%d')
            day_counts[date] = day_counts.get(date, 0) + 1
        
        if day_counts:
            return max(day_counts.items(), key=lambda x: x[1])[0]
        return None
    
    def cleanup_old_data(self, days: int = 90):
        """Remove dados antigos"""
        cutoff_time = time.time() - (days * 24 * 3600)
        
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Remover eventos antigos
                cursor.execute('DELETE FROM events WHERE timestamp < ?', (cutoff_time,))
                events_deleted = cursor.rowcount
                
                # Remover métricas antigas
                cursor.execute('DELETE FROM metrics WHERE timestamp < ?', (cutoff_time,))
                metrics_deleted = cursor.rowcount
                
                # Remover fatos antigos
                cursor.execute('DELETE FROM facts WHERE timestamp < ?', (cutoff_time,))
                facts_deleted = cursor.rowcount
                
                conn.commit()
                
                logger.info(f"Cleaned up old data: {events_deleted} events, {metrics_deleted} metrics, {facts_deleted} facts")
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do banco de dados"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Contar registros por tabela
                cursor.execute('SELECT COUNT(*) FROM events')
                events_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM metrics')
                metrics_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM dimensions')
                dimensions_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM facts')
                facts_count = cursor.fetchone()[0]
                
                # Tamanho do arquivo
                file_size = Path(self.db_path).stat().st_size if Path(self.db_path).exists() else 0
                
                return {
                    'events_count': events_count,
                    'metrics_count': metrics_count,
                    'dimensions_count': dimensions_count,
                    'facts_count': facts_count,
                    'total_records': events_count + metrics_count + dimensions_count + facts_count,
                    'file_size_mb': file_size / (1024 * 1024)
                }

# Instância global do Data Warehouse
data_warehouse = DataWarehouse()

def warehouse_event(event_type: str):
    """Decorator para armazenar eventos no warehouse"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = f(*args, **kwargs)
                
                # Armazenar evento de sucesso
                data_warehouse.store_event(
                    event_type=event_type,
                    event_data={
                        'function': f.__name__,
                        'status': 'success',
                        'duration': time.time() - start_time
                    },
                    user_id=getattr(g, 'user_id', None),
                    session_id=request.headers.get('X-Session-ID')
                )
                
                return result
            except Exception as e:
                # Armazenar evento de erro
                data_warehouse.store_event(
                    event_type=event_type,
                    event_data={
                        'function': f.__name__,
                        'status': 'error',
                        'error': str(e),
                        'duration': time.time() - start_time
                    },
                    user_id=getattr(g, 'user_id', None),
                    session_id=request.headers.get('X-Session-ID')
                )
                raise
        
        return decorated_function
    return decorator 