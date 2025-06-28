import requests
import pytest

# Exemplo de dado válido para o modelo de intrusão (ajuste conforme necessário)
example_data = {
    'duration': 0, 'protocol_type': 'tcp', 'service': 'http', 'flag': 'SF', 'src_bytes': 181, 'dst_bytes': 5450,
    'land': 0, 'wrong_fragment': 0, 'urgent': 0, 'hot': 0, 'num_failed_logins': 0, 'logged_in': 1,
    'num_compromised': 0, 'root_shell': 0, 'su_attempted': 0, 'num_root': 0, 'num_file_creations': 0,
    'num_shells': 0, 'num_access_files': 0, 'num_outbound_cmds': 0, 'is_host_login': 0, 'is_guest_login': 0,
    'count': 9, 'srv_count': 9, 'serror_rate': 0.00, 'srv_serror_rate': 0.00, 'rerror_rate': 0.00,
    'srv_rerror_rate': 0.00, 'same_srv_rate': 1.00, 'diff_srv_rate': 0.00, 'srv_diff_host_rate': 0.00,
    'dst_host_count': 9, 'dst_host_srv_count': 9, 'dst_host_same_srv_rate': 1.00, 'dst_host_diff_srv_rate': 0.00,
    'dst_host_same_src_port_rate': 1.00, 'dst_host_srv_diff_host_rate': 0.00, 'dst_host_serror_rate': 0.00,
    'dst_host_srv_serror_rate': 0.00, 'dst_host_rerror_rate': 0.00, 'dst_host_srv_rerror_rate': 0.00
}

API_URL = 'http://localhost:5000/api/predict/intrusion'

def test_intrusion_prediction():
    response = requests.post(API_URL, json=example_data)
    assert response.status_code == 200
    data = response.json()
    assert 'intrusion' in data
    assert data['intrusion'] in ['normal', 'attack']

def test_intrusion_missing_field():
    # Remove um campo obrigatório
    invalid_data = example_data.copy()
    invalid_data.pop('duration')
    response = requests.post(API_URL, json=invalid_data)
    assert response.status_code == 400
    data = response.json()
    assert 'error' in data
    assert 'details' in data

def test_intrusion_wrong_type():
    # Campo com tipo errado
    invalid_data = example_data.copy()
    invalid_data['duration'] = 'not_a_number'
    response = requests.post(API_URL, json=invalid_data)
    assert response.status_code == 400
    data = response.json()
    assert 'error' in data
    assert 'details' in data

def test_intrusion_empty_payload():
    response = requests.post(API_URL, json={})
    assert response.status_code == 400
    data = response.json()
    assert 'error' in data
    assert 'details' in data

# Exemplo de dado válido para o modelo de fraude (ajuste conforme necessário)
fraud_example_data = {
    'scaled_amount': 123.45,
    'scaled_time': 1234567890.0,
}
# Adiciona V1 a V28
for i in range(1, 29):
    fraud_example_data[f'V{i}'] = 0.1

FRAUD_API_URL = 'http://localhost:5000/api/predict/fraud'

def test_fraud_prediction():
    response = requests.post(FRAUD_API_URL, json=fraud_example_data)
    assert response.status_code == 200
    data = response.json()
    assert 'is_fraud' in data
    assert isinstance(data['is_fraud'], bool)

def test_fraud_missing_field():
    invalid_data = fraud_example_data.copy()
    invalid_data.pop('scaled_amount')
    response = requests.post(FRAUD_API_URL, json=invalid_data)
    assert response.status_code == 400 or response.status_code == 500
    data = response.json()
    assert 'error' in data

def test_fraud_wrong_type():
    invalid_data = fraud_example_data.copy()
    invalid_data['scaled_amount'] = 'not_a_number'
    response = requests.post(FRAUD_API_URL, json=invalid_data)
    assert response.status_code == 400 or response.status_code == 500
    data = response.json()
    assert 'error' in data

def test_fraud_empty_payload():
    response = requests.post(FRAUD_API_URL, json={})
    assert response.status_code == 400 or response.status_code == 500
    data = response.json()
    assert 'error' in data

BLOCKCHAIN_CHAIN_URL = 'http://localhost:5000/api/blockchain/chain'
BLOCKCHAIN_ADD_URL = 'http://localhost:5000/api/blockchain/add'

def test_blockchain_get_chain():
    response = requests.get(BLOCKCHAIN_CHAIN_URL)
    assert response.status_code == 200
    data = response.json()
    assert 'chain' in data
    assert 'length' in data
    assert isinstance(data['chain'], list)

def test_blockchain_add_block():
    payload = {'log_data': 'Teste de log automatizado'}
    response = requests.post(BLOCKCHAIN_ADD_URL, json=payload)
    assert response.status_code == 201
    data = response.json()
    assert 'message' in data

def test_blockchain_add_block_missing_data():
    response = requests.post(BLOCKCHAIN_ADD_URL, json={})
    assert response.status_code == 400
    data = response.json()
    assert 'error' in data 