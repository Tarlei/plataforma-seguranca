"""
Sistema de autenticação JWT para a API.
"""
import jwt
import datetime
from functools import wraps
from flask import request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
import structlog

logger = structlog.get_logger()

# Simulação de banco de dados de usuários (em produção, usar PostgreSQL)
USERS_DB = {
    "admin": {
        "username": "admin",
        "password_hash": generate_password_hash("admin123"),
        "role": "admin",
        "email": "admin@security.com"
    },
    "user": {
        "username": "user", 
        "password_hash": generate_password_hash("user123"),
        "role": "user",
        "email": "user@security.com"
    }
}

def create_token(user_id, role, expires_in=3600):
    """
    Cria um token JWT.
    
    Args:
        user_id: ID do usuário
        role: Role do usuário
        expires_in: Tempo de expiração em segundos
        
    Returns:
        Token JWT
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in),
        'iat': datetime.datetime.utcnow()
    }
    
    token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    return token

def verify_token(token):
    """
    Verifica um token JWT.
    
    Args:
        token: Token JWT
        
    Returns:
        Payload do token ou None se inválido
    """
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token expirado")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Token inválido")
        return None

def token_required(f):
    """
    Decorator para proteger rotas que requerem autenticação.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Verifica se o token está no header Authorization
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Token inválido'}), 401
        
        if not token:
            return jsonify({'error': 'Token não fornecido'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Token inválido ou expirado'}), 401
        
        # Adiciona informações do usuário ao request
        request.current_user = payload
        return f(*args, **kwargs)
    
    return decorated

def role_required(required_role):
    """
    Decorator para verificar role do usuário.
    
    Args:
        required_role: Role necessária para acessar a rota
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({'error': 'Autenticação necessária'}), 401
            
            user_role = request.current_user.get('role')
            if user_role != required_role and user_role != 'admin':
                return jsonify({'error': 'Permissão insuficiente'}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator

def authenticate_user(username, password):
    """
    Autentica um usuário.
    
    Args:
        username: Nome do usuário
        password: Senha do usuário
        
    Returns:
        Usuário autenticado ou None
    """
    user = USERS_DB.get(username)
    if user and check_password_hash(user['password_hash'], password):
        return user
    return None

def register_user(username, password, email, role='user'):
    """
    Registra um novo usuário.
    
    Args:
        username: Nome do usuário
        password: Senha do usuário
        email: Email do usuário
        role: Role do usuário
        
    Returns:
        True se registrado com sucesso, False caso contrário
    """
    if username in USERS_DB:
        return False
    
    USERS_DB[username] = {
        'username': username,
        'password_hash': generate_password_hash(password),
        'email': email,
        'role': role
    }
    
    logger.info("Novo usuário registrado", username=username, role=role)
    return True

def get_user_by_id(user_id):
    """
    Obtém usuário por ID.
    
    Args:
        user_id: ID do usuário
        
    Returns:
        Dados do usuário ou None
    """
    return USERS_DB.get(user_id)

def get_all_users():
    """
    Obtém todos os usuários (sem senhas).
    
    Returns:
        Lista de usuários
    """
    users = []
    for username, user_data in USERS_DB.items():
        users.append({
            'username': user_data['username'],
            'email': user_data['email'],
            'role': user_data['role']
        })
    return users 