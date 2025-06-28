"""
Threat Intelligence Module
Detecção e resposta a ameaças em tempo real
"""

import time
import json
import hashlib
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import threading
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class ThreatIntelligence:
    """Sistema de Threat Intelligence"""
    
    def __init__(self):
        self.threat_indicators = []
        self.threat_patterns = []
        self.incident_history = []
        self.active_threats = {}
        self.threat_scores = defaultdict(int)
        self.lock = threading.RLock()
        
        # Padrões de ameaça conhecidos
        self._load_threat_patterns()
    
    def _load_threat_patterns(self):
        """Carrega padrões de ameaça conhecidos"""
        self.threat_patterns = [
            {
                'name': 'SQL Injection',
                'patterns': [
                    r"(\b(union|select|insert|update|delete|drop|create|alter)\b)",
                    r"(--|/\*|\*/|xp_|sp_)",
                    r"(\b(exec|execute|script)\b)"
                ],
                'severity': 'high',
                'score': 50
            },
            {
                'name': 'XSS Attack',
                'patterns': [
                    r"(<script|javascript:|vbscript:|onload=|onerror=)",
                    r"(alert\(|confirm\(|prompt\()",
                    r"(document\.|window\.|eval\()"
                ],
                'severity': 'high',
                'score': 40
            },
            {
                'name': 'Path Traversal',
                'patterns': [
                    r"(\.\./|\.\.\\)",
                    r"(/etc/|/var/|/proc/|/sys/)",
                    r"(c:\\|d:\\)"
                ],
                'severity': 'medium',
                'score': 30
            },
            {
                'name': 'Command Injection',
                'patterns': [
                    r"(\b(cat|ls|dir|rm|del|wget|curl|nc|netcat)\b)",
                    r"(\||&|;|`|$\(|\))",
                    r"(/bin/|/usr/bin/|cmd\.exe)"
                ],
                'severity': 'high',
                'score': 45
            },
            {
                'name': 'Brute Force',
                'patterns': [
                    r"(password|passwd|admin|root|test)",
                    r"(123456|password|admin|qwerty)"
                ],
                'severity': 'medium',
                'score': 25
            }
        ]
    
    def analyze_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa requisição em busca de ameaças"""
        threat_score = 0
        detected_threats = []
        
        # Analisar URL
        url_threats = self._analyze_url(request_data.get('url', ''))
        threat_score += url_threats['score']
        detected_threats.extend(url_threats['threats'])
        
        # Analisar headers
        headers_threats = self._analyze_headers(request_data.get('headers', {}))
        threat_score += headers_threats['score']
        detected_threats.extend(headers_threats['threats'])
        
        # Analisar payload
        payload_threats = self._analyze_payload(request_data.get('payload', ''))
        threat_score += payload_threats['score']
        detected_threats.extend(payload_threats['threats'])
        
        # Analisar comportamento
        behavior_threats = self._analyze_behavior(request_data)
        threat_score += behavior_threats['score']
        detected_threats.extend(behavior_threats['threats'])
        
        # Registrar ameaça se score for alto
        if threat_score > 30:
            self._record_threat(request_data, threat_score, detected_threats)
        
        return {
            'threat_score': threat_score,
            'threats': detected_threats,
            'risk_level': self._get_risk_level(threat_score),
            'timestamp': time.time()
        }
    
    def _analyze_url(self, url: str) -> Dict[str, Any]:
        """Analisa URL em busca de ameaças"""
        threats = []
        score = 0
        
        for pattern in self.threat_patterns:
            for regex_pattern in pattern['patterns']:
                if regex_pattern in url.lower():
                    threats.append({
                        'type': pattern['name'],
                        'pattern': regex_pattern,
                        'severity': pattern['severity'],
                        'score': pattern['score']
                    })
                    score += pattern['score']
        
        return {'threats': threats, 'score': score}
    
    def _analyze_headers(self, headers: Dict[str, str]) -> Dict[str, Any]:
        """Analisa headers em busca de ameaças"""
        threats = []
        score = 0
        
        suspicious_headers = [
            'X-Forwarded-For',
            'X-Real-IP',
            'X-Originating-IP',
            'CF-Connecting-IP'
        ]
        
        for header, value in headers.items():
            # Verificar headers suspeitos
            if header in suspicious_headers:
                threats.append({
                    'type': 'Suspicious Header',
                    'header': header,
                    'value': value,
                    'severity': 'medium',
                    'score': 10
                })
                score += 10
            
            # Verificar padrões de ameaça nos valores
            for pattern in self.threat_patterns:
                for regex_pattern in pattern['patterns']:
                    if regex_pattern in str(value).lower():
                        threats.append({
                            'type': pattern['name'],
                            'header': header,
                            'pattern': regex_pattern,
                            'severity': pattern['severity'],
                            'score': pattern['score']
                        })
                        score += pattern['score']
        
        return {'threats': threats, 'score': score}
    
    def _analyze_payload(self, payload: str) -> Dict[str, Any]:
        """Analisa payload em busca de ameaças"""
        threats = []
        score = 0
        
        if not payload:
            return {'threats': threats, 'score': score}
        
        for pattern in self.threat_patterns:
            for regex_pattern in pattern['patterns']:
                if regex_pattern in payload.lower():
                    threats.append({
                        'type': pattern['name'],
                        'pattern': regex_pattern,
                        'severity': pattern['severity'],
                        'score': pattern['score']
                    })
                    score += pattern['score']
        
        return {'threats': threats, 'score': score}
    
    def _analyze_behavior(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa comportamento da requisição"""
        threats = []
        score = 0
        
        client_ip = request_data.get('ip')
        user_id = request_data.get('user_id')
        
        if client_ip:
            # Verificar frequência de requests
            request_count = self._get_request_count(client_ip)
            if request_count > 100:  # Muitos requests
                threats.append({
                    'type': 'High Request Rate',
                    'ip': client_ip,
                    'count': request_count,
                    'severity': 'medium',
                    'score': 20
                })
                score += 20
            
            # Verificar se IP está em blacklist
            if self._is_ip_blacklisted(client_ip):
                threats.append({
                    'type': 'Blacklisted IP',
                    'ip': client_ip,
                    'severity': 'high',
                    'score': 50
                })
                score += 50
        
        return {'threats': threats, 'score': score}
    
    def _record_threat(self, request_data: Dict[str, Any], score: int, threats: List[Dict]):
        """Registra ameaça detectada"""
        with self.lock:
            threat_id = hashlib.md5(f"{time.time()}{request_data.get('ip')}".encode()).hexdigest()
            
            threat_record = {
                'id': threat_id,
                'timestamp': time.time(),
                'request_data': request_data,
                'threat_score': score,
                'threats': threats,
                'risk_level': self._get_risk_level(score),
                'status': 'active'
            }
            
            self.threat_indicators.append(threat_record)
            self.active_threats[threat_id] = threat_record
            
            # Atualizar score da fonte
            source = request_data.get('ip') or request_data.get('user_id') or 'unknown'
            self.threat_scores[source] += score
            
            logger.warning(f"Threat detected: {threat_id} - Score: {score} - Threats: {len(threats)}")
    
    def _get_risk_level(self, score: int) -> str:
        """Determina nível de risco baseado no score"""
        if score >= 80:
            return 'critical'
        elif score >= 60:
            return 'high'
        elif score >= 40:
            return 'medium'
        elif score >= 20:
            return 'low'
        else:
            return 'minimal'
    
    def _get_request_count(self, ip: str) -> int:
        """Retorna contagem de requests de um IP"""
        # Implementação simplificada - em produção usar Redis
        return 0
    
    def _is_ip_blacklisted(self, ip: str) -> bool:
        """Verifica se IP está em blacklist"""
        # Implementação simplificada - em produção usar banco de dados
        return False
    
    def get_active_threats(self) -> List[Dict[str, Any]]:
        """Retorna ameaças ativas"""
        with self.lock:
            return list(self.active_threats.values())
    
    def get_threat_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de ameaças"""
        with self.lock:
            total_threats = len(self.threat_indicators)
            active_threats = len(self.active_threats)
            
            severity_counts = defaultdict(int)
            for threat in self.threat_indicators:
                for t in threat['threats']:
                    severity_counts[t['severity']] += 1
            
            return {
                'total_threats': total_threats,
                'active_threats': active_threats,
                'severity_distribution': dict(severity_counts),
                'top_sources': dict(sorted(self.threat_scores.items(), key=lambda x: x[1], reverse=True)[:10])
            }
    
    def resolve_threat(self, threat_id: str, resolution: str = 'resolved'):
        """Resolve uma ameaça"""
        with self.lock:
            if threat_id in self.active_threats:
                self.active_threats[threat_id]['status'] = resolution
                self.active_threats[threat_id]['resolved_at'] = time.time()
                self.incident_history.append(self.active_threats[threat_id])
                del self.active_threats[threat_id]
    
    def add_custom_pattern(self, name: str, patterns: List[str], severity: str, score: int):
        """Adiciona padrão customizado de ameaça"""
        self.threat_patterns.append({
            'name': name,
            'patterns': patterns,
            'severity': severity,
            'score': score
        })

# Instância global do Threat Intelligence
threat_intelligence = ThreatIntelligence()

def threat_detection_required():
    """Decorator para detecção de ameaças"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # Analisar requisição
            request_data = {
                'ip': request.remote_addr,
                'url': request.url,
                'headers': dict(request.headers),
                'payload': request.get_data(as_text=True),
                'user_id': g.get('user_id'),
                'method': request.method,
                'path': request.path
            }
            
            threat_analysis = threat_intelligence.analyze_request(request_data)
            
            # Bloquear se ameaça crítica
            if threat_analysis['risk_level'] == 'critical':
                return jsonify({
                    'error': 'Access blocked',
                    'reason': 'Critical threat detected',
                    'threat_score': threat_analysis['threat_score']
                }), 403
            
            # Adicionar análise ao contexto
            g.threat_analysis = threat_analysis
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator 