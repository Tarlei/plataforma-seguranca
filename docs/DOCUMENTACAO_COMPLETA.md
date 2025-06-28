# 📚 Documentação Completa - Plataforma de Segurança Cibernética

## 🎯 Visão Geral do Projeto

**Tema:** Plataforma Inteligente de Segurança Cibernética com Ênfase em Análise de Transações e Proteção de Redes

**Objetivo Geral:** Desenvolver e implementar um sistema protótipo que demonstre a eficácia da Inteligência Artificial e Machine Learning na detecção e prevenção de ameaças cibernéticas, incluindo fraudes financeiras e intrusões de rede, além de explorar a integridade de dados via Blockchain e a análise de vulnerabilidades em aplicações.

---

## 🏗️ Arquitetura do Sistema

### Estrutura do Projeto
```
TCC/
├── api/                          # Backend Python (Flask, ML, Blockchain)
│   ├── app/                      # API Flask principal
│   ├── fraud_detection/          # Módulo de detecção de fraudes
│   ├── intrusion_detection/      # Módulo de detecção de intrusão
│   ├── blockchain_integrity/     # Módulo de integridade blockchain
│   ├── vulnerability_analysis/   # Módulo de análise de vulnerabilidades
│   ├── data/                     # Datasets de ML
│   └── setup/                    # Scripts de configuração
├── frontend/                     # Aplicação React (painel web)
├── mobile_app/                   # Aplicativo React Native
├── desktop_app/                  # Aplicativo Electron
├── shared/                       # Utilitários e testes compartilhados
├── start/                        # Scripts de inicialização
└── docs/                         # Documentação adicional
```

---

## 🔧 Módulos da Plataforma

### 1. **Detecção de Fraudes em Transações Financeiras**

**Objetivo:** Construir um modelo de ML capaz de identificar padrões anômalos em transações financeiras.

**Dataset:** Credit Card Fraud Detection (Kaggle)
- **Arquivo:** `data/creditcard.csv` (~284MB)
- **Fonte:** [Kaggle - Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)

**Tecnologias:**
- Algoritmos: Random Forest, Gradient Boosting, Redes Neurais
- Métricas: Acurácia, precisão, recall, F1-score, ROC-AUC
- Pré-processamento: SMOTE para balanceamento de classes

**Arquivo de Saída:** `fraud_detection/fraud_detection_model.pkl`

### 2. **Sistema de Detecção de Intrusão Baseado em ML**

**Objetivo:** Desenvolver um sistema que monitore o tráfego de rede e utilize ML para identificar atividades suspeitas.

**Dataset:** NSL-KDD
- **Arquivo:** `data/KDDTrain+.txt` (~11MB)
- **Fonte:** [UNB - NSL-KDD Dataset](https://www.unb.ca/cic/datasets/nsl.html)

**Tecnologias:**
- Algoritmos: SVM, Naive Bayes, Árvores de Decisão, Autoencoders
- Features: Portas, protocolos, volume de dados, flags TCP
- Classificação: Normal vs. tipos de ataque (DoS, Probe, R2L, U2R)

**Arquivo de Saída:** `intrusion_detection/intrusion_detection_model.pkl`

### 3. **Implementação e Análise de Blockchain**

**Objetivo:** Demonstrar como a tecnologia blockchain pode garantir a integridade e imutabilidade de registros críticos.

**Funcionalidades:**
- Criação de blockchain simplificada em Python
- Validação de integridade via cadeia de hashes
- Caso de uso: Auditoria de logs de segurança
- Endpoints: Visualização da cadeia e adição de blocos

**Estrutura do Bloco:**
- `index`: Posição na cadeia
- `timestamp`: Momento de criação
- `data`: Dados armazenados (hash de logs, transações)
- `previous_hash`: Hash do bloco anterior
- `hash`: Hash do bloco atual
- `nonce`: Número para Proof of Work

### 4. **Ferramenta de Análise de Vulnerabilidades Web**

**Objetivo:** Desenvolver uma ferramenta básica para identificar vulnerabilidades comuns em aplicações web.

**Vulnerabilidades Detectadas:**
- **SQL Injection:** Teste de payloads como `' OR 1=1 --`
- **Cross-Site Scripting (XSS):** Teste de payloads como `<script>alert('xss')</script>`

**Tecnologias:**
- Python com `requests` para requisições HTTP
- `BeautifulSoup4` e `lxml` para parsing de HTML
- Interface CLI para fornecer URLs

**⚠️ Aviso:** Usar apenas em aplicações próprias ou com permissão explícita.

---

## 🚀 Guia de Instalação e Configuração

### Pré-requisitos

#### 1. Python 3.8+
```bash
# Download: https://www.python.org/downloads/
# Importante: Marque "Add Python to PATH" durante a instalação
python --version
```

#### 2. Node.js 16+
```bash
# Download: https://nodejs.org/
node --version
npm --version
```

### Instalação Automática (Recomendado)

```bash
# Execute o script de instalação completa
install_all.bat

# Verifique se tudo está instalado corretamente
check_installation.bat
```

### Instalação Manual

#### 1. Dependências Python (Backend)
```bash
cd api
pip install -r requirements.txt
```

#### 2. Dependências Frontend (React)
```bash
cd frontend
npm install
```

#### 3. Dependências Mobile (React Native)
```bash
cd mobile_app
npm install
```

#### 4. Dependências Desktop (Electron)
```bash
cd desktop_app
npm install
```

### Download dos Datasets

#### Opção 1: Automático
```bash
cd api
python data/download_datasets.py
```

#### Opção 2: Manual
- **Credit Card Fraud:** Baixe de Kaggle e coloque em `api/data/creditcard.csv`
- **NSL-KDD:** Baixe de UNB e coloque em `api/data/KDDTrain+.txt`

### Treinamento dos Modelos

```bash
cd api
python fraud_detection/detect_fraud.py
python intrusion_detection/detect_intrusion.py
```

---

## 🎮 Como Usar

### Inicialização do Sistema

#### Script Automático (Recomendado)
```bash
start/start_all.bat
```

#### Inicialização Manual

**Backend (API Flask):**
```bash
cd api
python app/main.py
```
**URL:** http://localhost:5000

**Frontend (React):**
```bash
cd frontend
npm start
```
**URL:** http://localhost:3000

**Mobile (React Native):**
```bash
cd mobile_app
npx react-native run-android  # Android
npx react-native run-ios      # iOS
```

**Desktop (Electron):**
```bash
cd desktop_app
npm start
```

### Uso da API JS Compartilhada

Todos os apps JS devem usar o arquivo `shared/api.js`:

```javascript
import { predictFraud, predictIntrusion, scanVulnerability, getBlockchain } from '../shared/api';

// Exemplo de uso
const result = await predictFraud(fraudData);
```

### Testes Compartilhados

Use o modelo de teste em `shared/__tests__/api.test.js`:

```bash
# Copie para o diretório de testes do seu app
cp shared/__tests__/api.test.js frontend/src/__tests__/
```

---

## 📋 Checklist de Progresso

### ✅ Concluído
- [x] Estrutura do projeto
- [x] API Flask básica
- [x] Frontend React
- [x] Módulo Blockchain
- [x] Módulo Vulnerability Scanner
- [x] Dependências instaladas
- [x] Datasets baixados
- [x] Modelos treinados
- [x] Limpeza e padronização do código

### 🔄 Em Andamento
- [ ] Warnings do frontend corrigidos
- [ ] Documentação técnica completa

### ❌ Pendente
- [ ] Testes implementados
- [ ] Melhorias de segurança
- [ ] Deploy em produção
- [ ] Funcionalidades avançadas

---

## 🛠️ Desenvolvimento e Manutenção

### Boas Práticas
- **Não duplique arquivos utilitários** entre apps
- **Use variáveis de ambiente** para configurar endereços da API
- **Mantenha cada módulo** em sua respectiva pasta
- **Use sempre** `start/start_all.bat` para inicialização
- **Consulte** `shared/` para utilitários e testes

### Estrutura de Arquivos Padronizada
```
shared/
├── api.js                    # Utilitários de API compartilhados
└── __tests__/
    └── api.test.js          # Modelo de teste de integração
```

### Scripts de Inicialização
- **Principal:** `start/start_all.bat`
- **Verificação:** `check_installation.bat`
- **Instalação:** `install_all.bat`

---

## 🔍 Solução de Problemas

### Python não encontrado
- Verifique se Python está no PATH
- Reinstale Python marcando "Add to PATH"

### Node.js não encontrado
- Verifique se Node.js está no PATH
- Reinstale Node.js

### Erro de dependências Python
```bash
cd api
pip install --upgrade pip
pip install -r requirements.txt
```

### Erro de dependências Node.js
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### Erro de download de datasets
- Verifique conexão com internet
- Configure `kaggle.json` para datasets do Kaggle
- Baixe manualmente se necessário

---

## 📚 Recursos Adicionais

### Documentação Técnica
- **API:** Consulte `api/app/main.py` para endpoints
- **Modelos ML:** Consulte os READMEs específicos de cada módulo
- **Frontend:** Consulte `frontend/README.md`
- **Mobile:** Consulte `mobile_app/README.md`

### Links Úteis
- [React Native Documentation](https://reactnative.dev/docs/getting-started)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)

---

## 🎯 Próximos Passos

1. **Teste a API:** Acesse http://localhost:5000
2. **Teste o Frontend:** Acesse http://localhost:3000
3. **Execute os testes:** `npm test` (frontend) ou `pytest` (backend)
4. **Consulte a documentação:** Leia os READMEs de cada módulo

---

*Esta documentação consolida todas as informações dos arquivos .md do projeto, eliminando duplicações e organizando de forma profissional.* 