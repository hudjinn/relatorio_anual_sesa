#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataLoader - Carrega e valida dados brutos
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import glob

from .base import ETLBase, DataValidator, FileHandler

class DataLoader(ETLBase):
    """Carregador de dados brutos"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.ga_data = None
        self.content_data = None
        
    def execute(self):
        """Executa o carregamento completo"""
        self.log("Iniciando carregamento de dados...")
        
        # Carrega dados do GA
        self.ga_data = self.load_ga_data()
        if self.ga_data is None:
            return False
            
        # Carrega dados de conteúdo  
        self.content_data = self.load_content_data()
        if self.content_data is None:
            return False
            
        # Detecta ano automaticamente se necessário
        if self.config.ETL_CONFIG['auto_year_detection']:
            detected_year = self.detect_year_from_ga_data()
            if detected_year and detected_year != self.year:
                self.log(f"Ano detectado automaticamente: {detected_year}", "INFO")
                self.year = detected_year
        
        self.log("Carregamento de dados concluído com sucesso", "SUCCESS")
        return True
    
    def load_ga_data(self, file_path: Path = None) -> pd.DataFrame:
        """Carrega dados do Google Analytics"""
        if file_path is None:
            file_path = self.find_ga_file()
            
        if not file_path or not DataValidator.validate_file_exists(file_path):
            return None
            
        self.log(f"Carregando dados GA: {file_path.name}")
        
        # Detecta encoding e pula metadados do cabeçalho
        encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
        df = None
        
        for encoding in encodings:
            try:
                # Primeiro, tenta detectar onde começam os dados reais
                skiprows = self._detect_header_lines(file_path, encoding)
                df = pd.read_csv(file_path, encoding=encoding, skiprows=skiprows)
                self.log(f"Arquivo carregado com encoding: {encoding}, pulando {skiprows} linhas de cabeçalho")
                break
            except UnicodeDecodeError:
                continue
            except Exception as e:
                self.log(f"Tentativa com encoding {encoding} falhou: {e}", "WARNING")
                continue
        
        if df is None:
            self.log("Erro: Não foi possível determinar o encoding do arquivo", "ERROR")
            return None
            
        # Verificação adicional: se o DataFrame está vazio ou mal formado
        if df.empty:
            self.log("Arquivo CSV resultou em DataFrame vazio", "ERROR")
            return None
            
        # Verifica se as colunas parecem corretas
        expected_columns = ['caminho', 'página', 'visualizações', 'usuários']
        columns_found = any(any(expected in col.lower() for expected in expected_columns) 
                           for col in df.columns)
        
        if not columns_found:
            self.log(f"Colunas encontradas: {list(df.columns)}", "WARNING")
            self.log("As colunas podem não estar corretas. Continuando...", "WARNING")
        
        # Validação básica - busca colunas com nomes similares
        required_patterns = ['caminho.*página', 'visualizações']
        found_columns = []
        
        for pattern in required_patterns:
            import re
            matching_cols = [col for col in df.columns if re.search(pattern, col, re.IGNORECASE)]
            if matching_cols:
                found_columns.extend(matching_cols)
            else:
                self.log(f"Aviso: Não encontrada coluna correspondente a '{pattern}'", "WARNING")
        
        if len(found_columns) < 1:
            self.log("Erro: Não foram encontradas colunas obrigatórias", "ERROR")
            return None
        
        # Limpeza básica
        df = self.clean_ga_data(df)
        
        self.log(f"Dados GA carregados: {len(df)} registros", "SUCCESS")
        return df
    
    def load_content_data(self, file_path: Path = None) -> pd.DataFrame:
        """Carrega dados de conteúdo (metadados)"""
        if file_path is None:
            file_path = self.find_content_file()
            
        if not file_path:
            self.log("Arquivo de conteúdo não encontrado - continuando sem metadados", "WARNING")
            return pd.DataFrame()
            
        if not DataValidator.validate_file_exists(file_path):
            return pd.DataFrame()
            
        self.log(f"Carregando dados de conteúdo: {file_path.name}")
        
        # Carrega com diferentes encodings
        encodings = ['utf-8', 'latin1', 'cp1252']
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                self.log(f"Conteúdo carregado com encoding: {encoding}")
                break
            except UnicodeDecodeError:
                continue
        else:
            self.log("Erro no encoding do arquivo de conteúdo", "ERROR")
            return pd.DataFrame()
        
        # Limpeza básica
        df = self.clean_content_data(df)
        
        self.log(f"Dados de conteúdo carregados: {len(df)} registros", "SUCCESS")
        return df
    
    def find_ga_file(self) -> Path:
        """Encontra arquivo do Google Analytics"""
        # Busca primeiro em data/raw, depois na pasta raiz como fallback
        search_dirs = [self.config.RAW_DATA_DIR, self.config.BASE_DIR / "Dados Brutos"]
        
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
                
            pattern = self.config.DATA_FILES['ga_pattern']
            files = FileHandler.find_files_by_pattern(search_dir, pattern)
            
            if files:
                most_recent = FileHandler.get_most_recent_file(files)
                self.log(f"Arquivo GA encontrado: {most_recent}")
                return most_recent
        
        self.log("Arquivo do Google Analytics não encontrado", "ERROR")
        return None
    
    def find_content_file(self) -> Path:
        """Encontra arquivo de conteúdo/metadados"""
        search_dirs = [self.config.RAW_DATA_DIR, self.config.BASE_DIR / "Dados Brutos"]
        
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
                
            pattern = self.config.DATA_FILES['content_pattern']
            files = FileHandler.find_files_by_pattern(search_dir, pattern)
            
            if files:
                most_recent = FileHandler.get_most_recent_file(files)
                self.log(f"Arquivo de conteúdo encontrado: {most_recent}")
                return most_recent
        
        return None
    
    def detect_year_from_ga_data(self) -> int:
        """Detecta o ano a partir dos dados do GA (linhas 8-9)"""
        if self.ga_data is None or len(self.ga_data) < 10:
            return None
        
        # Procura por anos nas primeiras linhas dos dados
        for i in range(min(10, len(self.ga_data))):
            for col in self.ga_data.columns:
                try:
                    value = str(self.ga_data.iloc[i][col])
                    # Procura padrões de ano (2024, 2025, etc.)
                    import re
                    year_match = re.search(r'(20\d{2})', value)
                    if year_match:
                        year = int(year_match.group(1))
                        if 2020 <= year <= 2030:  # Validação de range
                            return year
                except:
                    continue
        
        return None
    
    def clean_ga_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpeza básica dos dados GA"""
        # Remove linhas vazias ou inválidas
        df = df.dropna(subset=['Caminho da página e classe da tela'])
        
        # Remove registros que não são URLs válidas
        df = df[df['Caminho da página e classe da tela'].str.startswith('/')]
        
        # Converte colunas numéricas
        numeric_columns = ['Visualizações', 'Usuários', 'Eventos']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        return df
    
    def clean_content_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpeza básica dos dados de conteúdo"""
        # Remove linhas completamente vazias
        df = df.dropna(how='all')
        
        # Padroniza nomes de colunas se existirem
        if 'URL' in df.columns:
            df['url'] = df['URL']
        if 'Título' in df.columns:
            df['titulo'] = df['Título']
        if 'Reporter' in df.columns:
            df['reporter'] = df['Reporter']
            
        return df
    
    def get_data_summary(self) -> dict:
        """Retorna resumo dos dados carregados"""
        summary = {
            'year': self.year,
            'ga_records': len(self.ga_data) if self.ga_data is not None else 0,
            'content_records': len(self.content_data) if self.content_data is not None else 0,
            'has_ga_data': self.ga_data is not None,
            'has_content_data': self.content_data is not None and not self.content_data.empty
        }
        return summary
    
    def _detect_header_lines(self, file_path: Path, encoding: str = 'utf-8') -> int:
        """Detecta quantas linhas de cabeçalho/metadados pular no CSV"""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                lines = f.readlines()
            
            # Procura pela linha que contém os nomes das colunas
            # Normalmente contém "Caminho da página" ou "Visualizações"
            column_indicators = ['caminho da página', 'visualizações', 'usuários', 'path', 'page']
            
            for i, line in enumerate(lines):
                line_lower = line.lower()
                # Se a linha contém indicadores de coluna e tem vírgulas, provavelmente é o header
                if any(indicator in line_lower for indicator in column_indicators) and ',' in line:
                    self.log(f"Header detectado na linha {i+1}: {line.strip()[:100]}...", "INFO")
                    return i
            
            # Se não encontrou, assume que não há metadados
            return 0
            
        except Exception as e:
            self.log(f"Erro ao detectar linhas de cabeçalho: {e}", "WARNING")
            return 0