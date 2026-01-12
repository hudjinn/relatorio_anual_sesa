#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configurações do Sistema de Análise SESA
Centraliza todas as configurações, paths e constantes do sistema
"""

import os
from pathlib import Path
from datetime import datetime

class SESAConfig:
    """Configurações centralizadas do sistema SESA"""
    
    # === PATHS DO PROJETO ===
    BASE_DIR = Path(__file__).parent.parent
    SRC_DIR = BASE_DIR / "src"
    CONFIG_DIR = BASE_DIR / "config"
    DATA_DIR = BASE_DIR / "data"
    OUTPUT_DIR = BASE_DIR / "output"
    TEMPLATES_DIR = BASE_DIR / "templates"
    
    # Sub-diretórios de dados
    RAW_DATA_DIR = DATA_DIR / "raw"
    PROCESSED_DATA_DIR = DATA_DIR / "processed"
    
    # === CONFIGURAÇÕES DE RELATÓRIOS ===
    CURRENT_YEAR = datetime.now().year
    ORGANIZATION_NAME = "Secretaria da Saúde do Ceará"
    ORGANIZATION_ACRONYM = "SESA"
    
    # === CORES E DESIGN (IDENTIDADE VISUAL GOVERNO) ===
    GOVERNMENT_COLORS = {
        'verde_primario': '#00b894',
        'verde_secundario': '#27ae60', 
        'laranja': '#fd7900',
        'verde_claro': '#d1f2eb',
        'cinza': '#485564',
        'branco': '#ffffff',
        'azul_governo': '#1e3a8a',
        'azul_claro': '#3b82f6'
    }
    
    # Paleta para gráficos
    CHART_PALETTE = [
        GOVERNMENT_COLORS['verde_primario'],
        GOVERNMENT_COLORS['laranja'], 
        GOVERNMENT_COLORS['verde_secundario'],
        '#4fc3d7',
        '#f4b942',
        '#e74c3c',
        '#9b59b6',
        '#34495e',
        '#16a085',
        '#f39c12'
    ]
    
    # === CONFIGURAÇÕES DE ETL ===
    ETL_CONFIG = {
        'similarity_threshold': 0.8,
        'top_content_limit': 20,
        'scraping_timeout': 30,
        'duplicate_removal': True,
        'auto_year_detection': True
    }
    
    # === CONFIGURAÇÕES DE WEB SCRAPING ===
    SCRAPING_CONFIG = {
        'base_url': 'https://www.saude.ce.gov.br',
        'title_selectors': ['.entry-title', '.post-title', 'h1', 'h2', 'title'],
        'timeout': 30,
        'retries': 3,
        'delay_between_requests': 1,
        'user_agent': 'SESA Analytics Bot 1.0'
    }
    
    # === ARQUIVOS DE DADOS (NOMES PADRÃO) ===
    DATA_FILES = {
        'ga_pattern': '*Páginas_e_telas*.csv',
        'content_pattern': '*CONTEÚDO*.csv',
        'processed_data': 'dados_processados.csv',
        'statistics': 'estatisticas_gerais.csv',
        'ranking_views': 'ranking_mais_vistas.csv',
        'ranking_events': 'ranking_mais_eventos.csv',
        'ranking_engagement': 'ranking_mais_engajamento.csv',
        'analysis_month': 'analise_por_mes.csv',
        'analysis_area': 'analise_por_area.csv',
        'analysis_reporter': 'analise_por_reporter.csv'
    }
    
    # === ARQUIVOS DE SAÍDA ===
    OUTPUT_FILES = {
        'main_portal': 'portal_sesa_{year}.html',
        'report': 'relatorio_ascom_sesa_{year}.html',
        'dashboard': 'dashboard_sesa_{year}.html',
        'presentation': 'apresentacao_relatorio_ascom_sesa_{year}.html',
        'unified_portal': 'portal_unico_sesa_{year}.html'
    }
    
    # === CONFIGURAÇÕES DE GRÁFICOS ===
    CHART_CONFIG = {
        'figure_size': (12, 8),
        'dpi': 300,
        'style': 'seaborn-v0_8-whitegrid',
        'font_family': 'DejaVu Sans',
        'title_size': 16,
        'label_size': 12,
        'legend_size': 10
    }
    
    # === CONFIGURAÇÕES DE WORDCLOUD ===
    WORDCLOUD_CONFIG = {
        'width': 800,
        'height': 400,
        'max_words': 100,
        'background_color': 'white',
        'colormap': 'Greens',
        'relative_scaling': 0.5
    }
    
    # === LOGOS E IMAGENS ===
    ASSETS = {
        'logo_sesa': "https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png",
        'logo_ceara': "https://www.ceara.gov.br/wp-content/uploads/2019/12/logo-governo-ceara-h.png"
    }
    
    # === TEMPLATES HTML ===
    HTML_TEMPLATES = {
        'base_template': 'base.html',
        'report_template': 'relatorio.html',
        'dashboard_template': 'dashboard.html',
        'presentation_template': 'apresentacao.html'
    }
    
    @classmethod
    def get_year_files(cls, year: int) -> dict:
        """Retorna nomes de arquivo formatados para o ano especificado"""
        return {key: value.format(year=year) for key, value in cls.OUTPUT_FILES.items()}
    
    @classmethod
    def get_data_path(cls, filename: str) -> Path:
        """Retorna o caminho completo para um arquivo na pasta de dados"""
        return cls.PROCESSED_DATA_DIR / filename
    
    @classmethod
    def get_output_path(cls, filename: str) -> Path:
        """Retorna o caminho completo para um arquivo na pasta de saída"""
        return cls.OUTPUT_DIR / filename
        
    @classmethod
    def get_raw_data_path(cls, filename: str) -> Path:
        """Retorna o caminho completo para um arquivo na pasta de dados brutos"""
        return cls.RAW_DATA_DIR / filename
    
    @classmethod
    def setup_directories(cls):
        """Cria todos os diretórios necessários se não existirem"""
        dirs_to_create = [
            cls.DATA_DIR,
            cls.RAW_DATA_DIR,
            cls.PROCESSED_DATA_DIR,
            cls.OUTPUT_DIR,
            cls.TEMPLATES_DIR,
            cls.SRC_DIR
        ]
        
        for directory in dirs_to_create:
            directory.mkdir(exist_ok=True)
            
        print(f"✅ Diretórios criados/verificados: {len(dirs_to_create)} pastas")

# Instância global da configuração
config = SESAConfig()

# Para compatibilidade com código legacy
def get_config():
    """Retorna a configuração global"""
    return config