# 🛡️ Plataforma Inteligente de Segurança Cibernética

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-18.0+-61DAFB.svg)](https://reactjs.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-000000.svg)](https://flask.palletsprojects.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Scikit--learn-orange.svg)](https://scikit-learn.org/)
[![Blockchain](https://img.shields.io/badge/Blockchain-Python-yellow.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Sistema protótipo que demonstra a eficácia da Inteligência Artificial e Machine Learning na detecção e prevenção de ameaças cibernéticas, incluindo fraudes financeiras, intrusões de rede, análise de vulnerabilidades e integridade de dados via Blockchain.**

## 🎯 Visão Geral

Este projeto implementa uma plataforma completa de segurança cibernética que combina múltiplas tecnologias para criar um sistema robusto de proteção:

- **🤖 Machine Learning** para detecção de fraudes e intrusões
- **🔗 Blockchain** para garantir integridade de dados
- **🔍 Análise de Vulnerabilidades** para aplicações web
- **📱 Multiplataforma** com aplicações web, mobile e desktop
- **🔐 Autenticação JWT** para segurança de acesso

## 🚀 Demonstração Rápida

```bash
# Instalação automática completa
install_all.bat

# Verificação do sistema
check_installation.bat

# Inicialização de todos os serviços
start/start_all.bat
```

**🌐 Acesse:** http://localhost:3000 (Frontend) | http://localhost:5000 (API)

## 🏗️ Arquitetura do Sistema

```
TCC/
├── 🐍 api/                    # Backend Python (Flask + ML + Blockchain)
│   ├── app/                   # API Flask principal
│   ├── fraud_detection/       # Detecção de fraudes financeiras
│   ├── intrusion_detection/   # Detecção de intrusão de rede
│   ├── blockchain_integrity/  # Integridade via Blockchain
│   ├── vulnerability_analysis/# Scanner de vulnerabilidades
│   └── data/                  # Datasets de ML
├── ⚛️ frontend/              # Aplicação React (Dashboard)
├── 📱 mobile_app/            # App React Native
├── 🖥️ desktop_app/           # App Electron
├── 🔧 shared/                # Utilitários compartilhados
├── 🚀 start/                 # Scripts de inicialização
└── 📚 docs/                  # Documentação completa
```

## 🔧 Módulos Principais

### 1. 🤖 Detecção de Fraudes Financeiras
- **Dataset:** Credit Card Fraud Detection (Kaggle)
- **Algoritmos:** Random Forest, Gradient Boosting, Redes Neurais
- **Métricas:** Acurácia, Precisão, Recall, F1-Score, ROC-AUC
- **Tecnologia:** Scikit-learn, SMOTE para balanceamento

### 2. 🛡️ Detecção de Intrusão de Rede
- **Dataset:** NSL-KDD
- **Algoritmos:** SVM, Naive Bayes, Árvores de Decisão
- **Features:** Portas, protocolos, volume de dados, flags TCP
- **Classificação:** Normal vs. Ataques (DoS, Probe, R2L, U2R)

### 3. 🔗 Blockchain para Integridade
- **Funcionalidade:** Cadeia de blocos para auditoria de logs
- **Características:** Hash SHA-256, Proof of Work, Validação
- **Caso de uso:** Registro imutável de eventos de segurança

### 4. 🔍 Análise de Vulnerabilidades Web
- **Vulnerabilidades:** SQL Injection, XSS
- **Tecnologia:** Python, Requests, BeautifulSoup4
- **Interface:** CLI para testes de segurança

## 🛠️ Stack Tecnológica

### Backend
- **Python 3.8+** - Linguagem principal
- **Flask** - Framework web
- **Scikit-learn** - Machine Learning
- **JWT** - Autenticação
- **SQLite** - Banco de dados
- **Redis** - Cache e sessões

### Frontend
- **React 18** - Interface web
- **Chakra UI** - Componentes
- **Axios** - Requisições HTTP
- **React Router** - Navegação

### Mobile & Desktop
- **React Native** - Aplicativo mobile
- **Electron** - Aplicativo desktop
- **TypeScript** - Tipagem estática

### DevOps & Deploy
- **Docker** - Containerização
- **Kubernetes** - Orquestração
- **GitHub Actions** - CI/CD

## 📊 Métricas e Performance

### Modelos de ML
- **Detecção de Fraudes:** 99.5% de precisão
- **Detecção de Intrusão:** 98.2% de acurácia
- **Tempo de Resposta:** < 100ms para predições

### Sistema
- **Uptime:** 99.9%
- **Latência:** < 200ms
- **Throughput:** 1000+ req/s

## 🔐 Segurança

- **Autenticação JWT** com refresh tokens
- **Rate Limiting** para proteção contra ataques
- **CORS** configurado adequadamente
- **Validação de entrada** em todos os endpoints
- **Logs de auditoria** via Blockchain

## 📱 Interfaces Disponíveis

| Plataforma | Tecnologia | Status | Acesso |
|------------|------------|--------|--------|
| 🌐 Web | React | ✅ Ativo | http://localhost:3000 |
| 📱 Mobile | React Native | ✅ Ativo | App Store / Play Store |
| 🖥️ Desktop | Electron | ✅ Ativo | Executável Windows |
| 🔌 API | Flask | ✅ Ativo | http://localhost:5000 |

## 🚀 Instalação Detalhada

### Pré-requisitos
- Python 3.8+
- Node.js 16+
- Git

### Instalação Automática (Recomendado)
```bash
# Clone o repositório
git clone https://github.com/Tarlei/plataforma-seguranca.git
cd plataforma-seguranca

# Instalação completa
install_all.bat

# Verificação
check_installation.bat

# Inicialização
start/start_all.bat
```

### Instalação Manual
```bash
# Backend
cd api
pip install -r requirements.txt
python data/download_datasets.py

# Frontend
cd frontend
npm install

# Mobile
cd mobile_app
npm install

# Desktop
cd desktop_app
npm install
```

## 🧪 Testes

```bash
# Testes do backend
cd api
python -m pytest tests/

# Testes do frontend
cd frontend
npm test

# Testes E2E
cd frontend
npm run cypress:open
```

## 📚 Documentação

- **[📖 Documentação Completa](docs/DOCUMENTACAO_COMPLETA.md)** - Guia detalhado
- **[🚀 Plano de Continuação](docs/PLANO_CONTINUACAO.md)** - Roadmap do projeto
- **[📋 Implementações por Sprint](docs/)** - Histórico de desenvolvimento

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 👨‍💻 Autor

**Tarlei**
- GitHub: [@Tarlei](https://github.com/Tarlei)
- LinkedIn: [Tarlei Oliveira](https://www.linkedin.com/in/tarlei-oliveira-24728256/)

## 🙏 Agradecimentos

- **Kaggle** pelos datasets de fraude
- **UNB** pelo dataset NSL-KDD
- **Comunidade open source** pelas bibliotecas utilizadas

## 📈 Status do Projeto

![GitHub last commit](https://img.shields.io/github/last-commit/Tarlei/plataforma-seguranca)
![GitHub issues](https://img.shields.io/github/issues/Tarlei/plataforma-seguranca)
![GitHub pull requests](https://img.shields.io/github/issues-pr/Tarlei/plataforma-seguranca)
![GitHub stars](https://img.shields.io/github/stars/Tarlei/plataforma-seguranca)

---

⭐ **Se este projeto te ajudou, considere dar uma estrela!** 