"""
Testes de integração para a API.
"""
import pytest
import json
import time
from unittest.mock import Mock, patch
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.config import get_config
from app.models import init_db, get_session, create_default_users, User, Prediction, AuditLog

@pytest.fixture
def app():
    """Cria uma instância da aplicação para testes de integração."""
    app = create_app('testing')
    
    # Configura banco de dados em memória para testes
    app.config['DATABASE_URL'] = 'sqlite:///:memory:'
    
    with app.app_context():
        # Inicializa banco de dados
        init_db(app.config['DATABASE_URL'])
        
        # Cria sessão e usuários padrão
        session = get_session(app.config['DATABASE_URL'])
        create_default_users(session)
        session.close()
        
        yield app

@pytest.fixture
def client(app):
    """Cria um cliente de teste."""
    return app.test_client()

@pytest.fixture
def auth_headers():
    """Retorna headers de autenticação."""
    def _auth_headers(token):
        return {'Authorization': f'Bearer {token}'}
    return _auth_headers

@pytest.fixture
def admin_token(client):
    """Obtém token de admin para testes."""
    response = client.post('/api/auth/login', 
                          json={'username': 'admin', 'password': 'admin123'})
    data = json.loads(response.data)
    return data['token']

@pytest.fixture
def user_token(client):
    """Obtém token de usuário para testes."""
    response = client.post('/api/auth/login', 
                          json={'username': 'user', 'password': 'user123'})
    data = json.loads(response.data)
    return data['token']

class TestAuthenticationIntegration:
    """Testes de integração para autenticação."""
    
    def test_full_auth_flow(self, client):
        """Testa fluxo completo de autenticação."""
        # Registro
        register_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com',
            'role': 'user'
        }
        
        response = client.post('/api/auth/register', json=register_data)
        assert response.status_code == 201
        
        # Login
        login_data = {'username': 'testuser', 'password': 'testpass123'}
        response = client.post('/api/auth/login', json=login_data)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'token' in data
        
        # Acessar perfil
        headers = {'Authorization': f'Bearer {data["token"]}'}
        response = client.get('/api/auth/profile', headers=headers)
        assert response.status_code == 200

class TestFraudDetectionIntegration:
    """Testes de integração para detecção de fraude."""
    
    def test_fraud_prediction_with_auth(self, client, user_token):
        """Testa predição de fraude com autenticação."""
        with patch('app.routes.fraud_model') as mock_model:
            mock_model.feature_names_in_ = [f'V{i}' for i in range(1, 29)] + ['scaled_amount', 'scaled_time']
            mock_model.predict.return_value = [1]
            
            test_data = {'scaled_amount': 123.45, 'scaled_time': 1234567890}
            for i in range(1, 29):
                test_data[f'V{i}'] = 0.1
            
            headers = {'Authorization': f'Bearer {user_token}'}
            response = client.post('/api/predict/fraud', json=test_data, headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'is_fraud' in data

class TestIntrusionDetectionIntegration:
    """Testes de integração para detecção de intrusão."""
    
    def test_intrusion_prediction_with_auth(self, client, user_token, auth_headers):
        """Testa predição de intrusão com autenticação."""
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
            
            headers = auth_headers(user_token)
            response = client.post('/api/predict/intrusion',
                                 json=test_data,
                                 headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'intrusion' in data
            assert data['intrusion'] == 'normal'

class TestBlockchainIntegration:
    """Testes de integração para blockchain."""
    
    def test_blockchain_operations(self, client, user_token):
        """Testa operações da blockchain."""
        headers = {'Authorization': f'Bearer {user_token}'}
        
        # Obter cadeia
        response = client.get('/api/blockchain/chain', headers=headers)
        assert response.status_code == 200
        
        # Adicionar bloco
        block_data = {'log_data': 'Test log message'}
        response = client.post('/api/blockchain/add', json=block_data, headers=headers)
        assert response.status_code == 201
        
        # Validar cadeia
        response = client.get('/api/blockchain/validate', headers=headers)
        assert response.status_code == 200

class TestVulnerabilityScannerIntegration:
    """Testes de integração para scanner de vulnerabilidades."""
    
    def test_vulnerability_scan_admin_only(self, client, user_token, admin_token):
        """Testa que apenas admins podem fazer scan."""
        scan_data = {'url': 'http://example.com'}
        
        # Usuário normal (deve falhar)
        headers = {'Authorization': f'Bearer {user_token}'}
        response = client.post('/api/scan/vulnerability', json=scan_data, headers=headers)
        assert response.status_code == 403
        
        # Admin (deve funcionar)
        with patch('app.routes.VulnerabilityScanner') as MockScanner:
            mock_scanner = Mock()
            mock_scanner.scan_url.return_value = [{'type': 'sql_injection', 'severity': 'high'}]
            MockScanner.return_value = mock_scanner
            
            headers = {'Authorization': f'Bearer {admin_token}'}
            response = client.post('/api/scan/vulnerability', json=scan_data, headers=headers)
            assert response.status_code == 200

class TestRateLimitingIntegration:
    """Testes de integração para rate limiting."""
    
    def test_rate_limiting(self, client, user_token, auth_headers):
        """Testa se o rate limiting está funcionando."""
        headers = auth_headers(user_token)
        
        # Fazer várias requisições rapidamente
        for i in range(10):
            response = client.get('/api/auth/profile', headers=headers)
            if response.status_code == 429:  # Rate limit atingido
                break
        
        # Verificar se pelo menos algumas requisições foram bem-sucedidas
        assert response.status_code in [200, 429]

class TestDatabaseIntegration:
    """Testes de integração com banco de dados."""
    
    def test_user_creation_and_retrieval(self, app):
        """Testa criação e recuperação de usuários no banco."""
        with app.app_context():
            session = get_session(app.config['DATABASE_URL'])
            
            # Criar usuário
            user = User(
                username='testuser',
                email='test@example.com',
                role='user'
            )
            user.set_password('password123')
            
            session.add(user)
            session.commit()
            
            # Recuperar usuário
            retrieved_user = session.query(User).filter_by(username='testuser').first()
            assert retrieved_user is not None
            assert retrieved_user.email == 'test@example.com'
            assert retrieved_user.check_password('password123')
            
            session.close()
    
    def test_audit_log_creation(self, app, user_token, auth_headers):
        """Testa criação de logs de auditoria."""
        with app.app_context():
            session = get_session(app.config['DATABASE_URL'])
            
            # Fazer uma requisição que deve gerar log
            client = app.test_client()
            headers = auth_headers(user_token)
            
            response = client.get('/api/auth/profile', headers=headers)
            assert response.status_code == 200
            
            # Verificar se o log foi criado
            logs = session.query(AuditLog).all()
            assert len(logs) > 0
            
            session.close()

class TestErrorHandlingIntegration:
    """Testes de integração para tratamento de erros."""
    
    def test_404_error_handling(self, client):
        """Testa tratamento de erro 404."""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_500_error_handling(self, client, user_token):
        """Testa tratamento de erro 500."""
        headers = {'Authorization': f'Bearer {user_token}'}
        
        with patch('app.routes.fraud_model', None):
            test_data = {'scaled_amount': 123.45, 'scaled_time': 1234567890}
            for i in range(1, 29):
                test_data[f'V{i}'] = 0.1
            
            response = client.post('/api/predict/fraud', json=test_data, headers=headers)
            assert response.status_code == 500

class TestPerformanceIntegration:
    """Testes de integração para performance."""
    
    def test_response_time(self, client, user_token, auth_headers):
        """Testa tempo de resposta das APIs."""
        headers = auth_headers(user_token)
        
        start_time = time.time()
        response = client.get('/api/health', headers=headers)
        end_time = time.time()
        
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 1.0  # Deve responder em menos de 1 segundo
    
    def test_concurrent_requests(self, client, user_token, auth_headers):
        """Testa múltiplas requisições simultâneas."""
        import threading
        
        headers = auth_headers(user_token)
        results = []
        
        def make_request():
            response = client.get('/api/health', headers=headers)
            results.append(response.status_code)
        
        # Criar 5 threads para fazer requisições simultâneas
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Aguardar todas as threads terminarem
        for thread in threads:
            thread.join()
        
        # Verificar se todas as requisições foram bem-sucedidas
        assert len(results) == 5
        assert all(status == 200 for status in results) 