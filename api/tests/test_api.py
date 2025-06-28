"""
Testes unitários para a API.
"""
import pytest
import json
from unittest.mock import Mock, patch
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.config import TestingConfig

@pytest.fixture
def app():
    """Cria uma instância da aplicação para testes."""
    app = create_app('testing')
    return app

@pytest.fixture
def client(app):
    """Cria um cliente de teste."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """Cria um runner de CLI para testes."""
    return app.test_cli_runner()

class TestHealthCheck:
    """Testes para o endpoint de health check."""
    
    def test_health_check_success(self, client):
        """Testa se o health check retorna status 200."""
        response = client.get('/api/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'status' in data
        assert 'models' in data
        assert 'blockchain_length' in data
        assert data['status'] == 'healthy'

class TestFraudDetection:
    """Testes para o endpoint de detecção de fraude."""
    
    def test_fraud_prediction_success(self, client):
        """Testa predição de fraude com dados válidos."""
        # Mock do modelo
        with patch('app.routes.fraud_model') as mock_model:
            mock_model.feature_names_in_ = [f'V{i}' for i in range(1, 29)] + ['scaled_amount', 'scaled_time']
            mock_model.predict.return_value = [1]  # Fraude detectada
            
            # Dados de teste
            test_data = {
                'scaled_amount': 123.45,
                'scaled_time': 1234567890
            }
            # Adiciona V1 a V28
            for i in range(1, 29):
                test_data[f'V{i}'] = 0.1
            
            response = client.post('/api/predict/fraud',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'is_fraud' in data
            assert data['is_fraud'] is True
    
    def test_fraud_prediction_no_model(self, client):
        """Testa predição quando modelo não está disponível."""
        with patch('app.routes.fraud_model', None):
            test_data = {'scaled_amount': 123.45, 'scaled_time': 1234567890}
            for i in range(1, 29):
                test_data[f'V{i}'] = 0.1
            
            response = client.post('/api/predict/fraud',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 500
            data = json.loads(response.data)
            assert 'error' in data
    
    def test_fraud_prediction_invalid_data(self, client):
        """Testa predição com dados inválidos."""
        with patch('app.routes.fraud_model') as mock_model:
            mock_model.feature_names_in_ = [f'V{i}' for i in range(1, 29)] + ['scaled_amount', 'scaled_time']
            
            # Dados incompletos
            test_data = {'scaled_amount': 123.45}  # Faltam campos obrigatórios
            
            response = client.post('/api/predict/fraud',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert 'error' in data

class TestIntrusionDetection:
    """Testes para o endpoint de detecção de intrusão."""
    
    def test_intrusion_prediction_success(self, client):
        """Testa predição de intrusão com dados válidos."""
        with patch('app.routes.intrusion_model') as mock_model:
            mock_model.predict.return_value = ['normal']
            
            test_data = {
                'duration': 0,
                'protocol_type': 'tcp',
                'service': 'http',
                'flag': 'SF',
                'src_bytes': 181,
                'dst_bytes': 5450,
                'land': 0,
                'wrong_fragment': 0,
                'urgent': 0,
                'hot': 0,
                'num_failed_logins': 0,
                'logged_in': 1,
                'num_compromised': 0,
                'root_shell': 0,
                'su_attempted': 0,
                'num_root': 0,
                'num_file_creations': 0,
                'num_shells': 0,
                'num_access_files': 0,
                'num_outbound_cmds': 0,
                'is_host_login': 0,
                'is_guest_login': 0,
                'count': 1,
                'srv_count': 1,
                'serror_rate': 0.0,
                'srv_serror_rate': 0.0,
                'rerror_rate': 0.0,
                'srv_rerror_rate': 0.0,
                'same_srv_rate': 1.0,
                'diff_srv_rate': 0.0,
                'srv_diff_host_rate': 0.0,
                'dst_host_count': 1,
                'dst_host_srv_count': 1,
                'dst_host_same_srv_rate': 1.0,
                'dst_host_diff_srv_rate': 0.0,
                'dst_host_same_src_port_rate': 1.0,
                'dst_host_srv_diff_host_rate': 0.0,
                'dst_host_serror_rate': 0.0,
                'dst_host_srv_serror_rate': 0.0,
                'dst_host_rerror_rate': 0.0,
                'dst_host_srv_rerror_rate': 0.0
            }
            
            response = client.post('/api/predict/intrusion',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'intrusion' in data
            assert data['intrusion'] == 'normal'

class TestBlockchain:
    """Testes para os endpoints da blockchain."""
    
    def test_get_chain(self, client):
        """Testa obtenção da cadeia de blocos."""
        response = client.get('/api/blockchain/chain')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'chain' in data
        assert 'length' in data
        assert isinstance(data['chain'], list)
        assert isinstance(data['length'], int)
    
    def test_add_block(self, client):
        """Testa adição de novo bloco."""
        test_data = {'log_data': 'Test log message'}
        
        response = client.post('/api/blockchain/add',
                             data=json.dumps(test_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'message' in data
    
    def test_add_block_invalid_data(self, client):
        """Testa adição de bloco com dados inválidos."""
        test_data = {'invalid_field': 'test'}
        
        response = client.post('/api/blockchain/add',
                             data=json.dumps(test_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_validate_chain(self, client):
        """Testa validação da cadeia."""
        response = client.get('/api/blockchain/validate')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'is_valid' in data
        assert 'details' in data
        assert isinstance(data['is_valid'], bool)

class TestVulnerabilityScanner:
    """Testes para o endpoint de scanner de vulnerabilidades."""
    
    def test_scan_vulnerability_success(self, client):
        """Testa scan de vulnerabilidade com URL válida."""
        with patch('app.routes.VulnerabilityScanner') as MockScanner:
            mock_scanner = Mock()
            mock_scanner.scan_url.return_value = [
                {'type': 'sql_injection', 'severity': 'high'}
            ]
            MockScanner.return_value = mock_scanner
            
            test_data = {'url': 'http://example.com'}
            
            response = client.post('/api/scan/vulnerability',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'url' in data
            assert 'vulnerabilities' in data
    
    def test_scan_vulnerability_invalid_url(self, client):
        """Testa scan com URL inválida."""
        test_data = {'url': 'invalid-url'}
        
        response = client.post('/api/scan/vulnerability',
                             data=json.dumps(test_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

class TestErrorHandlers:
    """Testes para os handlers de erro."""
    
    def test_404_error(self, client):
        """Testa handler de erro 404."""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert 'error' in data 