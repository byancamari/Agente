"""CLI interativo do agente Text2SQL — modo ReACT com histórico."""

import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai.messages import FunctionToolCallEvent, FunctionToolResultEvent

# Carrega variáveis de ambiente (.env) ANTES de importar o agent
load_dotenv()

from text2sql.agent import Deps, agent  
from text2sql.db import DatabaseManager  

DB_PATH = Path(__file__).parent / "banco.db"


def _fmt_args(args: str | dict) -> str:
    """Formata os argumentos da tool de forma legível."""
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            return args
    return json.dumps(args, ensure_ascii=False, indent=4)


async def run_agent(
    question: str,
    db: DatabaseManager,
    message_history: list,
) -> list:
    """
    Executa o agente mostrando cada passo ReACT em tempo real.
    Retorna as novas mensagens para acumular no histórico.
    """
    deps = Deps(db=db)
    step = 0
    executed_sqls: list[str] = []  # SQLs reais capturados dos eventos

    print("\n" + "─" * 60)
    print(f"  Analisando: {question}")
    print("─" * 60)

    try:
        async with agent.iter(question, deps=deps, message_history=message_history) as run:
            async for node in run:
                # Nó onde as tools são chamadas — é aqui que o streaming de eventos acontece
                if agent.is_call_tools_node(node):
                    async with node.stream(run.ctx) as tool_stream:
                        async for event in tool_stream:

                            if isinstance(event, FunctionToolCallEvent):
                                step += 1
                                args_str = _fmt_args(event.part.args)
                                print(f"\n  [Passo {step}] Chamando: {event.part.tool_name}")
                                print(f"     Args:\n{_indent(args_str, 9)}")

                                # Captura o SQL real — SÓ quando a tool é run_sql_query
                                if event.part.tool_name == "run_sql_query":
                                    raw = event.part.args
                                    if isinstance(raw, str):
                                        raw = json.loads(raw)
                                    if isinstance(raw, dict) and "sql" in raw:
                                        executed_sqls.append(raw["sql"])

                            elif isinstance(event, FunctionToolResultEvent):
                                content = event.result.content
                                preview = content[:400] + ("  [...]" if len(content) > 400 else "")
                                print(f"  Resultado:\n{_indent(preview, 9)}")

            result = run.result

        output = result.output
        print("\n" + "=" * 60)
        print("  CONCLUSAO DO ANALISTA:")
        print("-" * 60)
        print(output.conclusion)
        if executed_sqls:
            print("-" * 60)
            print("  SQLs executados (na ordem):")
            for i, sql in enumerate(executed_sqls, 1):
                print(f"  [{i}] {sql}")
        print("=" * 60)

        # Acumula mensagens para o próximo turno (memória de conversa)
        return message_history + result.new_messages()

    except Exception as e:
        # Captura erros de API (429, 503, etc.) sem derrubar a sessão
        error_type = type(e).__name__
        print(f"\n  !!! Erro ao processar a pergunta ({error_type}): {e}")
        print("  O histórico da conversa foi preservado. Tente novamente.")
        # Retorna o histórico original sem modificação
        return message_history


def _indent(text: str, spaces: int) -> str:
    pad = " " * spaces
    return "\n".join(pad + line for line in text.splitlines())


async def main() -> None:
    """Ponto de entrada principal."""
    db = DatabaseManager(DB_PATH)

    # Histórico de mensagens acumulado entre turnos do chat
    message_history: list = []

    try:
        # Modo single-shot: passa a pergunta como argumento de linha de comando
        if len(sys.argv) > 1:
            question = " ".join(sys.argv[1:])
            await run_agent(question, db, message_history)
            return

        # Modo interativo: loop de perguntas com memória de conversa
        print("╔══════════════════════════════════════════════════════════╗")
        print("║    Agente Text2SQL — E-Commerce (Gemini 2.5 Flash)       ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print("║  • O agente executa queries SQL e analisa dados reais    ║")
        print("║  • Histórico da conversa mantido entre perguntas         ║")
        print("║  • Digite 'sair' para encerrar                           ║")
        print("╚══════════════════════════════════════════════════════════╝\n")

        while True:
            question = input("\nPergunta: ").strip()
            if question.lower() in ("sair", "exit", "quit", "q"):
                print("Até mais!")
                break
            if not question:
                continue

            try:
                message_history = await run_agent(question, db, message_history)
            except Exception as e:
                print(f"\n  !!!Erro inesperado: {type(e).__name__}: {e}")
                print("  O histórico foi preservado. Continue perguntando.")

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())
