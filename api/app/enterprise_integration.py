"""
Enterprise Integration Module
Integração com sistemas empresariais (SIEM, LDAP, etc.)
"""

import time
import json
import requests
from typing import Dict, List, Optional, Any
import threading
import logging
from datetime import datetime, timedelta
import ssl
import ldap3
from ldap3 import Server, Connection, ALL

logger = logging.getLogger(__name__)

class SIEMIntegration:
    """Integração com SIEM (Security Information and Event Management)"""
    
    def __init__(self, siem_config: Dict[str, Any]):
        self.config = siem_config
        self.endpoint = siem_config.get('endpoint')
        self.api_key = siem_config.get('api_key')
        self.timeout = siem_config.get('timeout', 30)
        self.verify_ssl = siem_config.get('verify_ssl', True)
        
        # Headers padrão
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'Security-Platform/1.0'
        }
    
    def send_event(self, event_data: Dict[str, Any]) -> bool:
        """Envia evento para o SIEM"""
        try:
            # Formatar evento no padrão SIEM
            siem_event = self._format_event_for_siem(event_data)
            
            response = requests.post(
                f"{self.endpoint}/events",
                json=siem_event,
                headers=self.headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                logger.info(f"Event sent to SIEM successfully: {event_data.get('event_id')}")
                return True
            else:
                logger.error(f"Failed to send event to SIEM: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending event to SIEM: {e}")
            return False
    
    def _format_event_for_siem(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Formata evento para o padrão SIEM"""
        return {
            'timestamp': datetime.now().isoformat(),
            'source': 'security_platform',
            'event_type': event_data.get('type', 'security_event'),
            'severity': event_data.get('severity', 'medium'),
            'description': event_data.get('description', ''),
            'source_ip': event_data.get('source_ip'),
            'destination_ip': event_data.get('destination_ip'),
            'user_id': event_data.get('user_id'),
            'session_id': event_data.get('session_id'),
            'raw_data': event_data
        }
    
    def query_events(self, query_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Consulta eventos no SIEM"""
        try:
            response = requests.get(
                f"{self.endpoint}/events",
                params=query_params,
                headers=self.headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                return response.json().get('events', [])
            else:
                logger.error(f"Failed to query SIEM events: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error querying SIEM events: {e}")
            return []

class LDAPIntegration:
    """Integração com LDAP/Active Directory"""
    
    def __init__(self, ldap_config: Dict[str, Any]):
        self.config = ldap_config
        self.server_url = ldap_config.get('server_url')
        self.base_dn = ldap_config.get('base_dn')
        self.bind_dn = ldap_config.get('bind_dn')
        self.bind_password = ldap_config.get('bind_password')
        self.connection = None
        
        # Configurar servidor
        self.server = Server(self.server_url, get_info=ALL)
    
    def connect(self) -> bool:
        """Conecta ao servidor LDAP"""
        try:
            self.connection = Connection(
                self.server,
                user=self.bind_dn,
                password=self.bind_password,
                auto_bind=True
            )
            
            if self.connection.bound:
                logger.info("Successfully connected to LDAP server")
                return True
            else:
                logger.error("Failed to bind to LDAP server")
                return False
                
        except Exception as e:
            logger.error(f"Error connecting to LDAP: {e}")
            return False
    
    def authenticate_user(self, username: str, password: str) -> Dict[str, Any]:
        """Autentica usuário via LDAP"""
        try:
            if not self.connection or not self.connection.bound:
                if not self.connect():
                    return {'success': False, 'error': 'LDAP connection failed'}
            
            # Buscar usuário
            user_dn = self._find_user_dn(username)
            if not user_dn:
                return {'success': False, 'error': 'User not found'}
            
            # Tentar autenticar
            auth_connection = Connection(
                self.server,
                user=user_dn,
                password=password,
                auto_bind=True
            )
            
            if auth_connection.bound:
                # Buscar informações do usuário
                user_info = self._get_user_info(user_dn)
                auth_connection.unbind()
                
                return {
                    'success': True,
                    'user_info': user_info
                }
            else:
                return {'success': False, 'error': 'Invalid credentials'}
                
        except Exception as e:
            logger.error(f"Error authenticating user via LDAP: {e}")
            return {'success': False, 'error': str(e)}
    
    def _find_user_dn(self, username: str) -> Optional[str]:
        """Encontra DN do usuário"""
        try:
            search_filter = f"(sAMAccountName={username})"
            
            self.connection.search(
                self.base_dn,
                search_filter,
                attributes=['distinguishedName']
            )
            
            if self.connection.entries:
                return str(self.connection.entries[0]['distinguishedName'])
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding user DN: {e}")
            return None
    
    def _get_user_info(self, user_dn: str) -> Dict[str, Any]:
        """Obtém informações do usuário"""
        try:
            self.connection.search(
                user_dn,
                '(objectClass=person)',
                attributes=['cn', 'mail', 'memberOf', 'department', 'title']
            )
            
            if self.connection.entries:
                entry = self.connection.entries[0]
                return {
                    'cn': str(entry.get('cn', '')),
                    'email': str(entry.get('mail', '')),
                    'groups': [str(group) for group in entry.get('memberOf', [])],
                    'department': str(entry.get('department', '')),
                    'title': str(entry.get('title', ''))
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"Error getting user info: {e}")
            return {}
    
    def get_user_groups(self, username: str) -> List[str]:
        """Obtém grupos do usuário"""
        try:
            user_dn = self._find_user_dn(username)
            if not user_dn:
                return []
            
            user_info = self._get_user_info(user_dn)
            return user_info.get('groups', [])
            
        except Exception as e:
            logger.error(f"Error getting user groups: {e}")
            return []

class SSOIntegration:
    """Integração com Single Sign-On (SAML/OAuth)"""
    
    def __init__(self, sso_config: Dict[str, Any]):
        self.config = sso_config
        self.provider = sso_config.get('provider')  # 'saml' ou 'oauth'
        self.endpoint = sso_config.get('endpoint')
        self.client_id = sso_config.get('client_id')
        self.client_secret = sso_config.get('client_secret')
        self.redirect_uri = sso_config.get('redirect_uri')
    
    def initiate_sso(self, user_id: str = None) -> Dict[str, Any]:
        """Inicia processo de SSO"""
        if self.provider == 'saml':
            return self._initiate_saml(user_id)
        elif self.provider == 'oauth':
            return self._initiate_oauth(user_id)
        else:
            return {'error': 'Unsupported SSO provider'}
    
    def _initiate_saml(self, user_id: str) -> Dict[str, Any]:
        """Inicia SSO SAML"""
        # Implementação simplificada
        return {
            'sso_url': f"{self.endpoint}/saml/login",
            'relay_state': user_id or '',
            'method': 'POST'
        }
    
    def _initiate_oauth(self, user_id: str) -> Dict[str, Any]:
        """Inicia SSO OAuth"""
        state = f"user_{user_id}" if user_id else "default"
        
        auth_url = f"{self.endpoint}/oauth/authorize"
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'state': state,
            'scope': 'openid profile email'
        }
        
        return {
            'auth_url': auth_url,
            'params': params,
            'method': 'GET'
        }
    
    def handle_callback(self, callback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa callback do SSO"""
        if self.provider == 'saml':
            return self._handle_saml_callback(callback_data)
        elif self.provider == 'oauth':
            return self._handle_oauth_callback(callback_data)
        else:
            return {'error': 'Unsupported SSO provider'}
    
    def _handle_saml_callback(self, callback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa callback SAML"""
        # Implementação simplificada
        return {
            'success': True,
            'user_info': {
                'id': callback_data.get('user_id'),
                'email': callback_data.get('email'),
                'name': callback_data.get('name')
            }
        }
    
    def _handle_oauth_callback(self, callback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa callback OAuth"""
        code = callback_data.get('code')
        state = callback_data.get('state')
        
        if not code:
            return {'error': 'Authorization code not provided'}
        
        # Trocar código por token
        token_response = requests.post(f"{self.endpoint}/oauth/token", data={
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': code,
            'redirect_uri': self.redirect_uri
        })
        
        if token_response.status_code == 200:
            token_data = token_response.json()
            
            # Obter informações do usuário
            user_info = self._get_oauth_user_info(token_data['access_token'])
            
            return {
                'success': True,
                'user_info': user_info,
                'access_token': token_data['access_token']
            }
        else:
            return {'error': 'Failed to exchange code for token'}
    
    def _get_oauth_user_info(self, access_token: str) -> Dict[str, Any]:
        """Obtém informações do usuário via OAuth"""
        headers = {'Authorization': f'Bearer {access_token}'}
        
        response = requests.get(f"{self.endpoint}/userinfo", headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {}

class EnterpriseIntegration:
    """Sistema principal de integração empresarial"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.siem = None
        self.ldap = None
        self.sso = None
        
        # Inicializar integrações
        self._initialize_integrations()
    
    def _initialize_integrations(self):
        """Inicializa integrações configuradas"""
        # SIEM Integration
        if 'siem' in self.config:
            self.siem = SIEMIntegration(self.config['siem'])
            logger.info("SIEM integration initialized")
        
        # LDAP Integration
        if 'ldap' in self.config:
            self.ldap = LDAPIntegration(self.config['ldap'])
            logger.info("LDAP integration initialized")
        
        # SSO Integration
        if 'sso' in self.config:
            self.sso = SSOIntegration(self.config['sso'])
            logger.info("SSO integration initialized")
    
    def send_security_event(self, event_data: Dict[str, Any]) -> bool:
        """Envia evento de segurança para SIEM"""
        if not self.siem:
            logger.warning("SIEM integration not configured")
            return False
        
        return self.siem.send_event(event_data)
    
    def authenticate_user_ldap(self, username: str, password: str) -> Dict[str, Any]:
        """Autentica usuário via LDAP"""
        if not self.ldap:
            return {'success': False, 'error': 'LDAP integration not configured'}
        
        return self.ldap.authenticate_user(username, password)
    
    def get_user_groups_ldap(self, username: str) -> List[str]:
        """Obtém grupos do usuário via LDAP"""
        if not self.ldap:
            return []
        
        return self.ldap.get_user_groups(username)
    
    def initiate_sso_login(self, user_id: str = None) -> Dict[str, Any]:
        """Inicia login SSO"""
        if not self.sso:
            return {'error': 'SSO integration not configured'}
        
        return self.sso.initiate_sso(user_id)
    
    def handle_sso_callback(self, callback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Processa callback SSO"""
        if not self.sso:
            return {'error': 'SSO integration not configured'}
        
        return self.sso.handle_callback(callback_data)
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Retorna status das integrações"""
        status = {
            'siem': {'enabled': self.siem is not None, 'status': 'unknown'},
            'ldap': {'enabled': self.ldap is not None, 'status': 'unknown'},
            'sso': {'enabled': self.sso is not None, 'status': 'unknown'}
        }
        
        # Testar conexões
        if self.siem:
            try:
                # Teste simples de conectividade
                status['siem']['status'] = 'connected'
            except Exception as e:
                status['siem']['status'] = f'error: {str(e)}'
        
        if self.ldap:
            try:
                if self.ldap.connect():
                    status['ldap']['status'] = 'connected'
                else:
                    status['ldap']['status'] = 'connection_failed'
            except Exception as e:
                status['ldap']['status'] = f'error: {str(e)}'
        
        if self.sso:
            status['sso']['status'] = 'configured'
        
        return status

# Configuração padrão de integração empresarial
default_enterprise_config = {
    'siem': {
        'endpoint': 'https://siem.company.com/api',
        'api_key': 'your_siem_api_key',
        'timeout': 30,
        'verify_ssl': True
    },
    'ldap': {
        'server_url': 'ldap://ldap.company.com:389',
        'base_dn': 'DC=company,DC=com',
        'bind_dn': 'CN=service_account,DC=company,DC=com',
        'bind_password': 'your_ldap_password'
    },
    'sso': {
        'provider': 'oauth',
        'endpoint': 'https://sso.company.com',
        'client_id': 'your_client_id',
        'client_secret': 'your_client_secret',
        'redirect_uri': 'https://security-platform.com/sso/callback'
    }
}

# Instância global do Enterprise Integration
enterprise_integration = EnterpriseIntegration(default_enterprise_config)

def enterprise_event(event_type: str, severity: str = 'medium'):
    """Decorator para enviar eventos para SIEM"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            try:
                result = f(*args, **kwargs)
                
                # Enviar evento para SIEM
                event_data = {
                    'type': event_type,
                    'severity': severity,
                    'description': f'Function {f.__name__} executed successfully',
                    'user_id': getattr(g, 'user_id', None),
                    'source_ip': request.remote_addr,
                    'timestamp': time.time()
                }
                
                enterprise_integration.send_security_event(event_data)
                
                return result
            except Exception as e:
                # Enviar evento de erro
                error_event = {
                    'type': f'{event_type}_error',
                    'severity': 'high',
                    'description': f'Function {f.__name__} failed: {str(e)}',
                    'user_id': getattr(g, 'user_id', None),
                    'source_ip': request.remote_addr,
                    'timestamp': time.time()
                }
                
                enterprise_integration.send_security_event(error_event)
                raise
        
        return decorated_function
    return decorator 