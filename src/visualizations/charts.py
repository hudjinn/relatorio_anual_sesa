#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Visualizações para SESA Analytics
Centraliza toda criação de gráficos e visualizações
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from wordcloud import WordCloud
import base64
from io import BytesIO
import re
from datetime import datetime
import sys
from pathlib import Path

# Adiciona configuração
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import config

class SESAVisualizations:
    """Gerador centralizado de visualizações"""
    
    def __init__(self):
        self.config = config
        self.setup_style()
        
    def setup_style(self):
        """Configura estilo padrão dos gráficos"""
        # Configura matplotlib
        plt.style.use('seaborn-v0_8-whitegrid')
        plt.rcParams['font.family'] = self.config.CHART_CONFIG['font_family']
        plt.rcParams['font.size'] = self.config.CHART_CONFIG['label_size']
        plt.rcParams['figure.facecolor'] = 'white'
        plt.rcParams['axes.facecolor'] = 'white'
        
        # Configura seaborn 
        sns.set_palette(self.config.CHART_PALETTE)
        
    def create_top_pages_chart(self, df: pd.DataFrame, title: str = "Top 10 Páginas Mais Visitadas", 
                              limit: int = 10) -> str:
        """Cria gráfico de barras das páginas mais visitadas"""
        
        # Prepara dados
        top_data = df.nlargest(limit, 'views').copy()
        
        # Trunca títulos longos
        top_data['titulo_short'] = top_data['titulo_final'].apply(
            lambda x: x[:50] + '...' if len(x) > 50 else x
        )
        
        # Cria figura
        fig, ax = plt.subplots(figsize=self.config.CHART_CONFIG['figure_size'])
        
        # Gráfico de barras horizontal
        bars = ax.barh(range(len(top_data)), top_data['views'], 
                      color=self.config.GOVERNMENT_COLORS['verde_primario'], alpha=0.8)
        
        # Personaliza eixos
        ax.set_yticks(range(len(top_data)))
        ax.set_yticklabels(top_data['titulo_short'], fontsize=10)
        ax.set_xlabel('Visualizações', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # Adiciona valores nas barras
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + max(top_data['views']) * 0.01, bar.get_y() + bar.get_height()/2,
                   f'{int(width):,}', ha='left', va='center', fontweight='bold')
        
        # Ajusta layout
        plt.tight_layout()
        plt.gca().invert_yaxis()  # Inverte para mostrar maior no topo
        
        return self._fig_to_base64(fig)
    
    def create_area_distribution_chart(self, df: pd.DataFrame, title: str = "Distribuição por Área") -> str:
        """Cria gráfico de pizza da distribuição por área"""
        
        if 'area' not in df.columns:
            return self._create_no_data_chart("Dados de área não disponíveis")
        
        # Agrupa por área
        area_data = df.groupby('area')['views'].sum().sort_values(ascending=False)
        
        # Cria figura
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Gráfico de pizza
        wedges, texts, autotexts = ax.pie(area_data.values, labels=area_data.index, 
                                         autopct='%1.1f%%', startangle=90,
                                         colors=self.config.CHART_PALETTE[:len(area_data)])
        
        # Personaliza textos
        for text in texts:
            text.set_fontsize(11)
        for autotext in autotexts:
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')
            autotext.set_color('white')
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        return self._fig_to_base64(fig)
    
    def create_engagement_chart(self, df: pd.DataFrame, title: str = "Taxa de Engajamento") -> str:
        """Cria gráfico de dispersão para taxa de engajamento"""
        
        if 'engagement_rate' not in df.columns:
            return self._create_no_data_chart("Dados de engajamento não disponíveis")
        
        # Filtra páginas com visualizações suficientes
        df_filtered = df[df['views'] >= 100].copy()
        
        if df_filtered.empty:
            return self._create_no_data_chart("Dados insuficientes para análise de engajamento")
        
        # Cria figura
        fig, ax = plt.subplots(figsize=self.config.CHART_CONFIG['figure_size'])
        
        # Gráfico de dispersão
        scatter = ax.scatter(df_filtered['views'], df_filtered['engagement_rate'], 
                           c=df_filtered['events'], cmap='Greens', alpha=0.7, s=60)
        
        # Personaliza
        ax.set_xlabel('Visualizações', fontsize=12, fontweight='bold')
        ax.set_ylabel('Taxa de Engajamento', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # Adiciona colorbar
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('Eventos', fontweight='bold')
        
        # Linha de tendência
        z = np.polyfit(df_filtered['views'], df_filtered['engagement_rate'], 1)
        p = np.poly1d(z)
        ax.plot(df_filtered['views'], p(df_filtered['views']), "r--", alpha=0.8, linewidth=2)
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_monthly_trend_chart(self, df: pd.DataFrame, title: str = "Tendência Mensal") -> str:
        """Cria gráfico de linha para tendências mensais"""
        
        if 'mes' not in df.columns and 'total_views' not in df.columns:
            return self._create_no_data_chart("Dados temporais não disponíveis")
        
        # Cria figura
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Gráfico de linha
        ax.plot(df['mes'], df['total_views'], marker='o', linewidth=3, 
               markersize=8, color=self.config.GOVERNMENT_COLORS['verde_primario'])
        
        # Área sob a curva
        ax.fill_between(df['mes'], df['total_views'], alpha=0.3, 
                       color=self.config.GOVERNMENT_COLORS['verde_claro'])
        
        # Personaliza
        ax.set_xlabel('Mês', fontsize=12, fontweight='bold')
        ax.set_ylabel('Visualizações', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # Rotaciona labels do eixo x
        plt.xticks(rotation=45, ha='right')
        
        # Adiciona valores nos pontos
        for i, (mes, views) in enumerate(zip(df['mes'], df['total_views'])):
            ax.annotate(f'{int(views):,}', (i, views), textcoords="offset points", 
                       xytext=(0,10), ha='center', fontweight='bold', fontsize=9)
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_wordcloud(self, df: pd.DataFrame, title_column: str = 'titulo_final') -> str:
        """Cria wordcloud dos títulos das páginas"""
        
        if title_column not in df.columns:
            return self._create_no_data_chart("Títulos não disponíveis para wordcloud")
        
        # Prepara texto
        titles = df[title_column].dropna()
        if titles.empty:
            return self._create_no_data_chart("Títulos vazios")
        
        # Limpa e concatena títulos
        text = ' '.join(self._clean_text_for_wordcloud(title) for title in titles)
        
        # Cria wordcloud
        wordcloud = WordCloud(
            width=self.config.WORDCLOUD_CONFIG['width'],
            height=self.config.WORDCLOUD_CONFIG['height'],
            max_words=self.config.WORDCLOUD_CONFIG['max_words'],
            background_color=self.config.WORDCLOUD_CONFIG['background_color'],
            colormap=self.config.WORDCLOUD_CONFIG['colormap'],
            relative_scaling=self.config.WORDCLOUD_CONFIG['relative_scaling']
        ).generate(text)
        
        # Cria figura
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('Palavras Mais Frequentes nos Títulos', 
                    fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_performance_distribution_chart(self, df: pd.DataFrame) -> str:
        """Cria gráfico de distribuição de performance"""
        
        if 'performance_category' not in df.columns:
            return self._create_no_data_chart("Dados de performance não disponíveis")
        
        # Conta categorias
        perf_counts = df['performance_category'].value_counts()
        
        # Cria figura
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Gráfico de barras
        bars = ax.bar(perf_counts.index, perf_counts.values, 
                     color=self.config.CHART_PALETTE[:len(perf_counts)], alpha=0.8)
        
        # Personaliza
        ax.set_xlabel('Categoria de Performance', fontsize=12, fontweight='bold')
        ax.set_ylabel('Quantidade de Páginas', fontsize=12, fontweight='bold')
        ax.set_title('Distribuição de Performance das Páginas', 
                    fontsize=16, fontweight='bold', pad=20)
        
        # Adiciona valores nas barras
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(perf_counts.values) * 0.01,
                   f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_comparison_chart(self, data: dict, title: str = "Comparação de Métricas") -> str:
        """Cria gráfico de barras comparativo"""
        
        # Cria figura
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Dados
        labels = list(data.keys())
        values = list(data.values())
        
        # Gráfico de barras
        bars = ax.bar(labels, values, color=self.config.CHART_PALETTE[:len(labels)], alpha=0.8)
        
        # Personaliza
        ax.set_ylabel('Valores', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # Adiciona valores nas barras
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(values) * 0.01,
                   f'{int(height):,}', ha='center', va='bottom', fontweight='bold')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig) -> str:
        """Converte figura matplotlib para string base64"""
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=self.config.CHART_CONFIG['dpi'], 
                   bbox_inches='tight', facecolor='white', edgecolor='none')
        buffer.seek(0)
        
        img_str = base64.b64encode(buffer.read()).decode()
        plt.close(fig)  # Libera memória
        
        return f"data:image/png;base64,{img_str}"
    
    def _create_no_data_chart(self, message: str) -> str:
        """Cria gráfico indicando ausência de dados"""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        ax.text(0.5, 0.5, message, ha='center', va='center', 
               fontsize=14, fontweight='bold', 
               bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.7))
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        return self._fig_to_base64(fig)
    
    def _clean_text_for_wordcloud(self, text: str) -> str:
        """Limpa texto para wordcloud"""
        if pd.isna(text):
            return ""
        
        # Remove pontuação e caracteres especiais
        text = re.sub(r'[^\w\s]', ' ', str(text))
        
        # Remove palavras muito comuns
        stop_words = {'de', 'da', 'do', 'para', 'com', 'em', 'no', 'na', 'e', 'a', 'o', 
                     'que', 'por', 'se', 'como', 'mais', 'uma', 'um', 'sobre', 'saude',
                     'ceara', 'sesa', 'secretaria', 'governo', 'estado'}
        
        words = [word for word in text.lower().split() 
                if len(word) > 2 and word not in stop_words]
        
        return ' '.join(words)