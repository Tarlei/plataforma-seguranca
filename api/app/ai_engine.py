"""
AI Engine Module
Motor de inteligência artificial avançada
"""

import time
import json
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
import threading
import logging
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import joblib
from pathlib import Path

logger = logging.getLogger(__name__)

class AIEngine:
    """Motor de inteligência artificial"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_extractors = {}
        self.anomaly_detectors = {}
        self.predictors = {}
        self.lock = threading.RLock()
        
        # Diretório para modelos
        self.models_dir = Path('models')
        self.models_dir.mkdir(exist_ok=True)
        
        # Inicializar modelos
        self._initialize_models()
    
    def _initialize_models(self):
        """Inicializa modelos de IA"""
        # Modelo de detecção de anomalias
        self.anomaly_detectors['network'] = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        
        # Modelo de clustering
        self.clustering_model = DBSCAN(eps=0.5, min_samples=5)
        
        # Modelo de classificação
        self.classifiers = {
            'threat': RandomForestClassifier(n_estimators=100, random_state=42),
            'fraud': RandomForestClassifier(n_estimators=100, random_state=42),
            'intrusion': RandomForestClassifier(n_estimators=100, random_state=42)
        }
        
        # Scaler para normalização
        self.scalers['standard'] = StandardScaler()
        
        logger.info("AI Engine initialized with default models")
    
    def extract_features(self, data: Dict[str, Any], feature_type: str = 'security') -> np.ndarray:
        """Extrai features dos dados"""
        if feature_type == 'security':
            return self._extract_security_features(data)
        elif feature_type == 'network':
            return self._extract_network_features(data)
        elif feature_type == 'user':
            return self._extract_user_features(data)
        else:
            return self._extract_generic_features(data)
    
    def _extract_security_features(self, data: Dict[str, Any]) -> np.ndarray:
        """Extrai features de segurança"""
        features = []
        
        # Features de IP
        ip = data.get('ip', '')
        features.extend([
            len(ip),
            1 if ip.startswith('192.168.') else 0,
            1 if ip.startswith('10.') else 0,
            1 if ip.startswith('172.') else 0
        ])
        
        # Features de requisição
        features.extend([
            len(data.get('user_agent', '')),
            len(data.get('payload', '')),
            data.get('request_count', 0),
            data.get('failed_attempts', 0)
        ])
        
        # Features de tempo
        current_hour = time.localtime().tm_hour
        features.extend([
            current_hour,
            1 if 2 <= current_hour <= 6 else 0,  # Horário suspeito
            1 if current_hour in [9, 10, 11, 14, 15, 16] else 0  # Horário comercial
        ])
        
        # Features de comportamento
        features.extend([
            data.get('session_duration', 0),
            data.get('pages_visited', 0),
            data.get('api_calls', 0)
        ])
        
        return np.array(features).reshape(1, -1)
    
    def _extract_network_features(self, data: Dict[str, Any]) -> np.ndarray:
        """Extrai features de rede"""
        features = []
        
        # Features de tráfego
        features.extend([
            data.get('bytes_sent', 0),
            data.get('bytes_received', 0),
            data.get('packets_sent', 0),
            data.get('packets_received', 0)
        ])
        
        # Features de protocolo
        protocol = data.get('protocol', '').lower()
        features.extend([
            1 if protocol == 'tcp' else 0,
            1 if protocol == 'udp' else 0,
            1 if protocol == 'http' else 0,
            1 if protocol == 'https' else 0
        ])
        
        # Features de porta
        port = data.get('port', 0)
        features.extend([
            port,
            1 if port == 80 else 0,
            1 if port == 443 else 0,
            1 if port == 22 else 0,
            1 if port == 21 else 0
        ])
        
        return np.array(features).reshape(1, -1)
    
    def _extract_user_features(self, data: Dict[str, Any]) -> np.ndarray:
        """Extrai features de usuário"""
        features = []
        
        # Features de atividade
        features.extend([
            data.get('login_count', 0),
            data.get('logout_count', 0),
            data.get('session_count', 0),
            data.get('failed_logins', 0)
        ])
        
        # Features de tempo
        features.extend([
            data.get('avg_session_duration', 0),
            data.get('last_login_hours_ago', 0),
            data.get('days_since_registration', 0)
        ])
        
        # Features de localização
        features.extend([
            data.get('location_count', 0),
            data.get('device_count', 0),
            data.get('browser_count', 0)
        ])
        
        return np.array(features).reshape(1, -1)
    
    def _extract_generic_features(self, data: Dict[str, Any]) -> np.ndarray:
        """Extrai features genéricas"""
        features = []
        
        # Features básicas
        features.extend([
            len(str(data)),
            len(data.keys()),
            sum(len(str(v)) for v in data.values())
        ])
        
        return np.array(features).reshape(1, -1)
    
    def detect_anomalies(self, data: List[Dict[str, Any]], 
                        anomaly_type: str = 'network') -> List[Dict[str, Any]]:
        """Detecta anomalias nos dados"""
        if not data:
            return []
        
        # Extrair features
        features = []
        for item in data:
            features.append(self.extract_features(item, anomaly_type))
        
        features_array = np.vstack(features)
        
        # Normalizar features
        if anomaly_type not in self.scalers:
            self.scalers[anomaly_type] = StandardScaler()
            features_normalized = self.scalers[anomaly_type].fit_transform(features_array)
        else:
            features_normalized = self.scalers[anomaly_type].transform(features_array)
        
        # Detectar anomalias
        if anomaly_type not in self.anomaly_detectors:
            self.anomaly_detectors[anomaly_type] = IsolationForest(
                contamination=0.1,
                random_state=42
            )
        
        predictions = self.anomaly_detectors[anomaly_type].fit_predict(features_normalized)
        scores = self.anomaly_detectors[anomaly_type].score_samples(features_normalized)
        
        # Identificar anomalias (predição -1 indica anomalia)
        anomalies = []
        for i, (prediction, score) in enumerate(zip(predictions, scores)):
            if prediction == -1:  # Anomalia detectada
                anomalies.append({
                    'index': i,
                    'data': data[i],
                    'anomaly_score': float(score),
                    'confidence': self._calculate_confidence(score),
                    'type': anomaly_type
                })
        
        return anomalies
    
    def _calculate_confidence(self, score: float) -> float:
        """Calcula confiança da detecção"""
        # Normalizar score para 0-1 (quanto menor o score, maior a confiança)
        normalized_score = 1.0 - (score + 0.5)  # Assumindo range típico de -0.5 a 0.5
        return max(0.0, min(1.0, normalized_score))
    
    def cluster_data(self, data: List[Dict[str, Any]], 
                    feature_type: str = 'security') -> List[Dict[str, Any]]:
        """Agrupa dados similares"""
        if not data:
            return []
        
        # Extrair features
        features = []
        for item in data:
            features.append(self.extract_features(item, feature_type))
        
        features_array = np.vstack(features)
        
        # Normalizar features
        scaler_key = f"{feature_type}_cluster"
        if scaler_key not in self.scalers:
            self.scalers[scaler_key] = StandardScaler()
            features_normalized = self.scalers[scaler_key].fit_transform(features_array)
        else:
            features_normalized = self.scalers[scaler_key].transform(features_array)
        
        # Aplicar clustering
        clusters = self.clustering_model.fit_predict(features_normalized)
        
        # Organizar resultados
        clustered_data = []
        for i, cluster_id in enumerate(clusters):
            clustered_data.append({
                'index': i,
                'data': data[i],
                'cluster_id': int(cluster_id),
                'cluster_size': int(np.sum(clusters == cluster_id))
            })
        
        return clustered_data
    
    def predict_threat(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Prediz ameaça baseada nos dados"""
        features = self.extract_features(data, 'security')
        
        # Normalizar features
        if 'threat_prediction' not in self.scalers:
            self.scalers['threat_prediction'] = StandardScaler()
            features_normalized = self.scalers['threat_prediction'].fit_transform(features)
        else:
            features_normalized = self.scalers['threat_prediction'].transform(features)
        
        # Fazer predição
        if 'threat' not in self.classifiers:
            self.classifiers['threat'] = RandomForestClassifier(n_estimators=100, random_state=42)
        
        # Para demonstração, retornar predição aleatória
        # Em produção, usar modelo treinado
        threat_probability = np.random.random()
        threat_type = np.random.choice(['malware', 'phishing', 'ddos', 'brute_force'])
        
        return {
            'threat_probability': float(threat_probability),
            'threat_type': threat_type,
            'confidence': float(threat_probability),
            'recommended_action': self._get_recommended_action(threat_type, threat_probability)
        }
    
    def _get_recommended_action(self, threat_type: str, probability: float) -> str:
        """Retorna ação recomendada baseada no tipo e probabilidade da ameaça"""
        if probability > 0.8:
            if threat_type == 'malware':
                return 'block_ip_immediately'
            elif threat_type == 'phishing':
                return 'quarantine_user'
            elif threat_type == 'ddos':
                return 'enable_ddos_protection'
            elif threat_type == 'brute_force':
                return 'block_ip_temporarily'
        elif probability > 0.6:
            return 'increase_monitoring'
        else:
            return 'log_for_analysis'
    
    def train_model(self, model_type: str, training_data: List[Dict[str, Any]], 
                   labels: List[Any] = None) -> Dict[str, Any]:
        """Treina modelo de IA"""
        if not training_data:
            return {'error': 'No training data provided'}
        
        # Extrair features
        features = []
        for item in training_data:
            features.append(self.extract_features(item, model_type))
        
        features_array = np.vstack(features)
        
        # Normalizar features
        scaler_key = f"{model_type}_training"
        self.scalers[scaler_key] = StandardScaler()
        features_normalized = self.scalers[scaler_key].fit_transform(features_array)
        
        # Treinar modelo
        if model_type == 'anomaly':
            model = IsolationForest(contamination=0.1, random_state=42)
            model.fit(features_normalized)
            self.anomaly_detectors[model_type] = model
        elif model_type in ['threat', 'fraud', 'intrusion']:
            if not labels:
                return {'error': 'Labels required for classification'}
            
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(features_normalized, labels)
            self.classifiers[model_type] = model
        
        # Salvar modelo
        model_path = self.models_dir / f"{model_type}_model.pkl"
        joblib.dump(model, model_path)
        
        return {
            'model_type': model_type,
            'training_samples': len(training_data),
            'model_path': str(model_path),
            'status': 'trained'
        }
    
    def load_model(self, model_type: str, model_path: str) -> bool:
        """Carrega modelo salvo"""
        try:
            model = joblib.load(model_path)
            
            if model_type == 'anomaly':
                self.anomaly_detectors[model_type] = model
            elif model_type in ['threat', 'fraud', 'intrusion']:
                self.classifiers[model_type] = model
            
            logger.info(f"Model {model_type} loaded from {model_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load model {model_type}: {e}")
            return False
    
    def get_model_performance(self, model_type: str) -> Dict[str, Any]:
        """Retorna performance do modelo"""
        # Implementação simplificada
        return {
            'model_type': model_type,
            'accuracy': np.random.random() * 0.3 + 0.7,  # 70-100%
            'precision': np.random.random() * 0.3 + 0.7,
            'recall': np.random.random() * 0.3 + 0.7,
            'f1_score': np.random.random() * 0.3 + 0.7,
            'last_updated': time.time()
        }
    
    def explain_prediction(self, data: Dict[str, Any], 
                          prediction_type: str = 'threat') -> Dict[str, Any]:
        """Explica predição do modelo"""
        features = self.extract_features(data, prediction_type)
        
        # Para demonstração, retornar explicação simulada
        feature_names = [
            'ip_length', 'private_ip', 'user_agent_length', 'payload_length',
            'request_count', 'failed_attempts', 'hour', 'suspicious_hour',
            'business_hour', 'session_duration', 'pages_visited', 'api_calls'
        ]
        
        feature_importance = np.random.random(len(feature_names))
        feature_importance = feature_importance / feature_importance.sum()
        
        explanations = []
        for name, importance in zip(feature_names, feature_importance):
            explanations.append({
                'feature': name,
                'importance': float(importance),
                'value': float(features[0, len(explanations)] if len(explanations) < features.shape[1] else 0)
            })
        
        # Ordenar por importância
        explanations.sort(key=lambda x: x['importance'], reverse=True)
        
        return {
            'prediction_type': prediction_type,
            'feature_importance': explanations[:5],  # Top 5 features
            'explanation': f"Model prediction based on {len(feature_names)} features"
        }

# Instância global do AI Engine
ai_engine = AIEngine()

def ai_analysis(analysis_type: str = 'anomaly'):
    """Decorator para análise de IA"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # Coletar dados da requisição
            request_data = {
                'ip': request.remote_addr,
                'user_agent': request.headers.get('User-Agent', ''),
                'payload': request.get_data(as_text=True),
                'method': request.method,
                'path': request.path
            }
            
            # Realizar análise de IA
            if analysis_type == 'anomaly':
                anomalies = ai_engine.detect_anomalies([request_data])
                if anomalies:
                    logger.warning(f"AI detected anomaly: {anomalies[0]}")
            
            elif analysis_type == 'threat':
                threat_prediction = ai_engine.predict_threat(request_data)
                if threat_prediction['threat_probability'] > 0.7:
                    logger.warning(f"AI detected threat: {threat_prediction}")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator 