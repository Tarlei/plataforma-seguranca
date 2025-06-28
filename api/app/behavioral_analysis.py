"""
Behavioral Analysis Module
Análise comportamental de usuários e entidades
"""

import time
import json
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
import threading
import logging
from collections import defaultdict, deque
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class UserProfile:
    """Perfil comportamental do usuário"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.created_at = time.time()
        self.last_updated = time.time()
        
        # Padrões de comportamento
        self.login_patterns = deque(maxlen=100)
        self.session_patterns = deque(maxlen=100)
        self.activity_patterns = deque(maxlen=100)
        self.location_patterns = deque(maxlen=100)
        self.device_patterns = deque(maxlen=100)
        
        # Estatísticas
        self.total_logins = 0
        self.total_sessions = 0
        self.avg_session_duration = 0
        self.failed_login_attempts = 0
        self.suspicious_activities = 0
        
        # Baseline comportamental
        self.baseline = {
            'login_hours': defaultdict(int),
            'session_duration': [],
            'activity_frequency': [],
            'common_locations': defaultdict(int),
            'common_devices': defaultdict(int)
        }

class BehavioralAnalysis:
    """Sistema de análise comportamental"""
    
    def __init__(self):
        self.user_profiles = {}
        self.entity_profiles = {}
        self.behavioral_rules = []
        self.anomaly_thresholds = {}
        self.lock = threading.RLock()
        
        # Configurações
        self.learning_period = 30  # dias
        self.anomaly_sensitivity = 0.8  # 0-1
        
        # Carregar regras comportamentais
        self._load_behavioral_rules()
    
    def _load_behavioral_rules(self):
        """Carrega regras de análise comportamental"""
        self.behavioral_rules = [
            {
                'name': 'Unusual Login Time',
                'description': 'Login outside of normal hours',
                'check_function': self._check_login_time,
                'weight': 0.3
            },
            {
                'name': 'Unusual Location',
                'description': 'Login from new location',
                'check_function': self._check_location,
                'weight': 0.4
            },
            {
                'name': 'Unusual Device',
                'description': 'Login from new device',
                'check_function': self._check_device,
                'weight': 0.3
            },
            {
                'name': 'Unusual Activity Pattern',
                'description': 'Unusual sequence of actions',
                'check_function': self._check_activity_pattern,
                'weight': 0.5
            },
            {
                'name': 'Session Duration Anomaly',
                'description': 'Session duration outside normal range',
                'check_function': self._check_session_duration,
                'weight': 0.2
            },
            {
                'name': 'Activity Frequency Anomaly',
                'description': 'Unusual frequency of actions',
                'check_function': self._check_activity_frequency,
                'weight': 0.3
            }
        ]
    
    def update_user_profile(self, user_id: str, activity_data: Dict[str, Any]):
        """Atualiza perfil do usuário com nova atividade"""
        with self.lock:
            if user_id not in self.user_profiles:
                self.user_profiles[user_id] = UserProfile(user_id)
            
            profile = self.user_profiles[user_id]
            profile.last_updated = time.time()
            
            # Atualizar padrões baseados no tipo de atividade
            activity_type = activity_data.get('type', 'general')
            
            if activity_type == 'login':
                self._update_login_pattern(profile, activity_data)
            elif activity_type == 'session':
                self._update_session_pattern(profile, activity_data)
            elif activity_type == 'activity':
                self._update_activity_pattern(profile, activity_data)
            elif activity_type == 'location':
                self._update_location_pattern(profile, activity_data)
            elif activity_type == 'device':
                self._update_device_pattern(profile, activity_data)
            
            # Atualizar baseline se necessário
            self._update_baseline(profile)
    
    def _update_login_pattern(self, profile: UserProfile, data: Dict[str, Any]):
        """Atualiza padrão de login"""
        login_record = {
            'timestamp': time.time(),
            'hour': datetime.fromtimestamp(time.time()).hour,
            'day_of_week': datetime.fromtimestamp(time.time()).weekday(),
            'location': data.get('location'),
            'device': data.get('device'),
            'ip_address': data.get('ip_address'),
            'success': data.get('success', True)
        }
        
        profile.login_patterns.append(login_record)
        profile.total_logins += 1
        
        if not data.get('success', True):
            profile.failed_login_attempts += 1
    
    def _update_session_pattern(self, profile: UserProfile, data: Dict[str, Any]):
        """Atualiza padrão de sessão"""
        session_record = {
            'timestamp': time.time(),
            'duration': data.get('duration', 0),
            'pages_visited': data.get('pages_visited', 0),
            'actions_performed': data.get('actions_performed', 0)
        }
        
        profile.session_patterns.append(session_record)
        profile.total_sessions += 1
        
        # Atualizar duração média
        durations = [s['duration'] for s in profile.session_patterns]
        profile.avg_session_duration = sum(durations) / len(durations)
    
    def _update_activity_pattern(self, profile: UserProfile, data: Dict[str, Any]):
        """Atualiza padrão de atividade"""
        activity_record = {
            'timestamp': time.time(),
            'action_type': data.get('action_type'),
            'resource': data.get('resource'),
            'duration': data.get('duration', 0)
        }
        
        profile.activity_patterns.append(activity_record)
    
    def _update_location_pattern(self, profile: UserProfile, data: Dict[str, Any]):
        """Atualiza padrão de localização"""
        location_record = {
            'timestamp': time.time(),
            'location': data.get('location'),
            'ip_address': data.get('ip_address'),
            'country': data.get('country'),
            'city': data.get('city')
        }
        
        profile.location_patterns.append(location_record)
    
    def _update_device_pattern(self, profile: UserProfile, data: Dict[str, Any]):
        """Atualiza padrão de dispositivo"""
        device_record = {
            'timestamp': time.time(),
            'device_type': data.get('device_type'),
            'browser': data.get('browser'),
            'os': data.get('os'),
            'user_agent': data.get('user_agent')
        }
        
        profile.device_patterns.append(device_record)
    
    def _update_baseline(self, profile: UserProfile):
        """Atualiza baseline comportamental"""
        # Baseline de horários de login
        for login in profile.login_patterns:
            profile.baseline['login_hours'][login['hour']] += 1
        
        # Baseline de duração de sessão
        durations = [s['duration'] for s in profile.session_patterns]
        profile.baseline['session_duration'] = durations
        
        # Baseline de frequência de atividade
        if profile.activity_patterns:
            activity_times = [a['timestamp'] for a in profile.activity_patterns]
            time_diffs = [activity_times[i] - activity_times[i-1] 
                         for i in range(1, len(activity_times))]
            profile.baseline['activity_frequency'] = time_diffs
        
        # Baseline de localizações
        for location in profile.location_patterns:
            profile.baseline['common_locations'][location['location']] += 1
        
        # Baseline de dispositivos
        for device in profile.device_patterns:
            device_key = f"{device['device_type']}_{device['browser']}"
            profile.baseline['common_devices'][device_key] += 1
    
    def analyze_behavior(self, user_id: str, current_activity: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa comportamento atual do usuário"""
        if user_id not in self.user_profiles:
            return {'risk_score': 0, 'anomalies': [], 'confidence': 0}
        
        profile = self.user_profiles[user_id]
        
        # Verificar se há dados suficientes para análise
        if len(profile.login_patterns) < 5:
            return {'risk_score': 0, 'anomalies': [], 'confidence': 0.1}
        
        # Aplicar regras comportamentais
        anomalies = []
        total_weight = 0
        weighted_score = 0
        
        for rule in self.behavioral_rules:
            try:
                result = rule['check_function'](profile, current_activity)
                if result['is_anomaly']:
                    anomalies.append({
                        'rule': rule['name'],
                        'description': rule['description'],
                        'score': result['score'],
                        'details': result.get('details', {})
                    })
                    weighted_score += result['score'] * rule['weight']
                
                total_weight += rule['weight']
            except Exception as e:
                logger.error(f"Error applying rule {rule['name']}: {e}")
        
        # Calcular score de risco
        risk_score = (weighted_score / total_weight) if total_weight > 0 else 0
        
        # Calcular confiança baseada na quantidade de dados
        confidence = min(1.0, len(profile.login_patterns) / 50)
        
        return {
            'risk_score': risk_score,
            'anomalies': anomalies,
            'confidence': confidence,
            'profile_age_days': (time.time() - profile.created_at) / 86400
        }
    
    def _check_login_time(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se horário de login é anômalo"""
        current_hour = datetime.fromtimestamp(time.time()).hour
        
        # Calcular horários mais comuns
        hour_counts = profile.baseline['login_hours']
        if not hour_counts:
            return {'is_anomaly': False, 'score': 0}
        
        # Verificar se horário atual é comum
        total_logins = sum(hour_counts.values())
        current_hour_frequency = hour_counts.get(current_hour, 0) / total_logins
        
        # Considerar anômalo se frequência < 5%
        is_anomaly = current_hour_frequency < 0.05
        
        return {
            'is_anomaly': is_anomaly,
            'score': 1.0 if is_anomaly else 0.0,
            'details': {
                'current_hour': current_hour,
                'frequency': current_hour_frequency,
                'threshold': 0.05
            }
        }
    
    def _check_location(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se localização é anômala"""
        current_location = activity.get('location')
        if not current_location:
            return {'is_anomaly': False, 'score': 0}
        
        # Verificar se localização é conhecida
        location_counts = profile.baseline['common_locations']
        is_known_location = current_location in location_counts
        
        # Considerar anômalo se localização desconhecida
        is_anomaly = not is_known_location
        
        return {
            'is_anomaly': is_anomaly,
            'score': 1.0 if is_anomaly else 0.0,
            'details': {
                'current_location': current_location,
                'known_locations': list(location_counts.keys()),
                'is_known': is_known_location
            }
        }
    
    def _check_device(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se dispositivo é anômalo"""
        current_device = activity.get('device_type')
        current_browser = activity.get('browser')
        
        if not current_device or not current_browser:
            return {'is_anomaly': False, 'score': 0}
        
        device_key = f"{current_device}_{current_browser}"
        device_counts = profile.baseline['common_devices']
        is_known_device = device_key in device_counts
        
        # Considerar anômalo se dispositivo desconhecido
        is_anomaly = not is_known_device
        
        return {
            'is_anomaly': is_anomaly,
            'score': 1.0 if is_anomaly else 0.0,
            'details': {
                'current_device': device_key,
                'known_devices': list(device_counts.keys()),
                'is_known': is_known_device
            }
        }
    
    def _check_activity_pattern(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se padrão de atividade é anômalo"""
        # Implementação simplificada
        return {'is_anomaly': False, 'score': 0}
    
    def _check_session_duration(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se duração de sessão é anômala"""
        current_duration = activity.get('duration', 0)
        
        if not profile.baseline['session_duration']:
            return {'is_anomaly': False, 'score': 0}
        
        # Calcular estatísticas de duração
        durations = profile.baseline['session_duration']
        mean_duration = np.mean(durations)
        std_duration = np.std(durations)
        
        if std_duration == 0:
            return {'is_anomaly': False, 'score': 0}
        
        # Verificar se duração está fora de 2 desvios padrão
        z_score = abs(current_duration - mean_duration) / std_duration
        is_anomaly = z_score > 2
        
        return {
            'is_anomaly': is_anomaly,
            'score': min(1.0, z_score / 4),  # Normalizar score
            'details': {
                'current_duration': current_duration,
                'mean_duration': mean_duration,
                'std_duration': std_duration,
                'z_score': z_score
            }
        }
    
    def _check_activity_frequency(self, profile: UserProfile, activity: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica se frequência de atividade é anômala"""
        if not profile.baseline['activity_frequency']:
            return {'is_anomaly': False, 'score': 0}
        
        # Implementação simplificada
        return {'is_anomaly': False, 'score': 0}
    
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retorna perfil do usuário"""
        if user_id not in self.user_profiles:
            return None
        
        profile = self.user_profiles[user_id]
        
        return {
            'user_id': profile.user_id,
            'created_at': profile.created_at,
            'last_updated': profile.last_updated,
            'total_logins': profile.total_logins,
            'total_sessions': profile.total_sessions,
            'avg_session_duration': profile.avg_session_duration,
            'failed_login_attempts': profile.failed_login_attempts,
            'suspicious_activities': profile.suspicious_activities,
            'baseline_summary': {
                'common_hours': dict(profile.baseline['login_hours']),
                'common_locations': dict(profile.baseline['common_locations']),
                'common_devices': dict(profile.baseline['common_devices'])
            }
        }
    
    def get_behavioral_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas comportamentais"""
        with self.lock:
            total_users = len(self.user_profiles)
            
            if total_users == 0:
                return {'total_users': 0}
            
            # Calcular estatísticas agregadas
            total_logins = sum(p.total_logins for p in self.user_profiles.values())
            total_sessions = sum(p.total_sessions for p in self.user_profiles.values())
            avg_session_duration = np.mean([p.avg_session_duration for p in self.user_profiles.values()])
            
            return {
                'total_users': total_users,
                'total_logins': total_logins,
                'total_sessions': total_sessions,
                'avg_session_duration': avg_session_duration,
                'avg_logins_per_user': total_logins / total_users,
                'avg_sessions_per_user': total_sessions / total_users
            }

# Instância global do Behavioral Analysis
behavioral_analysis = BehavioralAnalysis()

def behavioral_check():
    """Decorator para verificação comportamental"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            user_id = getattr(g, 'user_id', None)
            
            if user_id:
                # Coletar dados da atividade atual
                current_activity = {
                    'type': 'activity',
                    'action_type': f.__name__,
                    'timestamp': time.time(),
                    'ip_address': request.remote_addr,
                    'user_agent': request.headers.get('User-Agent', ''),
                    'device_type': 'web',  # Simplificado
                    'browser': 'unknown',  # Simplificado
                    'location': 'unknown'  # Simplificado
                }
                
                # Atualizar perfil do usuário
                behavioral_analysis.update_user_profile(user_id, current_activity)
                
                # Analisar comportamento
                behavior_result = behavioral_analysis.analyze_behavior(user_id, current_activity)
                
                # Bloquear se risco muito alto
                if behavior_result['risk_score'] > 0.8:
                    return jsonify({
                        'error': 'Access denied',
                        'reason': 'Suspicious behavior detected',
                        'risk_score': behavior_result['risk_score']
                    }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator 