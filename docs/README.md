# 🛡️ **Plataforma de Cibersegurança - TCC**

## **📋 Visão Geral**
Plataforma completa de cibersegurança desenvolvida como Trabalho de Conclusão de Curso, integrando **Machine Learning**, **Blockchain** e **Análise de Vulnerabilidades** em uma arquitetura moderna e escalável.

## **🏗️ Arquitetura**

### **Backend (Python/Flask)**
- **API REST** com autenticação JWT
- **Machine Learning** para detecção de fraude e intrusão
- **Blockchain** para integridade de dados
- **Scanner de vulnerabilidades** automatizado
- **Monitoramento** com Prometheus e alertas
- **Testes** unitários e de integração
- **CI/CD** com GitHub Actions

### **Frontend (React)**
- **Dashboard** interativo com métricas em tempo real
- **Componentes** modulares e reutilizáveis
- **Tema** dark/light responsivo
- **Integração** com APIs do backend

### **Mobile (React Native)**
- **Aplicativo nativo** para Android/iOS
- **Notificações** push para alertas
- **Sincronização** offline/online
- **Interface** adaptativa

### **Desktop (Electron)**
- **Aplicação desktop** multiplataforma
- **Integração** com sistema operacional
- **Monitoramento** local
- **Backup** automático

## **🚀 Status do Projeto**

### **✅ Sprint 1 - Concluído**
- **Autenticação JWT** com roles (admin/user)
- **Banco PostgreSQL** com migrations (Alembic)
- **6 modelos de dados** implementados
- **Scripts de automação** criados
- **Documentação** organizada

### **✅ Sprint 2 - Concluído**
- **Pipeline CI/CD** completo com GitHub Actions
- **Testes de integração** abrangentes
- **Sistema de monitoramento** com Prometheus
- **Alertas** baseados em thresholds
- **Scripts de automação** para testes e formatação

### **🔄 Sprint 3 - Em Andamento**
- **Testes E2E** e Load Testing
- **Blue-Green Deployments**
- **Feature Flags** e APM
- **Otimizações** de Performance

### **⏳ Sprint 4 - Pendente**
- **Kubernetes** e Service Mesh
- **Auto-scaling** e Multi-region
- **Disaster Recovery**
- **Microserviços**

## **🔧 Tecnologias Utilizadas**

### **Backend**
- **Python 3.11** com Flask
- **PostgreSQL** com SQLAlchemy
- **JWT** para autenticação
- **Prometheus** para monitoramento
- **Docker** para containerização

### **Frontend**
- **React 18** com hooks
- **Material-UI** para componentes
- **Axios** para requisições HTTP
- **Chart.js** para gráficos

### **Mobile**
- **React Native** com Expo
- **TypeScript** para tipagem
- **AsyncStorage** para cache local

### **DevOps**
- **GitHub Actions** para CI/CD
- **Docker Compose** para desenvolvimento
- **Prometheus + Grafana** para monitoramento
- **pytest** para testes automatizados

## **📦 Instalação e Configuração**

### **Pré-requisitos**
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker e Docker Compose

### **Instalação Rápida**
```bash
# Clone o repositório
git clone <repository-url>
cd TCC

# Instalação completa
./install_all.bat

# Ou instalação manual
cd api && pip install -r requirements.txt
cd ../frontend && npm install
cd ../mobile_app && npm install
cd ../desktop_app && npm install
```

### **Configuração do Banco**
```bash
# Inicializar banco de dados
cd api
python scripts/init_database.py

# Ou usar o script batch
scripts/init_database.bat
```

### **Execução**
```bash
# Iniciar todos os serviços
./start/start_all.bat

# Ou individualmente
cd api && python app/main.py
cd frontend && npm start
cd mobile_app && npm start
cd desktop_app && npm start
```

## **🧪 Testes**

### **Executar Testes**
```bash
# Todos os testes
cd api
python scripts/run_tests.py

# Apenas testes de integração
python scripts/run_tests.py --type integration

# Com relatório de cobertura
python scripts/run_tests.py --cov
```

### **Formatação de Código**
```bash
# Formatar código
python scripts/format_code.py

# Verificar formatação
python scripts/format_code.py --check
```

## **📊 Monitoramento**

### **Métricas Disponíveis**
- **HTTP Requests**: Contadores por endpoint e status
- **Response Time**: Histograma de tempos de resposta
- **System Metrics**: CPU, memória, disco
- **Business Metrics**: Predições, erros, usuários ativos

### **Alertas Configurados**
- **CPU > 80%**: Alerta de uso alto de CPU
- **Memory > 85%**: Alerta de uso alto de memória
- **Error Rate > 5%**: Alerta de taxa de erro alta
- **Response Time > 2s**: Alerta de resposta lenta

### **Acesso às Métricas**
- **Prometheus**: http://localhost:8000/metrics
- **Grafana**: http://localhost:3000 (configurar datasource)

## **🔐 Autenticação**

### **Usuários Padrão**
```bash
# Admin
Username: admin
Password: admin123
Role: admin

# Usuário
Username: user
Password: user123
Role: user
```

### **Endpoints Protegidos**
- **GET /api/auth/profile**: Perfil do usuário
- **POST /api/predict/fraud**: Predição de fraude
- **POST /api/predict/intrusion**: Predição de intrusão
- **GET /api/blockchain/chain**: Cadeia blockchain
- **POST /api/scan/vulnerability**: Scan de vulnerabilidades (apenas admin)

## **📚 Documentação**

### **Documentos Principais**
- [📋 Plano de Continuação](docs/PLANO_CONTINUACAO.md)
- [🚀 Sprint 1 - Implementações](docs/IMPLEMENTACOES_SPRINT1.md)
- [🚀 Sprint 2 - Implementações](docs/IMPLEMENTACOES_SPRINT2.md)
- [📖 Documentação Completa](docs/DOCUMENTACAO_COMPLETA.md)

### **Guias Específicos**
- [🔧 Configuração de Ambiente](docs/CONFIGURACAO_AMBIENTE.md)
- [🧪 Guia de Testes](docs/GUIA_TESTES.md)
- [📊 Monitoramento](docs/MONITORAMENTO.md)
- [🔐 Segurança](docs/SEGURANCA.md)

## **🤝 Contribuição**

### **Fluxo de Desenvolvimento**
1. **Fork** do repositório
2. **Branch** para feature (`git checkout -b feature/nova-funcionalidade`)
3. **Commit** das mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. **Push** para branch (`git push origin feature/nova-funcionalidade`)
5. **Pull Request** para main

### **Padrões de Código**
- **Python**: PEP 8, Black, isort
- **JavaScript**: ESLint, Prettier
- **Testes**: pytest, Jest
- **Commits**: Conventional Commits

## **📈 Roadmap**

### **Versão 1.0 (Atual)**
- ✅ Autenticação e autorização
- ✅ Detecção de fraude e intrusão
- ✅ Blockchain para integridade
- ✅ Scanner de vulnerabilidades
- ✅ Monitoramento básico

### **Versão 2.0 (Próxima)**
- 🔄 Testes E2E e load testing
- 🔄 Blue-green deployments
- 🔄 Feature flags
- 🔄 APM avançado

### **Versão 3.0 (Futura)**
- ⏳ Kubernetes e service mesh
- ⏳ Auto-scaling
- ⏳ Multi-region
- ⏳ Microserviços

## **📞 Suporte**

### **Canais de Ajuda**
- **Issues**: GitHub Issues para bugs e features
- **Documentação**: Docs detalhados em `/docs`
- **Exemplos**: Código comentado e exemplos

### **Ambiente de Desenvolvimento**
- **Backend**: http://localhost:5000
- **Frontend**: http://localhost:3000
- **Mobile**: Expo DevTools
- **Desktop**: Electron DevTools

---

**🎓 Trabalho de Conclusão de Curso**
**📅 2024** | **👨‍💻 Desenvolvido com ❤️** 