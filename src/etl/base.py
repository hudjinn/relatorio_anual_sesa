#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base classes para o sistema ETL da SESA
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
import sys
import os

# Adiciona o diretório de configuração ao path
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import config

class ETLBase(ABC):
    """Classe base para componentes ETL"""
    
    def __init__(self, year: int = None):
        self.year = year or config.CURRENT_YEAR
        self.config = config
        self.logger_name = self.__class__.__name__
        
    def log(self, message: str, level: str = "INFO"):
        """Log padronizado"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        levels = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
        icon = levels.get(level, "ℹ️")
        print(f"[{timestamp}] {icon} [{self.logger_name}] {message}")
    
    @abstractmethod
    def execute(self):
        """Método principal a ser implementado pelas subclasses"""
        pass

class DataValidator:
    """Utilitários para validação de dados"""
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame, required_columns: list) -> bool:
        """Valida se o DataFrame possui as colunas obrigatórias"""
        if df.empty:
            return False
        
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            print(f"❌ Colunas obrigatórias faltando: {missing_columns}")
            return False
        
        return True
    
    @staticmethod
    def validate_file_exists(file_path: Path) -> bool:
        """Verifica se o arquivo existe"""
        if not file_path.exists():
            print(f"❌ Arquivo não encontrado: {file_path}")
            return False
        return True

class FileHandler:
    """Utilitários para manipulação de arquivos"""
    
    @staticmethod
    def find_files_by_pattern(directory: Path, pattern: str) -> list:
        """Encontra arquivos que correspondam ao padrão"""
        return list(directory.glob(pattern))
    
    @staticmethod
    def get_most_recent_file(files: list) -> Path:
        """Retorna o arquivo mais recente da lista"""
        if not files:
            return None
        return max(files, key=lambda x: x.stat().st_mtime)
    
    @staticmethod
    def safe_read_csv(file_path: Path, **kwargs) -> pd.DataFrame:
        """Lê CSV com tratamento de erro"""
        try:
            return pd.read_csv(file_path, **kwargs)
        except Exception as e:
            print(f"❌ Erro ao ler {file_path}: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def safe_write_csv(df: pd.DataFrame, file_path: Path, **kwargs) -> bool:
        """Escreve CSV com tratamento de erro"""
        try:
            # Garante que o diretório existe
            file_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(file_path, index=False, **kwargs)
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar {file_path}: {e}")
            return False