# Agente Text2SQL para E-Commerce 🛍️

Um agente inteligente que traduz perguntas em linguagem natural para análises de dados reais usando SQL, PydanticAI e Gemini 2.5 Flash. Perfeito para análises de vendas, clientes, produtos e logística sem escrever uma linha de SQL.

## 🚀 Setup Rápido

### Pré-requisitos
- Python 3.10+
- Chave de API do Google Gemini (https://aistudio.google.com/apikey)
- Arquivo `banco.db` (base de dados SQLite do e-commerce)

### 1️⃣ Clonar e Preparar

```bash
git clone 
cd Agente
```

### 2️⃣ Instalar Dependências

```bash
# Se usar pip
pip install -e .

# Ou com uv (mais rápido)
uv sync
```

### 3️⃣ Configurar API Key

Crie um arquivo `.env` na raiz do projeto:

```env
GOOGLE_API_KEY=sua-chave-api-aqui
```

### 4️⃣ Colocar o Banco de Dados

Copie o arquivo `banco.db` (fornecido) para a raiz do projeto:

```
Agente/
├── banco.db          
├── main.py
├── pyproject.toml
├── README.md
└── src/
    └── text2sql/
```

## 📊 Uso

### CLI Interativo

```bash
python main.py
```

Exemplo de pergunta:
```
Pergunta: Qual é o top 10 produtos mais vendidos?
```

### Pergunta Única

```bash
python main.py "Qual é a receita total por categoria de produto?"
```

## 📈 Exemplos de Perguntas

### 💰 Análise de Vendas
- Top 10 produtos mais vendidos
- Receita total por categoria
- Ticket médio por estado
- Evolução de vendas por mês

### 📦 Logística
- Quantidade de pedidos por status
- % de pedidos entregues no prazo por estado
- Atrasos mais frequentes
- Tempo médio de entrega

### ⭐ Satisfação
- Média de avaliação geral
- Top 10 vendedores por avaliação
- Produtos com pior avaliação
- Categorias com taxa de reclamação

### 👥 Consumidores
- Estados com maior volume de pedidos
- Estados com maior ticket médio
- Clientes mais ativos
- Clientes com maior atraso

### 🛒 Vendedores & Produtos
- Produtos mais vendidos por estado
- Categorias com maior taxa de devoluções
- Vendedores com melhor performance
- Produtos com maior variação de preço

## 📊 Estrutura do Banco

**7 Tabelas Disponíveis:**

- **dim_consumidores**: Info de clientes (estado, cidade, etc)
- **dim_produtos**: Catálogo (nome, categoria, preço)
- **dim_vendedores**: Vendedores (nome, estado, categoria)
- **fat_pedidos**: Pedidos (data, status, consumidor_id, vendedor_id)
- **fat_pedido_total**: Resumo de pedido (total, desconto, frete, etc)
- **fat_itens_pedidos**: Itens do pedido (produto_id, quantidade, preço)
- **fat_avaliacoes_pedidos**: Avaliações (rating, comentário, pedido_id)

## 🏗️ Arquitetura

```
main.py              ← CLI interativa
src/text2sql/
├── __init__.py
├── agent.py         ← Lógica do agente (PydanticAI + Gemini)
└── db.py            ← Gerenciador do SQLite
```

- **Agent**: Usa ReACT (Reasoning + Acting) com tools
- **Tool**: `run_sql_query()` — executa SQL e retorna dados
- **LLM**: Gemini 2.5 Flash (rápido e eficiente)

## 🔧 Troubleshooting

**Erro: "banco.db not found"**
- Certifique-se que `banco.db` está na raiz do projeto

**Erro: "GOOGLE_API_KEY not set"**
- Verifique o arquivo `.env` existe e tem a chave correta

**Erro: "401 Unauthorized"**
- A chave da API está incorreta ou expirou

## 📝 Notas

- O agente mantém histórico de conversa entre perguntas
- Cada pergunta gera SQLs reais que são exibidas
- Dados brutos e análises são mostrados em tempo real
- Suporta queries complexas com JOINs, GROUP BY, etc

---

## Estrutura de arquivos para codar na Aula

Com o ambiente pronto, o foco da aula vai ser escrever na sequência os 3 arquivos essenciais do projeto:

1. **`src/text2sql/db.py`**: A interface com o SQLite (métodos para listar DDL, schemas e rodar a consulta gerada).
2. **`src/text2sql/agent.py`**: O coração (O agente do PydanticAI, os prompts e os tools).
3. **`main.py`**: O app de linha de comando para rodar interagindo pelo terminal.

## Como Executar ao Final 🚀


```bash
# Rodando o script com o pacote Text2Sql na visibilidade do python:
PYTHONPATH=src uv run python main.py

# Fazendo uma pergunta direta ao vivo (one-shot prompt):
PYTHONPATH=src uv run python main.py "Quais são os 5 artistas com mais álbuns?"
```
