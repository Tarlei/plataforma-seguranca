"""
Zero Trust Architecture Module
Implementação de segurança Zero Trust
"""

import jwt
import hashlib
import time
import ipaddress
from typing import Dict, List, Optional, Any
from functools import wraps
from flask import request, jsonify, current_app, g
import logging
import geoip2.database
import geoip2.errors

logger = logging.getLogger(__name__)

class ZeroTrustEngine:
    """Motor de Zero Trust Architecture"""
    
    def __init__(self):
        self.trust_scores = {}
        self.risk_factors = {
            'ip_whitelist': [],
            'ip_blacklist': [],
            'geo_restrictions': [],
            'time_restrictions': [],
            'device_fingerprints': {},
            'user_behavior': {},
            'threat_indicators': []
        }
        self.geo_reader = None
        self._load_geo_database()
    
    def _load_geo_database(self):
        """Carrega banco de dados GeoIP"""
        try:
            self.geo_reader = geoip2.database.Reader('GeoLite2-City.mmdb')
        except FileNotFoundError:
            logger.warning("GeoIP database not found. Geo-location features disabled.")
            self.geo_reader = None
    
    def calculate_trust_score(self, user_id: str, request_data: Dict) -> float:
        """Calcula score de confiança (0-100)"""
        score = 100.0
        
        # Fatores de risco
        risk_factors = self._analyze_risk_factors(request_data)
        
        # Reduzir score baseado nos fatores de risco
        for factor, weight in risk_factors.items():
            score -= weight
        
        # Garantir score entre 0 e 100
        score = max(0.0, min(100.0, score))
        
        # Armazenar score
        self.trust_scores[user_id] = {
            'score': score,
            'timestamp': time.time(),
            'factors': risk_factors
        }
        
        return score
    
    def _analyze_risk_factors(self, request_data: Dict) -> Dict[str, float]:
        """Analisa fatores de risco"""
        factors = {}
        
        # IP Address
        client_ip = request_data.get('ip')
        if client_ip:
            factors.update(self._analyze_ip_risk(client_ip))
        
        # Geolocation
        if self.geo_reader and client_ip:
            factors.update(self._analyze_geo_risk(client_ip))
        
        # Time-based risk
        factors.update(self._analyze_time_risk())
        
        # Device fingerprint
        device_fp = request_data.get('device_fingerprint')
        if device_fp:
            factors.update(self._analyze_device_risk(device_fp))
        
        # User behavior
        user_id = request_data.get('user_id')
        if user_id:
            factors.update(self._analyze_behavior_risk(user_id, request_data))
        
        return factors
    
    def _analyze_ip_risk(self, ip: str) -> Dict[str, float]:
        """Analisa risco do IP"""
        factors = {}
        
        # Verificar blacklist
        if ip in self.risk_factors['ip_blacklist']:
            factors['blacklisted_ip'] = 50.0
        
        # Verificar whitelist
        if ip in self.risk_factors['ip_whitelist']:
            factors['whitelisted_ip'] = -10.0  # Bonus
        
        # Verificar se é IP privado
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private:
                factors['private_ip'] = -5.0  # Bonus para IPs privados
        except ValueError:
            factors['invalid_ip'] = 20.0
        
        return factors
    
    def _analyze_geo_risk(self, ip: str) -> Dict[str, float]:
        """Analisa risco geográfico"""
        factors = {}
        
        try:
            response = self.geo_reader.city(ip)
            country = response.country.iso_code
            city = response.city.name
            
            # Verificar restrições geográficas
            if country in self.risk_factors['geo_restrictions']:
                factors['restricted_country'] = 30.0
            
            # Verificar se é localização suspeita
            if country in ['XX', 'YY']:  # Exemplo de países de risco
                factors['high_risk_country'] = 25.0
                
        except geoip2.errors.AddressNotFoundError:
            factors['unknown_location'] = 15.0
        except Exception as e:
            logger.error(f"Error analyzing geo risk: {e}")
        
        return factors
    
    def _analyze_time_risk(self) -> Dict[str, float]:
        """Analisa risco baseado no tempo"""
        factors = {}
        current_hour = time.localtime().tm_hour
        
        # Verificar horário suspeito (ex: 2-6 AM)
        if 2 <= current_hour <= 6:
            factors['off_hours'] = 10.0
        
        # Verificar restrições de tempo
        if current_hour in self.risk_factors['time_restrictions']:
            factors['restricted_time'] = 20.0
        
        return factors
    
    def _analyze_device_risk(self, device_fp: str) -> Dict[str, float]:
        """Analisa risco do dispositivo"""
        factors = {}
        
        # Verificar se fingerprint é conhecido
        if device_fp in self.risk_factors['device_fingerprints']:
            device_info = self.risk_factors['device_fingerprints'][device_fp]
            if device_info.get('suspicious', False):
                factors['suspicious_device'] = 25.0
            else:
                factors['known_device'] = -5.0  # Bonus
        else:
            factors['unknown_device'] = 15.0
        
        return factors
    
    def _analyze_behavior_risk(self, user_id: str, request_data: Dict) -> Dict[str, float]:
        """Analisa risco comportamental"""
        factors = {}
        
        if user_id in self.risk_factors['user_behavior']:
            behavior = self.risk_factors['user_behavior'][user_id]
            
            # Verificar velocidade de requests
            current_time = time.time()
            if 'last_request' in behavior:
                time_diff = current_time - behavior['last_request']
                if time_diff < 0.1:  # Muito rápido
                    factors['rapid_requests'] = 20.0
            
            # Verificar padrão de requests
            if 'request_count' in behavior:
                if behavior['request_count'] > 1000:  # Muitos requests
                    factors['high_request_volume'] = 15.0
            
            # Atualizar comportamento
            behavior['last_request'] = current_time
            behavior['request_count'] = behavior.get('request_count', 0) + 1
        else:
            # Novo usuário
            self.risk_factors['user_behavior'][user_id] = {
                'last_request': time.time(),
                'request_count': 1
            }
            factors['new_user'] = 5.0
        
        return factors
    
    def add_threat_indicator(self, indicator: Dict[str, Any]):
        """Adiciona indicador de ameaça"""
        self.risk_factors['threat_indicators'].append({
            **indicator,
            'timestamp': time.time()
        })
    
    def get_trust_score(self, user_id: str) -> Optional[float]:
        """Retorna score de confiança atual"""
        if user_id in self.trust_scores:
            return self.trust_scores[user_id]['score']
        return None
    
    def is_trusted(self, user_id: str, threshold: float = 70.0) -> bool:
        """Verifica se usuário é confiável"""
        score = self.get_trust_score(user_id)
        return score is not None and score >= threshold

# Instância global do Zero Trust Engine
zero_trust_engine = ZeroTrustEngine()

def zero_trust_required(threshold: float = 70.0):
    """Decorator para aplicar Zero Trust"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Extrair dados da requisição
            request_data = {
                'ip': request.remote_addr,
                'user_id': g.get('user_id'),
                'device_fingerprint': request.headers.get('X-Device-Fingerprint'),
                'user_agent': request.headers.get('User-Agent'),
                'method': request.method,
                'path': request.path
            }
            
            # Calcular score de confiança
            user_id = request_data['user_id'] or 'anonymous'
            trust_score = zero_trust_engine.calculate_trust_score(user_id, request_data)
            
            # Verificar se é confiável
            if not zero_trust_engine.is_trusted(user_id, threshold):
                return jsonify({
                    'error': 'Access denied',
                    'reason': 'Low trust score',
                    'trust_score': trust_score,
                    'threshold': threshold
                }), 403
            
            # Adicionar score ao contexto
            g.trust_score = trust_score
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_trust_score(threshold: float = 70.0):
    """Decorator simples para verificar trust score"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = g.get('user_id') or 'anonymous'
            if not zero_trust_engine.is_trusted(user_id, threshold):
                return jsonify({'error': 'Insufficient trust score'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator 