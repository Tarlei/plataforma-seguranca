# 🤝 Guia de Contribuição

Obrigado por considerar contribuir para a **Plataforma Inteligente de Segurança Cibernética**! 

## 📋 Índice

- [Como Contribuir](#como-contribuir)
- [Configuração do Ambiente](#configuração-do-ambiente)
- [Padrões de Código](#padrões-de-código)
- [Processo de Pull Request](#processo-de-pull-request)
- [Reportando Bugs](#reportando-bugs)
- [Solicitando Funcionalidades](#solicitando-funcionalidades)

## 🚀 Como Contribuir

### 1. Fork e Clone

```bash
# Fork o repositório no GitHub
# Clone seu fork
git clone https://github.com/Tarlei/plataforma-seguranca.git
cd plataforma-seguranca

# Adicione o repositório original como upstream
git remote add upstream https://github.com/Tarlei/plataforma-seguranca.git
```

### 2. Crie uma Branch

```bash
# Crie uma branch para sua feature
git checkout -b feature/nova-funcionalidade

# Ou para correção de bug
git checkout -b fix/correcao-bug
```

### 3. Faça suas Mudanças

- Implemente suas mudanças
- Adicione testes quando apropriado
- Atualize a documentação
- Siga os padrões de código

### 4. Commit e Push

```bash
# Adicione suas mudanças
git add .

# Faça o commit com uma mensagem descritiva
git commit -m "feat: adiciona nova funcionalidade de detecção"

# Push para sua branch
git push origin feature/nova-funcionalidade
```

### 5. Abra um Pull Request

- Vá para o repositório original no GitHub
- Clique em "New Pull Request"
- Selecione sua branch
- Preencha o template do PR

## 🔧 Configuração do Ambiente

### Pré-requisitos

- Python 3.8+
- Node.js 16+
- Git

### Instalação

```bash
# Clone o repositório
git clone https://github.com/Tarlei/plataforma-seguranca.git
cd plataforma-seguranca

# Instalação automática
install_all.bat

# Ou instalação manual
cd api && pip install -r requirements.txt
cd ../frontend && npm install
cd ../mobile_app && npm install
cd ../desktop_app && npm install
```

### Executando o Projeto

```bash
# Inicialização completa
start/start_all.bat

# Ou manualmente
cd api && python app/main.py
cd ../frontend && npm start
```

## 📝 Padrões de Código

### Python (Backend)

- **PEP 8** para estilo de código
- **Type hints** quando possível
- **Docstrings** para funções e classes
- **Testes unitários** para novas funcionalidades

```python
def detect_fraud(transaction_data: dict) -> dict:
    """
    Detecta fraudes em transações financeiras.
    
    Args:
        transaction_data: Dados da transação
        
    Returns:
        dict: Resultado da análise com score de fraude
    """
    # Implementação
    pass
```

### JavaScript/TypeScript (Frontend)

- **ESLint** e **Prettier** para formatação
- **TypeScript** para tipagem
- **Componentes funcionais** com hooks
- **Testes com Jest e React Testing Library**

```typescript
interface FraudDetectionProps {
  transactionData: TransactionData;
  onResult: (result: FraudResult) => void;
}

const FraudDetection: React.FC<FraudDetectionProps> = ({
  transactionData,
  onResult
}) => {
  // Implementação
};
```

### Commits

Use o padrão **Conventional Commits**:

```
feat: adiciona nova funcionalidade de detecção
fix: corrige bug na autenticação
docs: atualiza documentação da API
style: formata código conforme padrões
refactor: refatora módulo de ML
test: adiciona testes para nova funcionalidade
chore: atualiza dependências
```

## 🔄 Processo de Pull Request

### 1. Preparação

- [ ] Fork o repositório
- [ ] Clone seu fork
- [ ] Crie uma branch para sua feature
- [ ] Configure o ambiente de desenvolvimento

### 2. Desenvolvimento

- [ ] Implemente suas mudanças
- [ ] Adicione testes
- [ ] Atualize documentação
- [ ] Execute testes localmente

### 3. Submissão

- [ ] Commit suas mudanças
- [ ] Push para sua branch
- [ ] Abra um Pull Request
- [ ] Preencha o template do PR

### 4. Revisão

- [ ] Aguarde a revisão
- [ ] Responda aos comentários
- [ ] Faça ajustes se necessário
- [ ] Aguarde a aprovação

## 🐛 Reportando Bugs

### Antes de Reportar

1. Verifique se o bug já foi reportado
2. Teste com a versão mais recente
3. Reproduza o bug consistentemente

### Informações Necessárias

- **Descrição clara** do bug
- **Passos para reproduzir**
- **Comportamento esperado**
- **Comportamento atual**
- **Informações do sistema**
- **Logs de erro**

## 💡 Solicitando Funcionalidades

### Antes de Solicitar

1. Verifique se a funcionalidade já foi solicitada
2. Pesquise se existe uma solução alternativa
3. Considere o impacto na arquitetura

### Informações Necessárias

- **Descrição clara** da funcionalidade
- **Problema que resolve**
- **Solução proposta**
- **Alternativas consideradas**
- **Mockups/screenshots** (se aplicável)

## 🏷️ Labels e Milestones

### Labels Comuns

- `bug` - Problemas no código
- `enhancement` - Novas funcionalidades
- `documentation` - Mudanças na documentação
- `good first issue` - Boas para iniciantes
- `help wanted` - Precisa de ajuda
- `priority: high` - Alta prioridade
- `priority: low` - Baixa prioridade

## 📞 Comunicação

- **Issues**: Para bugs e funcionalidades
- **Discussions**: Para discussões gerais
- **Pull Requests**: Para contribuições de código

## 🎯 Áreas de Contribuição

### Backend (Python/Flask)
- Módulos de Machine Learning
- APIs REST
- Autenticação e autorização
- Testes unitários

### Frontend (React)
- Componentes de UI
- Integração com APIs
- Testes de componentes
- Melhorias de UX

### Mobile (React Native)
- Componentes nativos
- Integração com APIs
- Testes de aplicativo
- Otimizações de performance

### DevOps
- CI/CD pipelines
- Docker containers
- Kubernetes manifests
- Monitoramento

## 🙏 Agradecimentos

Obrigado por contribuir para tornar este projeto melhor! Sua contribuição é muito valorizada.

---

**Precisa de ajuda?** Abra uma issue ou participe das discussões! 