#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from wordcloud import WordCloud
import base64
from io import BytesIO
import re
import unicodedata
from datetime import datetime

# Importa utilitário para injeção
try:
    from utils_injector import remover_loading_e_injetar, gerar_portal_se_necessario
except ImportError:
    print("⚠️ utils_injector não encontrado - funcionando em modo standalone")
    def remover_loading_e_injetar(*args): return False
    def gerar_portal_se_necessario(*args): return False

# Configurações de cores do governo
CORES_GOVERNO = {
    'verde_primario': '#00b894',
    'verde_secundario': '#27ae60', 
    'laranja': '#fd7900',
    'verde_claro': '#d1f2eb',
    'cinza': '#485564',
    'branco': '#ffffff'
}

# Paleta para gráficos
PALETA_CORES = [
    CORES_GOVERNO['verde_primario'],
    CORES_GOVERNO['laranja'], 
    CORES_GOVERNO['verde_secundario'],
    '#4fc3d7',
    '#f4b942',
    '#e74c3c',
    '#9b59b6',
    '#34495e',
    '#16a085',
    '#f39c12'
]

def carregar_dados():
    """Carrega todos os dados processados"""
    print("Carregando dados...")
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    # Carrega dataset principal
    dados_processados = pd.read_csv(f"{base_path}dados_processados.csv")
    
    print(f"Dados carregados: {len(dados_processados)} registros")
    return dados_processados

def tratar_texto(texto):
    """Trata texto para análise - remove acentos, caracteres especiais"""
    if pd.isna(texto) or texto == '' or texto == 'Não informado':
        return ''
    
    # Remove acentos
    texto = str(texto)
    texto_nfd = unicodedata.normalize('NFD', texto)
    sem_acentos = ''.join(char for char in texto_nfd if unicodedata.category(char) != 'Mn')
    
    # Remove caracteres especiais e converte para minúsculas
    texto_limpo = re.sub(r'[^a-zA-Z\s]', ' ', sem_acentos)
    texto_limpo = re.sub(r'\s+', ' ', texto_limpo).strip().lower()
    
    # Remove stopwords comuns
    stopwords = {'de', 'da', 'do', 'dos', 'das', 'em', 'no', 'na', 'nos', 'nas', 'e', 'o', 'a', 'os', 'as', 
                'um', 'uma', 'uns', 'umas', 'para', 'por', 'com', 'se', 'que', 'mais', 'seu', 'sua', 'seus', 
                'suas', 'este', 'esta', 'estes', 'estas', 'esse', 'essa', 'esses', 'essas', 'aquele', 'aquela',
                'muito', 'muita', 'foi', 'ser', 'ter', 'estar', 'fazer', 'disse', 'diz', 'pode', 'vai', 'vem'}
    
    palavras = [palavra for palavra in texto_limpo.split() if len(palavra) > 2 and palavra not in stopwords]
    
    return ' '.join(palavras)

def configurar_matplotlib():
    """Configura matplotlib para gráficos bonitos"""
    plt.style.use('default')
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10
    plt.rcParams['figure.facecolor'] = 'white'

def criar_grafico_barras(dados, titulo, xlabel, ylabel, top_n=10):
    """Cria gráfico de barras horizontal"""
    configurar_matplotlib()
    
    # Pega apenas os primeiros N
    dados_plot = dados.head(top_n)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Cria barras horizontais
    bars = ax.barh(range(len(dados_plot)), dados_plot.iloc[:, 1], 
                   color=PALETA_CORES[:len(dados_plot)])
    
    # Configurações
    ax.set_yticks(range(len(dados_plot)))
    ax.set_yticklabels([str(x)[:50] + '...' if len(str(x)) > 50 else str(x) for x in dados_plot.iloc[:, 0]], 
                       fontsize=10)
    ax.set_xlabel(ylabel, fontweight='bold', color=CORES_GOVERNO['cinza'])
    ax.set_title(titulo, fontsize=16, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
    
    # Adiciona valores nas barras
    for i, (bar, valor) in enumerate(zip(bars, dados_plot.iloc[:, 1])):
        ax.text(valor + max(dados_plot.iloc[:, 1]) * 0.01, i, f'{valor:,.0f}', 
                va='center', fontweight='bold', color=CORES_GOVERNO['cinza'])
    
    # Inverte ordem para maior no topo
    ax.invert_yaxis()
    
    # Remove spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(CORES_GOVERNO['cinza'])
    ax.spines['bottom'].set_color(CORES_GOVERNO['cinza'])
    
    # Grid sutil
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    # Converte para base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{img_base64}"

def criar_nuvem_palavras(texto_completo, titulo):
    """Cria nuvem de palavras"""
    if not texto_completo.strip():
        # Cria imagem vazia se não há dados
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'Dados insuficientes', ha='center', va='center', 
                fontsize=20, color=CORES_GOVERNO['cinza'])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        ax.set_title(titulo, fontsize=16, fontweight='bold', color=CORES_GOVERNO['cinza'])
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return f"data:image/png;base64,{img_base64}"
    
    # Função de cor personalizada
    def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
        cores = [CORES_GOVERNO['verde_primario'], CORES_GOVERNO['laranja'], 
                CORES_GOVERNO['verde_secundario'], '#4fc3d7', '#f4b942']
        return cores[hash(word) % len(cores)]
    
    # Cria wordcloud
    wordcloud = WordCloud(
        width=1000, 
        height=600, 
        background_color='white',
        max_words=50,
        relative_scaling=0.5,
        min_font_size=12,
        font_path=None,
        color_func=color_func
    ).generate(texto_completo)
    
    # Plota
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(titulo, fontsize=16, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
    
    plt.tight_layout()
    
    # Converte para base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{img_base64}"

def gerar_todos_graficos(df):
    """Gera todos os gráficos necessários"""
    print("Gerando gráficos...")
    graficos = {}
    
    # Filtra apenas dados de 2025 vinculados
    df_2025 = df[df['vinculado'] == True].copy()
    
    # 1. Top 10 Pautas mais vistas em 2025 (usando todos os dados para consistência)
    top_pautas = df.nlargest(10, 'visualizacoes')[['titulo', 'visualizacoes']]
    graficos['top_pautas_vistas'] = criar_grafico_barras(
        top_pautas, 
        'Top 10 Pautas Mais Vistas em 2025',
        'Pauta', 'Visualizações', 10
    )
    
    # 2. Top 5 Reporters com mais views
    if len(df_2025) > 0:
        reporters_views = df_2025[df_2025['reporter'] != 'Não informado'].groupby('reporter')['visualizacoes'].sum().sort_values(ascending=False)
        top_reporters_views = pd.DataFrame({'Reporter': reporters_views.index, 'Views': reporters_views.values}).head(5)
        graficos['top_reporters_views'] = criar_grafico_barras(
            top_reporters_views,
            'Top 5 Reporters com Mais Views em 2025',
            'Reporter', 'Visualizações', 5
        )
        
        # 3. Top 5 Reporters com mais pautas
        reporters_pautas = df_2025[df_2025['reporter'] != 'Não informado'].groupby('reporter').size().sort_values(ascending=False)
        top_reporters_pautas = pd.DataFrame({'Reporter': reporters_pautas.index, 'Pautas': reporters_pautas.values}).head(5)
        graficos['top_reporters_pautas'] = criar_grafico_barras(
            top_reporters_pautas,
            'Top 5 Reporters com Mais Pautas em 2025',
            'Reporter', 'Número de Pautas', 5
        )
        
        # 4. Top 5 Areas com mais views
        areas_views = df_2025[df_2025['area'] != 'Não informado'].groupby('area')['visualizacoes'].sum().sort_values(ascending=False)
        top_areas_views = pd.DataFrame({'Área': areas_views.index, 'Views': areas_views.values}).head(5)
        graficos['top_areas_views'] = criar_grafico_barras(
            top_areas_views,
            'Top 5 Áreas com Mais Views em 2025',
            'Área', 'Visualizações', 5
        )
        
        # 5. Top 5 Areas com mais pautas
        areas_pautas = df_2025[df_2025['area'] != 'Não informado'].groupby('area').size().sort_values(ascending=False)
        top_areas_pautas = pd.DataFrame({'Área': areas_pautas.index, 'Pautas': areas_pautas.values}).head(5)
        graficos['top_areas_pautas'] = criar_grafico_barras(
            top_areas_pautas,
            'Top 5 Áreas com Mais Pautas em 2025',
            'Área', 'Número de Pautas', 5
        )
        
        # 6. Top 5 Temas com mais views
        df_temas = df_2025[df_2025['tema'] != 'Não informado'].copy()
        if len(df_temas) > 0:
            temas_views = df_temas.groupby('tema')['visualizacoes'].sum().sort_values(ascending=False)
            top_temas_views = pd.DataFrame({'Tema': temas_views.index, 'Views': temas_views.values}).head(5)
            graficos['top_temas_views'] = criar_grafico_barras(
                top_temas_views,
                'Top 5 Temas com Mais Views em 2025',
                'Tema', 'Visualizações', 5
            )
            
            # 7. Nuvem de palavras dos temas
            todos_temas = ' '.join(df_temas['tema'].values)
            temas_tratados = tratar_texto(todos_temas)
            graficos['wordcloud_temas'] = criar_nuvem_palavras(
                temas_tratados,
                'Nuvem de Palavras - Temas Mais Vistos em 2025'
            )
    
    print(f"Gráficos gerados: {len(graficos)}")
    return graficos

def gerar_html_dashboard(graficos):
    """Gera HTML do dashboard"""
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard SESA 2025</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Kanit', sans-serif;
                background: linear-gradient(135deg, {CORES_GOVERNO['verde_claro']} 0%, #f8fafc 100%);
                color: {CORES_GOVERNO['cinza']};
                min-height: 100vh;
            }}
            
            .header {{
                background: linear-gradient(135deg, {CORES_GOVERNO['verde_primario']} 0%, {CORES_GOVERNO['verde_secundario']} 100%);
                color: white;
                padding: 2rem;
                text-align: center;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            
            .header h1 {{
                font-size: 2.5rem;
                font-weight: 600;
                margin-bottom: 0.5rem;
            }}
            
            .header p {{
                font-size: 1.1rem;
                opacity: 0.9;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                padding: 2rem;
                display: grid;
                grid-template-columns: 300px 1fr;
                gap: 2rem;
            }}
            
            .sidebar {{
                background: white;
                border-radius: 12px;
                padding: 1.5rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                height: fit-content;
                position: sticky;
                top: 2rem;
            }}
            
            .sidebar h3 {{
                color: {CORES_GOVERNO['cinza']};
                margin-bottom: 1rem;
                font-size: 1.2rem;
                border-bottom: 2px solid {CORES_GOVERNO['laranja']};
                padding-bottom: 0.5rem;
            }}
            
            .menu-item {{
                display: block;
                padding: 0.75rem 1rem;
                margin: 0.25rem 0;
                background: #f8fafc;
                color: {CORES_GOVERNO['cinza']};
                text-decoration: none;
                border-radius: 8px;
                transition: all 0.2s ease;
                cursor: pointer;
                border: 1px solid transparent;
            }}
            
            .menu-item:hover {{
                background: {CORES_GOVERNO['verde_claro']};
                color: {CORES_GOVERNO['verde_primario']};
                border-color: {CORES_GOVERNO['verde_primario']};
                transform: translateX(5px);
            }}
            
            .menu-item.active {{
                background: {CORES_GOVERNO['verde_primario']};
                color: white;
            }}
            
            .content {{
                background: white;
                border-radius: 12px;
                padding: 2rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                min-height: 600px;
            }}
            
            .chart-container {{
                display: none;
                text-align: center;
            }}
            
            .chart-container.active {{
                display: block;
                animation: fadeIn 0.3s ease-in-out;
            }}
            
            .chart-container img {{
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            
            .welcome {{
                text-align: center;
                padding: 4rem 2rem;
                color: {CORES_GOVERNO['cinza']};
            }}
            
            .welcome h2 {{
                font-size: 2rem;
                margin-bottom: 1rem;
                color: {CORES_GOVERNO['verde_primario']};
            }}
            
            .welcome p {{
                font-size: 1.1rem;
                opacity: 0.8;
                max-width: 600px;
                margin: 0 auto;
            }}
            
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            
            @media (max-width: 768px) {{
                .container {{
                    grid-template-columns: 1fr;
                    gap: 1rem;
                    padding: 1rem;
                }}
                
                .sidebar {{
                    position: relative;
                }}
                
                .header h1 {{
                    font-size: 2rem;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Dashboard SESA 2025</h1>
            <p>Análise de Performance e Engajamento • Secretaria da Saúde do Ceará</p>
        </div>
        
        <div class="container">
            <div class="sidebar">
                <h3>Gráficos Disponíveis</h3>
                <a class="menu-item" onclick="showChart('welcome')">Início</a>
                <a class="menu-item" onclick="showChart('top_pautas_vistas')">Top 10 Pautas Mais Vistas</a>
                <a class="menu-item" onclick="showChart('top_reporters_views')">Top 5 Reporters - Views</a>
                <a class="menu-item" onclick="showChart('top_reporters_pautas')">Top 5 Reporters - Pautas</a>
                <a class="menu-item" onclick="showChart('top_areas_views')">Top 5 Áreas - Views</a>
                <a class="menu-item" onclick="showChart('top_areas_pautas')">Top 5 Áreas - Pautas</a>
                <a class="menu-item" onclick="showChart('top_temas_views')">Top 5 Temas - Views</a>
                <a class="menu-item" onclick="showChart('wordcloud_temas')">Nuvem de Palavras - Temas</a>
            </div>
            
            <div class="content">
                <div id="welcome" class="chart-container active">
                    <div class="welcome">
                        <h2>Bem-vindo ao Dashboard SESA 2025</h2>
                        <p>Explore os dados de performance e engajamento da Secretaria da Saúde do Ceará. 
                        Use o menu lateral para navegar entre os diferentes gráficos e análises disponíveis.</p>
                        <br>
                        <p><strong>Dados analisados:</strong> Performance completa de 2025 com base no Google Analytics e arquivo de conteúdo.</p>
                    </div>
                </div>
    """
    
    # Adiciona cada gráfico
    for chart_id, chart_data in graficos.items():
        html += f"""
                <div id="{chart_id}" class="chart-container">
                    <img src="{chart_data}" alt="Gráfico {chart_id}">
                </div>
        """
    
    html += f"""
            </div>
        </div>
        
        <script>
            function showChart(chartId) {{
                // Remove active de todos
                document.querySelectorAll('.chart-container').forEach(chart => {{
                    chart.classList.remove('active');
                }});
                document.querySelectorAll('.menu-item').forEach(item => {{
                    item.classList.remove('active');
                }});
                
                // Ativa o selecionado
                document.getElementById(chartId).classList.add('active');
                event.target.classList.add('active');
            }}
            
            // Ativa o primeiro item por padrão
            document.addEventListener('DOMContentLoaded', function() {{
                document.querySelector('.menu-item').classList.add('active');
            }});
        </script>
    </body>
    </html>
    """
    
    return html

def gerar_conteudo_dashboard_apenas(graficos):
    """Gera apenas o conteúdo do dashboard para injeção"""
    
    conteudo = ""
    
    # Container principal
    conteudo += '<div class="container" style="max-width: 1200px; margin: 0 auto; padding: 1rem;">'
    
    # Título
    conteudo += '<h2 style="text-align: center; margin-bottom: 2rem; color: rgb(70,85,100); font-weight: 600;">Dashboard Analytics</h2>'
    
    # Grid de gráficos
    conteudo += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(500px, 1fr)); gap: 2rem; margin-bottom: 2rem;">'
    
    for chart_id, chart_data in graficos.items():
        conteudo += f'''
        <div style="background: white; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); overflow: hidden; margin-bottom: 1rem;">
            <img src="{chart_data}" alt="Gráfico {chart_id}" 
                 style="width: 100%; height: auto; display: block;">
        </div>
        '''
    
    conteudo += '</div>'  # Fecha grid
    conteudo += '</div>'  # Fecha container
    
    return conteudo

def gerar_conteudo_dashboard_apenas(graficos):
    """Gera apenas o conteúdo do dashboard para injeção"""
    
    conteudo = ""
    
    # Container principal
    conteudo += '<div class="container" style="max-width: 1200px; margin: 0 auto; padding: 1rem;">'
    
    # Título
    conteudo += '<h2 style="text-align: center; margin-bottom: 2rem; color: rgb(70,85,100); font-weight: 600;">Dashboard Analytics</h2>'
    
    # Grid de gráficos
    conteudo += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(500px, 1fr)); gap: 2rem; margin-bottom: 2rem;">'
    
    for chart_id, chart_data in graficos.items():
        conteudo += f'''
        <div style="background: white; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); overflow: hidden; margin-bottom: 1rem;">
            <img src="{chart_data}" alt="Gráfico {chart_id}" 
                 style="width: 100%; height: auto; display: block;">
        </div>
        '''
    
    conteudo += '</div>'  # Fecha grid
    conteudo += '</div>'  # Fecha container
    
    return conteudo

def main():
    """Função principal"""
    print("INICIANDO GERAÇÃO DO DASHBOARD SESA 2025")
    print("=" * 50)
    
    # Garante que o portal base existe
    if not gerar_portal_se_necessario():
        print("⚠️ Continuando sem portal base...")
    
    # Carrega dados
    df = carregar_dados()
    
    # Gera gráficos
    graficos = gerar_todos_graficos(df)
    
    # Tenta injetar no portal
    portal_file = "portal_sesa_2025.html"
    if os.path.exists(portal_file):
        conteudo_dashboard = gerar_conteudo_dashboard_apenas(graficos)
        success = remover_loading_e_injetar(portal_file, "dashboard", conteudo_dashboard)
        if success:
            print("✅ Dashboard injetado no portal principal")
    
    # Gera versão standalone
    print("Gerando HTML do dashboard...")
    html_content = gerar_html_dashboard(graficos)
    
    # Salva arquivo
    caminho = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/dashboard_sesa_2025.html"
    
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Dashboard salvo em: {caminho}")
    print("Para visualizar, abra o arquivo no navegador")
    print("\nDASHBOARD GERADO COM SUCESSO!")
    print("=" * 50)

if __name__ == "__main__":
    main()