"""
Ponto de entrada principal da aplicação.
"""
import os
import sys
from app import create_app
from app.config import get_config
from flask import Flask, jsonify, request, send_from_directory
from .performance import performance_middleware, get_performance_metrics
from .redis_cluster import redis_cluster
import gzip
import io
from .ml_pipeline import ml_bp
from .zero_trust import zero_trust_required, require_trust_score
from .threat_intelligence import threat_detection_required
from .security_automation import security_automation_required
from .compliance_monitoring import compliance_required, audit_log, ComplianceFramework
from .analytics_dashboard import analytics_dashboard, track_metric
from .data_warehouse import data_warehouse, warehouse_event
from .reporting_system import reporting_system, generate_report
import time
from .ai_engine import ai_engine, ai_analysis
from .behavioral_analysis import behavioral_analysis, behavioral_check
from .enterprise_integration import enterprise_integration, enterprise_event

def main():
    """Função principal para inicializar a aplicação."""
    # Obtém configuração baseada no ambiente
    config = get_config()
    
    # Cria a aplicação
    app = create_app()
    
    # Configura host e porta
    host = config.API_HOST
    port = config.API_PORT
    
    print(f"🚀 Iniciando API de Segurança Cibernética")
    print(f"📍 Host: {host}")
    print(f"🔌 Porta: {port}")
    print(f"🌍 Ambiente: {config.FLASK_ENV}")
    print(f"📊 Métricas: {'Habilitadas' if config.ENABLE_METRICS else 'Desabilitadas'}")
    print(f"🔒 Rate Limiting: {config.RATE_LIMIT_REQUESTS} req/{config.RATE_LIMIT_WINDOW}s")
    print("-" * 50)
    
    # Inicia a aplicação
    if config.FLASK_ENV == 'production':
        # Em produção, usar waitress
        try:
            from waitress import serve
            serve(app, host=host, port=port)
        except ImportError:
            print("⚠️  Waitress não instalado, usando Flask development server")
            app.run(host=host, port=port, debug=False)
    else:
        # Em desenvolvimento, usar Flask development server
        app.run(host=host, port=port, debug=config.FLASK_DEBUG)

def create_app():
    app = Flask(__name__)
    # ... existing code ...
    app.register_blueprint(ml_bp)
    # ... existing code ...

    # Middleware de performance
    @app.after_request
    def after_request(response):
        # Headers de performance e cache
        response.headers['Cache-Control'] = 'public, max-age=3600, must-revalidate'
        response.headers['X-Backend'] = 'security-platform-api'
        # Compressão gzip se aceito
        if 'gzip' in request.headers.get('Accept-Encoding', ''):
            gzip_buffer = io.BytesIO()
            with gzip.GzipFile(mode='wb', fileobj=gzip_buffer) as gzip_file:
                gzip_file.write(response.get_data())
            response.set_data(gzip_buffer.getvalue())
            response.headers['Content-Encoding'] = 'gzip'
        return response

    # Endpoint de métricas de performance
    @app.route('/metrics/performance')
    def metrics_performance():
        return jsonify(get_performance_metrics())

    # Exemplo de uso do Redis Cluster
    @app.route('/cache/test')
    def cache_test():
        redis_cluster.set('test_key', {'msg': 'ok'}, ttl=60)
        value = redis_cluster.get('test_key')
        return jsonify({'value': value})

    # Endpoint de Zero Trust
    @app.route('/security/trust-score')
    @zero_trust_required(threshold=70.0)
    def get_trust_score():
        return jsonify({'trust_score': g.trust_score})

    # Endpoint de Threat Intelligence
    @app.route('/security/threats')
    @threat_detection_required()
    def get_threats():
        from .threat_intelligence import threat_intelligence
        return jsonify(threat_intelligence.get_active_threats())

    # Endpoint de Security Automation
    @app.route('/security/incidents')
    @security_automation_required()
    def get_incidents():
        from .security_automation import security_automation
        return jsonify(security_automation.get_active_incidents())

    # Endpoint de Compliance
    @app.route('/compliance/gdpr')
    @compliance_required(ComplianceFramework.GDPR)
    @audit_log('compliance_check', 'GDPR compliance check')
    def gdpr_compliance():
        from .compliance_monitoring import compliance_monitor
        return jsonify(compliance_monitor.generate_compliance_report(ComplianceFramework.GDPR))

    # Endpoint de Analytics Dashboard
    @app.route('/analytics/dashboard')
    @track_metric('dashboard_access', 'analytics')
    def get_analytics_dashboard():
        return jsonify(analytics_dashboard.get_kpi_dashboard())

    # Endpoint de Data Warehouse
    @app.route('/warehouse/events')
    @warehouse_event('warehouse_query')
    def get_warehouse_events():
        event_type = request.args.get('event_type')
        days = int(request.args.get('days', 7))
        return jsonify(data_warehouse.query_events(
            event_type=event_type,
            start_time=time.time() - (days * 24 * 3600)
        ))

    # Endpoint de Reporting
    @app.route('/reports/generate/<template_id>')
    @generate_report('security_daily', 'json')
    def generate_security_report(template_id):
        format_type = request.args.get('format', 'json')
        report_id = reporting_system.create_report(template_id, format_type=format_type)
        return jsonify({'report_id': report_id})

    # Endpoint de AI Engine
    @app.route('/ai/analyze')
    @ai_analysis('anomaly')
    def analyze_with_ai():
        data = request.get_json() or {}
        anomalies = ai_engine.detect_anomalies([data])
        return jsonify({'anomalies': anomalies})

    # Endpoint de Behavioral Analysis
    @app.route('/behavioral/profile/<user_id>')
    @behavioral_check()
    def get_behavioral_profile(user_id):
        profile = behavioral_analysis.get_user_profile(user_id)
        if not profile:
            return jsonify({'error': 'Profile not found'}), 404
        return jsonify(profile)

    # Endpoint de Enterprise Integration
    @app.route('/enterprise/status')
    @enterprise_event('integration_status_check')
    def get_enterprise_status():
        return jsonify(enterprise_integration.get_integration_status())

    # Endpoint de LDAP Authentication
    @app.route('/enterprise/ldap/auth', methods=['POST'])
    @enterprise_event('ldap_authentication')
    def ldap_auth():
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        result = enterprise_integration.authenticate_user_ldap(username, password)
        return jsonify(result)

    # Endpoint de SSO
    @app.route('/enterprise/sso/initiate')
    @enterprise_event('sso_initiation')
    def initiate_sso():
        user_id = request.args.get('user_id')
        result = enterprise_integration.initiate_sso_login(user_id)
        return jsonify(result)

    return app

if __name__ == '__main__':
    main() 