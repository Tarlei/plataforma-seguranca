"""
Rotas da API organizadas em blueprints.
"""
from flask import Blueprint, jsonify, request
import joblib
import pandas as pd
import structlog
from marshmallow import Schema, fields, ValidationError
import sys
import os

# Adiciona o diretório raiz do projeto ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockchain_integrity.blockchain import Blockchain, Block
from vulnerability_analysis.scan_vulnerabilities import VulnerabilityScanner
from .auth import (
    authenticate_user, register_user, create_token, 
    token_required, role_required, get_all_users, get_user_by_id
)

# Configuração de logging
logger = structlog.get_logger()

# Cria blueprint para API
api_bp = Blueprint('api', __name__)

# --- Carregamento dos Modelos e Blockchain ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

try:
    fraud_model = joblib.load(os.path.join(BASE_DIR, 'fraud_detection', 'fraud_detection_model.pkl'))
    logger.info("Modelo de fraude carregado com sucesso")
except FileNotFoundError:
    fraud_model = None
    logger.warning("Modelo de fraude não encontrado. Treine o modelo antes de usar a API de fraude.")

try:
    intrusion_model = joblib.load(os.path.join(BASE_DIR, 'intrusion_detection', 'intrusion_detection_model.pkl'))
    logger.info("Modelo de intrusão carregado com sucesso")
except FileNotFoundError:
    intrusion_model = None
    logger.warning("Modelo de intrusão não encontrado. Treine o modelo antes de usar a API de intrusão.")

# Inicializa a blockchain
blockchain = Blockchain()

# Schemas de validação
class IntrusionInputSchema(Schema):
    duration = fields.Int(required=True)
    protocol_type = fields.Str(required=True)
    service = fields.Str(required=True)
    flag = fields.Str(required=True)
    src_bytes = fields.Int(required=True)
    dst_bytes = fields.Int(required=True)
    land = fields.Int(required=True)
    wrong_fragment = fields.Int(required=True)
    urgent = fields.Int(required=True)
    hot = fields.Int(required=True)
    num_failed_logins = fields.Int(required=True)
    logged_in = fields.Int(required=True)
    num_compromised = fields.Int(required=True)
    root_shell = fields.Int(required=True)
    su_attempted = fields.Int(required=True)
    num_root = fields.Int(required=True)
    num_file_creations = fields.Int(required=True)
    num_shells = fields.Int(required=True)
    num_access_files = fields.Int(required=True)
    num_outbound_cmds = fields.Int(required=True)
    is_host_login = fields.Int(required=True)
    is_guest_login = fields.Int(required=True)
    count = fields.Int(required=True)
    srv_count = fields.Int(required=True)
    serror_rate = fields.Float(required=True)
    srv_serror_rate = fields.Float(required=True)
    rerror_rate = fields.Float(required=True)
    srv_rerror_rate = fields.Float(required=True)
    same_srv_rate = fields.Float(required=True)
    diff_srv_rate = fields.Float(required=True)
    srv_diff_host_rate = fields.Float(required=True)
    dst_host_count = fields.Int(required=True)
    dst_host_srv_count = fields.Int(required=True)
    dst_host_same_srv_rate = fields.Float(required=True)
    dst_host_diff_srv_rate = fields.Float(required=True)
    dst_host_same_src_port_rate = fields.Float(required=True)
    dst_host_srv_diff_host_rate = fields.Float(required=True)
    dst_host_serror_rate = fields.Float(required=True)
    dst_host_srv_serror_rate = fields.Float(required=True)
    dst_host_rerror_rate = fields.Float(required=True)
    dst_host_srv_rerror_rate = fields.Float(required=True)

class FraudInputSchema(Schema):
    scaled_amount = fields.Float(required=True)
    scaled_time = fields.Float(required=True)
    # V1 a V28
    for i in range(1, 29):
        vars()[f'V{i}'] = fields.Float(required=True)

class VulnerabilityInputSchema(Schema):
    url = fields.Url(required=True)

class LoginSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True)

class RegisterSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True)
    email = fields.Email(required=True)
    role = fields.Str(missing='user')

# Instâncias dos schemas
intrusion_schema = IntrusionInputSchema()
fraud_schema = FraudInputSchema()
vulnerability_schema = VulnerabilityInputSchema()
login_schema = LoginSchema()
register_schema = RegisterSchema()

# --- Rotas de Autenticação ---

@api_bp.route('/auth/login', methods=['POST'])
def login():
    """
    Endpoint de login.
    ---
    Exemplo de payload:
    {
        "username": "admin",
        "password": "admin123"
    }
    Retorna: {"token": "jwt_token", "user": {...}}
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados não fornecidos."}), 400
    
    try:
        validated = login_schema.load(data)
        user = authenticate_user(validated['username'], validated['password'])
        
        if user:
            token = create_token(user['username'], user['role'])
            logger.info("Login realizado com sucesso", username=user['username'])
            
            return jsonify({
                "token": token,
                "user": {
                    "username": user['username'],
                    "email": user['email'],
                    "role": user['role']
                }
            })
        else:
            logger.warning("Tentativa de login falhou", username=validated['username'])
            return jsonify({"error": "Credenciais inválidas."}), 401
            
    except ValidationError as ve:
        logger.warning("Erro de validação no login", errors=ve.messages)
        return jsonify({"error": "Dados inválidos.", "details": ve.messages}), 400

@api_bp.route('/auth/register', methods=['POST'])
def register():
    """
    Endpoint de registro.
    ---
    Exemplo de payload:
    {
        "username": "newuser",
        "password": "password123",
        "email": "user@example.com",
        "role": "user"
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados não fornecidos."}), 400
    
    try:
        validated = register_schema.load(data)
        success = register_user(
            validated['username'],
            validated['password'],
            validated['email'],
            validated['role']
        )
        
        if success:
            logger.info("Usuário registrado com sucesso", username=validated['username'])
            return jsonify({"message": "Usuário registrado com sucesso."}), 201
        else:
            return jsonify({"error": "Usuário já existe."}), 409
            
    except ValidationError as ve:
        logger.warning("Erro de validação no registro", errors=ve.messages)
        return jsonify({"error": "Dados inválidos.", "details": ve.messages}), 400

@api_bp.route('/auth/users', methods=['GET'])
@token_required
@role_required('admin')
def get_users():
    """
    Lista todos os usuários (apenas admin).
    """
    users = get_all_users()
    return jsonify({"users": users})

@api_bp.route('/auth/profile', methods=['GET'])
@token_required
def get_profile():
    """
    Obtém perfil do usuário logado.
    """
    user = get_user_by_id(request.current_user['user_id'])
    if user:
        return jsonify({
            "username": user['username'],
            "email": user['email'],
            "role": user['role']
        })
    return jsonify({"error": "Usuário não encontrado."}), 404

# --- Rotas da API (Protegidas) ---

@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check da API.
    ---
    Retorna status da API e dos modelos.
    """
    models_status = {
        'fraud_model': fraud_model is not None,
        'intrusion_model': intrusion_model is not None
    }
    
    return jsonify({
        'status': 'healthy',
        'models': models_status,
        'blockchain_length': len(blockchain.chain)
    })

@api_bp.route('/predict/fraud', methods=['POST'])
@token_required
def predict_fraud():
    """
    Prediz se uma transação é fraude.
    ---
    Exemplo de payload:
    {
        "scaled_amount": 123.45,
        "scaled_time": 1234567890,
        "V1": 0.1, ... "V28": 0.1
    }
    Retorna: {"is_fraud": true/false}
    """
    if not fraud_model:
        logger.error("Modelo de detecção de fraude não treinado")
        return jsonify({"error": "Modelo de detecção de fraude não treinado."}), 500
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados não fornecidos."}), 400
    
    try:
        # Validação robusta com marshmallow
        validated = fraud_schema.load(data)
        
        # Usar as features do modelo para garantir ordem e presença
        feature_order = list(fraud_model.feature_names_in_)
        missing = [feat for feat in feature_order if feat not in validated]
        
        if missing:
            return jsonify({"error": f"Faltam as features: {missing}"}), 400
        
        row = [validated[feat] for feat in feature_order]
        df = pd.DataFrame([row], columns=feature_order)
        prediction = fraud_model.predict(df)
        
        logger.info("Predição de fraude realizada", 
                   is_fraud=bool(prediction[0]), 
                   features_count=len(feature_order),
                   user=request.current_user['user_id'])
        
        return jsonify({"is_fraud": bool(prediction[0])})
        
    except ValidationError as ve:
        logger.warning("Erro de validação na predição de fraude", errors=ve.messages)
        return jsonify({"error": "Dados inválidos.", "details": ve.messages}), 400
    except Exception as e:
        logger.exception("Erro ao processar predição de fraude")
        return jsonify({"error": f"Erro ao processar a predição: {e}"}), 400

@api_bp.route('/predict/intrusion', methods=['POST'])
@token_required
def predict_intrusion():
    """
    Prediz se um tráfego de rede é normal ou ataque.
    ---
    Exemplo de payload:
    {
        "duration": 0, "protocol_type": "tcp", "service": "http", ...
    }
    Retorna: {"intrusion": "normal"/"attack"}
    """
    if not intrusion_model:
        logger.error("Modelo de detecção de intrusão não treinado")
        return jsonify({"error": "Modelo de detecção de intrusão não treinado."}), 500
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados não fornecidos."}), 400
    
    try:
        # Validação robusta com marshmallow
        validated = intrusion_schema.load(data)
        df = pd.DataFrame([validated])
        prediction = intrusion_model.predict(df)
        
        logger.info("Predição de intrusão realizada", 
                   intrusion=prediction[0], 
                   features_count=len(validated),
                   user=request.current_user['user_id'])
        
        return jsonify({"intrusion": prediction[0]})
        
    except ValidationError as ve:
        logger.warning("Erro de validação na predição de intrusão", errors=ve.messages)
        return jsonify({"error": "Dados inválidos.", "details": ve.messages}), 400
    except Exception as e:
        logger.exception("Erro ao processar predição de intrusão")
        return jsonify({"error": f"Erro ao processar a predição: {e}"}), 400

@api_bp.route('/blockchain/chain', methods=['GET'])
@token_required
def get_chain():
    """
    Retorna toda a blockchain.
    ---
    Retorna: {"chain": [...], "length": int}
    """
    chain_data = [block.to_dict() for block in blockchain.chain]
    return jsonify({"chain": chain_data, "length": len(chain_data)})

@api_bp.route('/blockchain/add', methods=['POST'])
@token_required
def add_block():
    """
    Adiciona um novo bloco à blockchain.
    ---
    Exemplo de payload: {"log_data": "Mensagem de log"}
    """
    data = request.get_json()
    if not data or 'log_data' not in data:
        return jsonify({"error": "Dados de log não fornecidos."}), 400
    
    new_block = Block(
        index=len(blockchain.chain),
        timestamp=__import__('time').time(),
        data=data['log_data'],
        previous_hash=blockchain.get_latest_block().hash
    )
    blockchain.add_block(new_block)
    
    logger.info("Bloco adicionado à blockchain", 
               block_index=new_block.index, 
               data_length=len(data['log_data']),
               user=request.current_user['user_id'])
    
    return jsonify({"message": f"Bloco #{new_block.index} adicionado à blockchain."}), 201

@api_bp.route('/blockchain/validate', methods=['GET'])
@token_required
def validate_chain():
    """
    Valida a integridade da blockchain.
    ---
    Retorna: {"is_valid": bool, "details": str}
    """
    is_valid = blockchain.is_chain_valid()
    details = "Blockchain válida" if is_valid else "Blockchain inválida"
    
    logger.info("Validação da blockchain realizada", 
               is_valid=is_valid,
               user=request.current_user['user_id'])
    
    return jsonify({"is_valid": is_valid, "details": details})

@api_bp.route('/scan/vulnerability', methods=['POST'])
@token_required
@role_required('admin')
def scan_vulnerability():
    """
    Escaneia uma URL em busca de vulnerabilidades (apenas admin).
    ---
    Exemplo de payload: {"url": "http://example.com"}
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "URL não fornecida."}), 400
    
    try:
        validated = vulnerability_schema.load(data)
        scanner = VulnerabilityScanner()
        results = scanner.scan_url(validated['url'])
        
        logger.info("Scan de vulnerabilidade realizado", 
                   url=validated['url'], 
                   vulnerabilities_found=len(results),
                   user=request.current_user['user_id'])
        
        return jsonify({"url": validated['url'], "vulnerabilities": results})
        
    except ValidationError as ve:
        logger.warning("Erro de validação no scan de vulnerabilidade", errors=ve.messages)
        return jsonify({"error": "URL inválida.", "details": ve.messages}), 400
    except Exception as e:
        logger.exception("Erro ao realizar scan de vulnerabilidade")
        return jsonify({"error": f"Erro ao realizar o scan: {e}"}), 400 