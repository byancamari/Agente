"""Agente Text2SQL para análise de e-commerce."""

from text2sql.agent import agent, Deps, AnalystResult
from text2sql.db import DatabaseManager

__all__ = ["agent", "Deps", "AnalystResult", "DatabaseManager"]