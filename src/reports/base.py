#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base class para geradores de relatórios SESA
"""

from abc import ABC, abstractmethod
import pandas as pd
from datetime import datetime
from pathlib import Path
import sys

# Adiciona configuração
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import config

class ReportBase(ABC):
    """Classe base para todos os geradores de relatórios"""
    
    def __init__(self, year: int = None):
        self.year = year or config.CURRENT_YEAR
        self.config = config
        self.data = {}
        self.output_file = None
        
    def load_data(self):
        """Carrega todos os dados necessários"""
        self.log("Carregando dados para relatório...")
        
        try:
            # Dataset principal
            main_file = self.config.get_data_path(self.config.DATA_FILES['processed_data'])
            if main_file.exists():
                self.data['dataset'] = pd.read_csv(main_file)
            
            # Rankings
            rankings = ['ranking_views', 'ranking_events', 'ranking_engagement']
            for ranking in rankings:
                file_path = self.config.get_data_path(f"{ranking.replace('ranking_', 'ranking_mais_')}.csv")
                if file_path.exists():
                    self.data[ranking] = pd.read_csv(file_path)
            
            # Análises
            analyses = ['analysis_month', 'analysis_area', 'analysis_reporter']
            for analysis in analyses:
                file_path = self.config.get_data_path(f"{analysis.replace('analysis_', 'analise_por_')}.csv")
                if file_path.exists():
                    self.data[analysis] = pd.read_csv(file_path)
            
            # Estatísticas
            stats_file = self.config.get_data_path(self.config.DATA_FILES['statistics'])
            if stats_file.exists():
                stats_df = pd.read_csv(stats_file)
                if not stats_df.empty:
                    self.data['statistics'] = stats_df.iloc[0].to_dict()
            
            self.log("Dados carregados com sucesso")
            return True
            
        except Exception as e:
            self.log(f"Erro ao carregar dados: {e}", "ERROR")
            return False
    
    @abstractmethod
    def generate_content(self) -> str:
        """Gera o conteúdo específico do relatório"""
        pass
    
    @abstractmethod
    def get_output_filename(self) -> str:
        """Retorna o nome do arquivo de saída"""
        pass
    
    def save_report(self, content: str) -> bool:
        """Salva o relatório no arquivo de saída"""
        try:
            output_path = self.config.get_output_path(self.get_output_filename())
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.output_file = output_path
            self.log(f"Relatório salvo: {output_path}")
            return True
            
        except Exception as e:
            self.log(f"Erro ao salvar relatório: {e}", "ERROR")
            return False
    
    def execute(self) -> bool:
        """Executa a geração completa do relatório"""
        self.log(f"Iniciando geração: {self.__class__.__name__}")
        
        # Carrega dados
        if not self.load_data():
            return False
        
        # Gera conteúdo
        try:
            content = self.generate_content()
            if not content:
                self.log("Conteúdo vazio gerado", "ERROR")
                return False
        except Exception as e:
            self.log(f"Erro na geração de conteúdo: {e}", "ERROR")
            return False
        
        # Salva arquivo
        if not self.save_report(content):
            return False
        
        self.log(f"Relatório gerado com sucesso: {self.output_file}", "SUCCESS")
        return True
    
    def log(self, message: str, level: str = "INFO"):
        """Log padronizado"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        levels = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
        icon = levels.get(level, "ℹ️")
        class_name = self.__class__.__name__
        print(f"[{timestamp}] {icon} [{class_name}] {message}")
    
    def get_safe_stat(self, key: str, default=0):
        """Obtém estatística de forma segura"""
        stats = self.data.get('statistics', {})
        return stats.get(key, default)
    
    def format_number(self, number: int) -> str:
        """Formata números com separadores"""
        try:
            return f"{int(number):,}".replace(',', '.')
        except:
            return str(number)
    
    def format_percentage(self, value: float) -> str:
        """Formata percentuais"""
        try:
            return f"{float(value):.1f}%"
        except:
            return "0.0%"