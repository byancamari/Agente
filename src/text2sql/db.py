"""Gerenciador de conexão e execução de queries no SQLite."""

import sqlite3
import re
from pathlib import Path

class DatabaseManager:
    def __init__(self, db_path: Path | str):
        """Inicializa a conexão com o banco de dados SQLite."""
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        # Permite acessar os resultados das colunas pelo nome (como um dicionário)
        self.conn.row_factory = sqlite3.Row 

    def run_query(self, query: str) -> list[dict]:
        """Executa a query e retorna os resultados como uma lista de dicionários."""
        # GUARDRAIL: Impede qualquer operação que não seja de leitura
        forbidden_keywords = r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|GRANT|REVOKE)\b"
        if re.search(forbidden_keywords, query, re.IGNORECASE):
            raise ValueError("Operação bloqueada pelo guardrail: Apenas consultas de leitura (SELECT) são permitidas.")
        
        cursor = self.conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_full_schema(self) -> str:
        """Retorna o DDL (CREATE TABLE) de todas as tabelas do banco."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL;")
        schemas = cursor.fetchall()
        return "\n\n".join([row["sql"] for row in schemas])

    def list_tables(self) -> list[str]:
        """Lista os nomes de todas as tabelas disponíveis no banco."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        return [row["name"] for row in tables]

    def describe_table(self, table_name: str) -> str:
        """Retorna o DDL de uma tabela específica."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?;", (table_name,))
        result = cursor.fetchone()
        if result and result["sql"]:
            return result["sql"]
        return f"Tabela '{table_name}' não encontrada."

    def close(self):
        """Fecha a conexão com o banco de dados."""
        if self.conn:
            self.conn.close()