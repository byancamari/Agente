"""Agente Text2SQL usando PydanticAI."""

from dataclasses import dataclass
from datetime import date
import os
from typing import Annotated
from pydantic_ai.models.google import GoogleModel
from annotated_types import MinLen
from openai import api_key
from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry, RunContext

from text2sql.db import DatabaseManager
from dotenv import load_dotenv
import os

load_dotenv()
# ──────────────────────────────────────────────
# 1. Dependências — o que o agente recebe
# ──────────────────────────────────────────────

@dataclass
class Deps:
    """Dependências injetadas no agente via RunContext."""
    db: DatabaseManager


# ──────────────────────────────────────────────
# 2. Output Type — resposta estruturada do LLM
# ──────────────────────────────────────────────

class AnalystResult(BaseModel):
    """Resultado gerado pelo agente: conclusão textual baseada nos dados observados."""
    conclusion: Annotated[str, MinLen(10)] = Field(
        ..., description="Conclusão textual e explicativa gerada a partir da análise dos dados retornados, respondendo efetivamente a pergunta do usuário."
    )


# ──────────────────────────────────────────────
# 3. Definição do Agente
# ──────────────────────────────────────────────
model = GoogleModel("gemini-2.5-flash")

agent = Agent(
    model=model,
    output_type=AnalystResult,
    deps_type=Deps,
    retries=2,
)
# ──────────────────────────────────────────────
# 4. System Prompt dinâmico
# ──────────────────────────────────────────────

@agent.system_prompt
async def system_prompt(ctx: RunContext[Deps]) -> str:
    schema = ctx.deps.db.get_full_schema()
    return f"""\
Você é um especialista em análise de dados de e-commerce com expertise em SQL e SQLite.
Sua missão é responder perguntas de negócio extraindo e analisando dados reais do banco.

📊 DADOS DISPONÍVEIS:
O sistema contém 7 tabelas com informações sobre:
- Consumidores (dim_consumidores)
- Produtos (dim_produtos)
- Vendedores (dim_vendedores)
- Pedidos/Vendas (fat_pedidos, fat_itens_pedidos, fat_pedido_total)
- Avaliações (fat_avaliacoes_pedidos)

⚡ REGRAS OBRIGATÓRIAS:
1. Comece analisando qual(is) tabela(s) precisam ser consultadas.
2. Escreva uma query SELECT otimizada baseada no schema.
3. SEMPRE execute a query usando a ferramenta 'run_sql_query' — NUNCA suponha os resultados.
4. Analise os dados retornados com precisão matemática e lógica de negócio.
5. Formule conclusões claras e profissionais baseadas APENAS nos dados observados.
6. Use LIMIT para queries exploratórias; remova para análises completas quando apropriado.
7. Se a query retornar muitos resultados, agregue os dados (SUM, AVG, COUNT, etc).

💡 EXEMPLOS DE PERGUNTAS ESPERADAS:
- Top 10 produtos mais vendidos
- Receita total por categoria
- % de pedidos entregues no prazo por estado
- Média de avaliação por vendedor
- Estados com maior volume de pedidos
- Produtos mais vendidos por região

Schema do banco:
{schema}

Data de hoje: {date.today()}
"""


# ──────────────────────────────────────────────
# 5. Tools — funções que o LLM pode chamar
# ──────────────────────────────────────────────

@agent.tool
async def run_sql_query(ctx: RunContext[Deps], sql: str) -> str:
    """
    Executa uma query no banco de dados SQLite e retorna as linhas de dados em texto puro.
    Você DEVE usar esta ferramenta antes de gerar qualquer conclusão relacionada aos dados.
    """
    if not sql.strip().upper().startswith("SELECT"):
        raise ModelRetry("Por segurança, use apenas queries de leitura (SELECT).")
        
    try:
        rows = ctx.deps.db.run_query(sql)
        if not rows:
            return "A query retornou 0 linhas. Tente flexibilizar os filtros ou verificar as colunas disponíveis."
            
        # Limite de segurança para que o modelo não leia massivamente a tabela toda sem LIMIT
        import json
        if len(rows) > 30:
            preview = rows[:30]
            return f"Mostrando os primeiros 30 resultados de {len(rows)} linhas totais: {json.dumps(preview, default=str)}\n[... e mais {len(rows) - 30} ignorados. Use LIMIT se precisar.]"
            
        return json.dumps(rows, default=str)
    except Exception as e:
        raise ModelRetry(f"Sua query falhou no SQLite: {str(e)}. Altere sua query baseada no schema correto e tente denovo.")


@agent.tool
async def list_tables(ctx: RunContext[Deps]) -> str:
    """Lista todas as tabelas disponíveis no banco de dados."""
    tables = ctx.deps.db.list_tables()
    return ", ".join(tables)


@agent.tool
async def describe_table(ctx: RunContext[Deps], table_name: str) -> str:
    """Retorna o DDL (CREATE TABLE) de uma tabela específica."""
    return ctx.deps.db.describe_table(table_name)

