# 🛡️ Plataforma Inteligente de Segurança Cibernética

Sistema protótipo que demonstra a eficácia da Inteligência Artificial e Machine Learning na detecção e prevenção de ameaças cibernéticas.

## 🚀 Início Rápido

```bash
# Instalação automática
install_all.bat

# Verificação
check_installation.bat

# Inicialização
start/start_all.bat
```

## 📚 Documentação Completa

**📖 [docs/DOCUMENTACAO_COMPLETA.md](docs/DOCUMENTACAO_COMPLETA.md)** - Guia completo com instalação, uso, arquitetura e solução de problemas.

**📋 [docs/README.md](docs/README.md)** - Índice organizado de toda a documentação.

**🚀 [docs/PLANO_CONTINUACAO.md](docs/PLANO_CONTINUACAO.md)** - Plano de evolução e melhorias do projeto.

## 🏗️ Estrutura

```
TCC/
├── api/                    # Backend Python (Flask, ML, Blockchain)
├── frontend/              # Aplicação React
├── mobile_app/            # App React Native
├── desktop_app/           # App Electron
├── shared/                # Utilitários compartilhados
├── start/                 # Scripts de inicialização
└── docs/                  # 📚 Documentação organizada
    ├── README.md          # Índice da documentação
    ├── DOCUMENTACAO_COMPLETA.md
    ├── PLANO_CONTINUACAO.md
    └── LIMPEZA_REALIZADA.md
```

## 🎯 Módulos

- **Detecção de Fraudes** - ML para transações financeiras
- **Detecção de Intrusão** - ML para tráfego de rede
- **Blockchain** - Integridade de dados
- **Análise de Vulnerabilidades** - Scanner web
- **Autenticação JWT** - Sistema de login/registro

## 🔧 Tecnologias

- **Backend:** Python, Flask, Scikit-learn, JWT
- **Frontend:** React, Chakra UI
- **Mobile:** React Native
- **Desktop:** Electron
- **ML:** Random Forest, SVM, Neural Networks
- **Segurança:** JWT, Rate Limiting, CORS

## 🔒 Autenticação

O sistema agora possui autenticação JWT:

```bash
# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Usar token nas requisições
curl -X GET http://localhost:5000/api/predict/fraud \
  -H "Authorization: Bearer <seu_token>"
```

---

**📖 Consulte [docs/DOCUMENTACAO_COMPLETA.md](docs/DOCUMENTACAO_COMPLETA.md) para instruções detalhadas.**

**🚀 Veja [docs/PLANO_CONTINUACAO.md](docs/PLANO_CONTINUACAO.md) para próximas melhorias.** 