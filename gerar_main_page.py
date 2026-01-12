#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from wordcloud import WordCloud
import base64
from io import BytesIO
import re
import unicodedata
from datetime import datetime
import json
import os

def carregar_dados():
    """Carrega todos os dados processados"""
    print("Carregando dados...")
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    dados = {}
    
    try:
        # Carrega dados processados
        dados_processados = pd.read_csv(f"{base_path}dados_processados.csv")
        
        # Gera rankings diretamente dos dados para garantir consistência
        top_pautas_vistas = dados_processados.nlargest(10, 'visualizacoes')[['titulo', 'visualizacoes']].reset_index(drop=True)
        top_pautas_eventos = dados_processados.nlargest(10, 'eventos')[['titulo', 'eventos']].reset_index(drop=True)
        
        # Carrega análises pré-processadas
        analise_mensal = pd.read_csv(f"{base_path}analise_por_mes.csv")
        analise_areas = pd.read_csv(f"{base_path}analise_por_area.csv")
        analise_reporters = pd.read_csv(f"{base_path}analise_por_reporter.csv")
        
        # Calcula estatísticas
        stats = {
            'total_pautas': len(dados_processados),
            'total_visualizacoes': dados_processados['visualizacoes'].sum(),
            'total_usuarios': dados_processados['usuarios_ativos'].sum(),
            'total_eventos': dados_processados['eventos'].sum(),
            'taxa_vinculacao': (dados_processados['vinculado'].sum() / len(dados_processados)) * 100,
            'tempo_medio_engajamento': dados_processados['tempo_engajamento'].mean()
        }
        
        dados['dados_processados'] = dados_processados
        dados['top_pautas_vistas'] = top_pautas_vistas
        dados['top_pautas_eventos'] = top_pautas_eventos
        dados['analise_mensal'] = analise_mensal
        dados['analise_areas'] = analise_areas
        dados['analise_reporters'] = analise_reporters
        dados['stats'] = stats
        
        print(f"Dados carregados: {len(dados_processados)} registros")
        return dados
        
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return None

# Configurações de cores do governo (mantendo consistência)
CORES_GOVERNO = {
    'verde_primario': '#00b894',
    'verde_secundario': '#27ae60', 
    'laranja': '#fd7900',
    'verde_claro': '#d1f2eb',
    'cinza': '#485564',
    'branco': '#ffffff'
}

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

def tratar_texto(texto):
    """Trata texto para análise - remove acentos, caracteres especiais"""
    if pd.isna(texto) or texto == '' or texto == 'Não informado':
        return ''
    
    texto = str(texto)
    texto_nfd = unicodedata.normalize('NFD', texto)
    sem_acentos = ''.join(char for char in texto_nfd if unicodedata.category(char) != 'Mn')
    
    texto_limpo = re.sub(r'[^a-zA-Z\s]', ' ', sem_acentos)
    texto_limpo = re.sub(r'\s+', ' ', texto_limpo).strip().lower()
    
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
    
    dados_plot = dados.head(top_n)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bars = ax.barh(range(len(dados_plot)), dados_plot.iloc[:, 1], 
                   color=PALETA_CORES[:len(dados_plot)])
    
    ax.set_yticks(range(len(dados_plot)))
    ax.set_yticklabels([str(x)[:50] + '...' if len(str(x)) > 50 else str(x) for x in dados_plot.iloc[:, 0]], 
                       fontsize=10)
    ax.set_xlabel(ylabel, fontweight='bold', color=CORES_GOVERNO['cinza'])
    ax.set_title(titulo, fontsize=16, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
    
    for i, (bar, valor) in enumerate(zip(bars, dados_plot.iloc[:, 1])):
        ax.text(valor + max(dados_plot.iloc[:, 1]) * 0.01, i, f'{valor:,.0f}', 
                va='center', fontweight='bold', color=CORES_GOVERNO['cinza'])
    
    ax.invert_yaxis()
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(CORES_GOVERNO['cinza'])
    ax.spines['bottom'].set_color(CORES_GOVERNO['cinza'])
    
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{img_base64}"

def criar_nuvem_palavras(texto_completo, titulo):
    """Cria nuvem de palavras"""
    if not texto_completo.strip():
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
    
    def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
        cores = [CORES_GOVERNO['verde_primario'], CORES_GOVERNO['laranja'], 
                CORES_GOVERNO['verde_secundario'], '#4fc3d7', '#f4b942']
        return cores[hash(word) % len(cores)]
    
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
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(titulo, fontsize=16, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{img_base64}"

def gerar_json_export(dados):
    """Gera dados em JSON para download e cópia"""
    # Função auxiliar para converter tipos numpy para tipos Python
    def convert_numpy_types(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_numpy_types(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy_types(item) for item in obj]
        return obj
    
    export_data = {
        'metadata': {
            'gerado_em': datetime.now().isoformat(),
            'periodo': '01/01/2025 a 31/12/2025',
            'fonte': 'Google Analytics + Base de Conteúdo ASCOM',
            'total_registros': len(dados['dados_processados'])
        },
        'estatisticas_gerais': convert_numpy_types(dados['stats']),
        'rankings': {
            'top_pautas_vistas': convert_numpy_types(dados['top_pautas_vistas'].head(10).to_dict('records')),
            'top_pautas_eventos': convert_numpy_types(dados['top_pautas_eventos'].head(10).to_dict('records'))
        },
        'analises': {
            'mensal': convert_numpy_types(dados['analise_mensal'].to_dict('records')),
            'por_area': convert_numpy_types(dados['analise_areas'].to_dict('records')),
            'por_reporter': convert_numpy_types(dados['analise_reporters'].to_dict('records'))
        }
    }
    return json.dumps(export_data, ensure_ascii=False, indent=2)

def gerar_dados_clipboard(dados):
    """Gera dados formatados para área de transferência"""
    stats = dados['stats']
    clipboard_text = f"""RELATÓRIO SESA 2025 - ANÁLISE DE PERFORMANCE
Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}

RESUMO EXECUTIVO:
• Total de Pautas: {int(stats['total_pautas']):,}
• Visualizações: {int(stats['total_visualizacoes']):,}
• Usuários Únicos: {int(stats['total_usuarios']):,}
• Interações: {int(stats['total_eventos']):,}
• Taxa de Vinculação: {stats['taxa_vinculacao']:.1f}%
• Tempo Médio de Engajamento: {stats['tempo_medio_engajamento']:.0f}s

TOP 10 PAUTAS MAIS VISTAS:
"""
    
    for i, row in dados['top_pautas_vistas'].head(10).iterrows():
        clipboard_text += f"{i+1}. {row['titulo'][:80]}... - {int(row['visualizacoes']):,} views\n"
    
    clipboard_text += "\nANÁLISE POR ÁREAS (com médias de views por pauta):\n"
    for _, row in dados['analise_areas'].iterrows():
        views_por_pauta = row['media_views']
        qualidade = "Alto" if views_por_pauta > 500 else "Médio" if views_por_pauta > 200 else "Baixo"
        clipboard_text += f"• {row['area']}: {int(row['total_publicacoes'])} pautas | {int(row['total_views']):,} views | {views_por_pauta:.1f} v/pauta ({qualidade})\n"
    
    return clipboard_text

def gerar_graficos_dashboard(df, dados_rankings=None):
    """Gera todos os gráficos do dashboard"""
    print("Gerando gráficos do dashboard...")
    graficos = {}
    
    df_2025 = df[df['vinculado'] == True].copy()
    
    # 1. Top 10 Pautas mais vistas (usa dados já calculados se disponível, senão calcula)
    if dados_rankings and 'top_pautas_vistas' in dados_rankings:
        top_pautas_data = dados_rankings['top_pautas_vistas']
    else:
        top_pautas_data = df.nlargest(10, 'visualizacoes')[['titulo', 'visualizacoes']]
        
    graficos['top_pautas_vistas'] = criar_grafico_barras(
        top_pautas_data, 
        'Top 10 Pautas Mais Vistas em 2025',
        'Pauta', 'Visualizações', 10
    )
    
    if len(df_2025) > 0:
        # 2. Top 5 Reporters com mais views
        reporters_views = df_2025[df_2025['reporter'] != 'Não informado'].groupby('reporter')['visualizacoes'].sum().sort_values(ascending=False)
        if len(reporters_views) > 0:
            top_reporters_views = pd.DataFrame({'Reporter': reporters_views.index, 'Views': reporters_views.values}).head(5)
            graficos['top_reporters_views'] = criar_grafico_barras(
                top_reporters_views,
                'Top 5 Reporters com Mais Views em 2025',
                'Reporter', 'Visualizações', 5
            )
        
        # 3. Top 5 Reporters com mais pautas
        reporters_pautas = df_2025[df_2025['reporter'] != 'Não informado'].groupby('reporter').size().sort_values(ascending=False)
        if len(reporters_pautas) > 0:
            top_reporters_pautas = pd.DataFrame({'Reporter': reporters_pautas.index, 'Pautas': reporters_pautas.values}).head(5)
            graficos['top_reporters_pautas'] = criar_grafico_barras(
                top_reporters_pautas,
                'Top 5 Reporters com Mais Pautas em 2025',
                'Reporter', 'Número de Pautas', 5
            )
        
        # 4. Top 5 Areas com mais views
        areas_views = df_2025[df_2025['area'] != 'Não informado'].groupby('area')['visualizacoes'].sum().sort_values(ascending=False)
        if len(areas_views) > 0:
            top_areas_views = pd.DataFrame({'Área': areas_views.index, 'Views': areas_views.values}).head(5)
            graficos['top_areas_views'] = criar_grafico_barras(
                top_areas_views,
                'Top 5 Áreas com Mais Views em 2025',
                'Área', 'Visualizações', 5
            )
        
        # 5. Top 5 Areas com mais pautas
        areas_pautas = df_2025[df_2025['area'] != 'Não informado'].groupby('area').size().sort_values(ascending=False)
        if len(areas_pautas) > 0:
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
            if len(temas_views) > 0:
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
    
    print(f"Gráficos do dashboard gerados: {len(graficos)}")
    return graficos

def gerar_conteudo_relatorio(dados):
    """Gera conteúdo do relatório"""
    stats = dados['stats']
    
    # Gera as tabelas principais
    top_pautas_html = ""
    for i, row in dados['top_pautas_vistas'].head(10).iterrows():
        rank_class = "top-3" if i < 3 else ""
        title = row['titulo'][:80] + '...' if len(row['titulo']) > 80 else row['titulo']
        # Busca os eventos no ranking de eventos para esta pauta
        eventos_row = dados['top_pautas_eventos'][dados['top_pautas_eventos']['titulo'] == row['titulo']]
        eventos = eventos_row['eventos'].iloc[0] if len(eventos_row) > 0 else 0
        
        # Busca tempo de engajamento real dos dados processados
        tempo_eng_row = dados['dados_processados'][dados['dados_processados']['titulo'] == row['titulo']]
        tempo_eng = tempo_eng_row['tempo_engajamento'].iloc[0] if len(tempo_eng_row) > 0 else 60
        
        top_pautas_html += f"""
                                <tr>
                                    <td style="text-align: center;">
                                        <span class="rank-number {rank_class}">{i+1}</span>
                                    </td>
                                    <td class="title-cell">
                                        <strong>{title}</strong>
                                    </td>
                                    <td class="number-cell">{int(row['visualizacoes']):,}</td>
                                    <td class="number-cell events">{int(eventos):,}</td>
                                    <td class="number-cell engagement">{tempo_eng:.0f}s</td>
                                </tr>
        """
    
    top_eventos_html = ""
    for i, row in dados['top_pautas_eventos'].head(10).iterrows():
        rank_class = "top-3" if i < 3 else ""
        title = row['titulo'][:80] + '...' if len(row['titulo']) > 80 else row['titulo']
        
        # Busca as visualizações no ranking de pautas vistas para este título
        views_row = dados['dados_processados'][dados['dados_processados']['titulo'] == row['titulo']]
        visualizacoes = views_row['visualizacoes'].iloc[0] if len(views_row) > 0 else 0
        
        # Busca tempo de engajamento real dos dados processados
        tempo_eng_row = dados['dados_processados'][dados['dados_processados']['titulo'] == row['titulo']]
        tempo_eng = tempo_eng_row['tempo_engajamento'].iloc[0] if len(tempo_eng_row) > 0 else 60
        
        top_eventos_html += f"""
                                <tr>
                                    <td style="text-align: center;">
                                        <span class="rank-number {rank_class}">{i+1}</span>
                                    </td>
                                    <td class="title-cell">
                                        <strong>{title}</strong>
                                    </td>
                                    <td class="number-cell">{int(visualizacoes):,}</td>
                                    <td class="number-cell events">{int(row['eventos']):,}</td>
                                    <td class="number-cell engagement">{tempo_eng:.0f}s</td>
                                </tr>
        """
    
    # Análise mensal
    analise_mensal_html = ""
    for _, row in dados['analise_mensal'].iterrows():
        analise_mensal_html += f"""
                        <div class="chart-item">
                            <div class="chart-label">{row['nome_mes']}</div>
                            <div class="chart-values">
                                <span style="color: var(--primary-green); font-weight: 600;">{int(row['total_publicacoes'])} pautas</span>
                                <span style="color: var(--accent-orange); font-weight: 600;">{int(row['total_views']):,} views</span>
                                <span style="color: var(--secondary-green); font-weight: 600;">{int(row['total_eventos']):,} eventos</span>
                            </div>
                        </div>
        """
    
    # Análise por áreas
    analise_areas_html = ""
    for _, row in dados['analise_areas'].iterrows():
        views_por_pauta = row['media_views']
        qualidade = "high" if views_por_pauta > 500 else "medium" if views_por_pauta > 200 else "low"
        qualidade_texto = "Alto" if qualidade == "high" else "Médio" if qualidade == "medium" else "Baixo"
        
        analise_areas_html += f"""
                        <div class="chart-item">
                            <div class="chart-label">{row['area']}</div>
                            <div class="chart-values">
                                <span style="color: var(--primary-green); font-weight: 600;">{int(row['total_publicacoes'])} pautas</span>
                                <span style="color: var(--accent-orange); font-weight: 600;">{int(row['total_views']):,} views</span>
                                <span style="color: var(--secondary-green); font-weight: 600;">{views_por_pauta:.1f} v/pauta</span>
                                <span class="quality-badge quality-{qualidade}">{qualidade_texto}</span>
                            </div>
                        </div>
        """
    
    return {
        'stats': stats,
        'top_pautas_html': top_pautas_html,
        'top_eventos_html': top_eventos_html,
        'analise_mensal_html': analise_mensal_html,
        'analise_areas_html': analise_areas_html
    }

def gerar_main_page(dados, graficos_dashboard, conteudo_relatorio):
    """Gera a página principal com modals"""
    
    stats = conteudo_relatorio['stats']
    
    # Gera conteúdo do dashboard
    dashboard_charts = ""
    for chart_id, chart_data in graficos_dashboard.items():
        dashboard_charts += f"""
                <div id="{chart_id}" class="chart-container">
                    <img src="{chart_data}" alt="Gráfico {chart_id}">
                </div>
        """
    
    # Gera dados para exportação
    export_json = gerar_json_export(dados)
    export_clipboard = gerar_dados_clipboard(dados)
    
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Portal de Análise SESA 2025</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            :root {{
                --primary-green: #00b894;
                --secondary-green: #27ae60;
                --accent-orange: #fd7900;
                --light-green: #d1f2eb;
                --text-color: rgb(70, 85, 100);
                --text-light: #6b7280;
                --background: #f8fafc;
                --white: #ffffff;
                --border: #e2e8f0;
                --success: #00b894;
                --warning: #fd7900;
                --danger: #e74c3c;
                --ceara-gray: #485564;
            }}
            
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Kanit', sans-serif;
                background: linear-gradient(135deg, var(--light-green) 0%, var(--background) 100%);
                color: var(--text-color);
                line-height: 1.6;
                min-height: 100vh;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background: var(--white);
                min-height: 100vh;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }}
            
            .header {{
                background: linear-gradient(135deg, var(--primary-green) 0%, var(--secondary-green) 100%);
                color: var(--white);
                padding: 2rem;
                text-align: center;
                position: relative;
                overflow: hidden;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 2rem;
            }}
            
            .header::before {{
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><polygon fill="rgba(255,255,255,0.1)" points="0,0 1000,300 1000,1000 0,700"/></svg>') no-repeat;
                background-size: cover;
            }}
            
            .header-content {{
                position: relative;
                z-index: 2;                
                flex: 1;
            }}
            
            .header-logo {{
                position: relative;
                z-index: 2;
                flex-shrink: 0;
            }}
            
            .header-logo img {{
                height: 80px;
                width: auto;
                filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));
            }}
            
            .header h1 {{
                font-size: 2.5rem;
                font-weight: 600;
                margin-bottom: 0.5rem;
                text-shadow: 0 2px 4px rgba(0,0,0,0.3);
            }}
            
            .header .subtitle {{
                font-size: 1.1rem;
                opacity: 0.9;
                font-weight: 300;
            }}
            
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 1.5rem;
                padding: 2rem;
                background: var(--light-green);
            }}
            
            .stat-card {{
                background: var(--white);
                padding: 1.5rem;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
                border-left: 4px solid var(--accent-orange);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }}
            
            .stat-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 8px 15px rgba(0, 0, 0, 0.1);
            }}
            
            .stat-number {{
                font-size: 2rem;
                font-weight: 700;
                color: var(--primary-green);
                margin-bottom: 0.5rem;
                display: block;
            }}
            
            .stat-label {{
                color: var(--text-light);
                font-size: 0.9rem;
                font-weight: 500;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            .section {{
                padding: 2.5rem 2rem;
                border-bottom: 1px solid var(--border);
            }}
            
            .section:last-child {{
                border-bottom: none;
            }}
            
            .section-title {{
                color: var(--ceara-gray);
                margin-bottom: 2rem;
                font-size: 1.8rem;
                font-weight: 600;
                border-bottom: 3px solid var(--accent-orange);
                padding-bottom: 0.75rem;
                text-align: center;
            }}
            
            /* Export buttons styles */
            .export-buttons {{
                position: fixed;
                bottom: 20px;
                right: 20px;
                display: flex;
                flex-direction: column;
                gap: 10px;
                z-index: 999;
            }}
            
            .export-btn {{
                background: var(--primary-green);
                color: white;
                border: none;
                padding: 12px 16px;
                border-radius: 50px;
                cursor: pointer;
                font-size: 14px;
                font-weight: 600;
                box-shadow: 0 4px 12px rgba(0, 184, 148, 0.3);
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                gap: 8px;
                min-width: 160px;
            }}
            
            .export-btn:hover {{
                background: var(--secondary-green);
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(0, 184, 148, 0.4);
            }}
            
            .export-btn.secondary {{
                background: var(--accent-orange);
            }}
            
            .export-btn.secondary:hover {{
                background: #e56900;
            }}
            
            .export-btn.tertiary {{
                background: var(--ceara-gray);
            }}
            
            .export-btn.tertiary:hover {{
                background: #3a4553;
            }}
            
            /* Modal specific export buttons */
            .modal-export-buttons {{
                position: absolute;
                top: 20px;
                left: 20px;
                display: flex;
                gap: 10px;
                z-index: 1002;
            }}
            
            .modal-export-btn {{
                background: rgba(255, 255, 255, 0.9);
                color: var(--primary-green);
                border: 2px solid var(--primary-green);
                padding: 8px 12px;
                border-radius: 25px;
                cursor: pointer;
                font-size: 12px;
                font-weight: 600;
                transition: all 0.3s ease;
                backdrop-filter: blur(10px);
            }}
            
            .modal-export-btn:hover {{
                background: var(--primary-green);
                color: white;
            }}
            
            .actions-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 2rem;
                margin-top: 2rem;
            }}
            
            .action-card {{
                background: var(--white);
                border: 2px solid var(--border);
                border-radius: 16px;
                padding: 2rem;
                text-align: center;
                transition: all 0.3s ease;
                cursor: pointer;
                position: relative;
                overflow: hidden;
            }}
            
            .action-card::before {{
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
                transition: left 0.5s;
            }}
            
            .action-card:hover {{
                border-color: var(--primary-green);
                transform: translateY(-5px);
                box-shadow: 0 10px 25px rgba(0,184,148,0.2);
            }}
            
            .action-card:hover::before {{
                left: 100%;
            }}
            
            .action-icon {{
                font-size: 3rem;
                margin-bottom: 1rem;
                color: var(--primary-green);
            }}
            
            .action-title {{
                font-size: 1.5rem;
                font-weight: 600;
                color: var(--ceara-gray);
                margin-bottom: 1rem;
            }}
            
            .action-description {{
                color: var(--text-light);
                line-height: 1.6;
            }}
            
            /* Modal Styles */
            .modal {{
                display: none;
                position: fixed;
                z-index: 1000;
                left: 0;
                top: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0, 0, 0, 0.8);
                animation: fadeIn 0.3s ease;
            }}
            
            .modal-content {{
                background-color: var(--white);
                margin: 0;
                width: 100%;
                height: 100%;
                position: relative;
                overflow-y: auto;
                animation: slideDown 0.3s ease;
            }}
            
            .modal-close {{
                position: fixed;
                top: 20px;
                right: 30px;
                color: var(--white);
                font-size: 28px;
                font-weight: bold;
                cursor: pointer;
                z-index: 1001;
                background: var(--primary-green);
                border-radius: 50%;
                width: 50px;
                height: 50px;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: background 0.3s ease;
            }}
            
            .modal-close:hover {{
                background: var(--secondary-green);
            }}
            
            /* Dashboard specific styles within modal */
            .dashboard-container {{
                padding: 0;
                margin: 0;
                background: var(--background);
                min-height: 100vh;
            }}
            
            .dashboard-grid {{
                display: grid;
                grid-template-columns: 300px 1fr;
                gap: 2rem;
                padding: 2rem;
                max-width: 1400px;
                margin: 0 auto;
            }}
            
            .sidebar {{
                background: var(--white);
                border-radius: 12px;
                padding: 1.5rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                height: fit-content;
                position: sticky;
                top: 2rem;
            }}
            
            .sidebar h3 {{
                color: var(--ceara-gray);
                margin-bottom: 1rem;
                font-size: 1.2rem;
                border-bottom: 2px solid var(--accent-orange);
                padding-bottom: 0.5rem;
            }}
            
            .menu-item {{
                display: block;
                padding: 0.75rem 1rem;
                margin: 0.25rem 0;
                background: var(--background);
                color: var(--ceara-gray);
                text-decoration: none;
                border-radius: 8px;
                transition: all 0.2s ease;
                cursor: pointer;
                border: 1px solid transparent;
            }}
            
            .menu-item:hover {{
                background: var(--light-green);
                color: var(--primary-green);
                border-color: var(--primary-green);
                transform: translateX(5px);
            }}
            
            .menu-item.active {{
                background: var(--primary-green);
                color: var(--white);
            }}
            
            .dashboard-content {{
                background: var(--white);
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
                color: var(--ceara-gray);
            }}
            
            .welcome h2 {{
                font-size: 2rem;
                margin-bottom: 1rem;
                color: var(--primary-green);
            }}
            
            .welcome p {{
                font-size: 1.1rem;
                opacity: 0.8;
                max-width: 600px;
                margin: 0 auto;
            }}
            
            /* Relatório styles in modal */
            .table-container {{
                overflow-x: auto;
                border-radius: 8px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
                margin-top: 1.5rem;
            }}
            
            .data-table {{
                width: 100%;
                border-collapse: collapse;
                background: var(--white);
                font-size: 0.95rem;
            }}
            
            .data-table th {{
                background: var(--primary-green);
                color: var(--white);
                padding: 1rem 0.75rem;
                text-align: left;
                font-weight: 600;
                font-size: 0.9rem;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            .data-table td {{
                padding: 0.875rem 0.75rem;
                border-bottom: 1px solid var(--border);
                vertical-align: top;
            }}
            
            .data-table tr:hover {{
                background-color: var(--light-green);
            }}
            
            .data-table tr:nth-child(even) {{
                background-color: #f9fafb;
            }}
            
            .data-table tr:nth-child(even):hover {{
                background-color: var(--light-green);
            }}
            
            .rank-number {{
                background: var(--primary-green);
                color: var(--white);
                padding: 0.25rem 0.5rem;
                border-radius: 6px;
                font-weight: 600;
                text-align: center;
                min-width: 2rem;
                display: inline-block;
            }}
            
            .rank-number.top-3 {{
                background: var(--accent-orange);
            }}
            
            .title-cell {{
                font-weight: 500;
                max-width: 400px;
            }}
            
            .number-cell {{
                font-weight: 600;
                color: var(--primary-green);
                text-align: right;
            }}
            
            .number-cell.events {{
                color: var(--accent-orange);
            }}
            
            .number-cell.engagement {{
                color: var(--secondary-green);
            }}
            
            .chart-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                gap: 2rem;
                margin-top: 2rem;
            }}
            
            .chart-card {{
                background: var(--white);
                border: 1px solid var(--border);
                border-radius: 12px;
                overflow: hidden;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
            }}
            
            .chart-header {{
                background: var(--secondary-green);
                color: var(--white);
                padding: 1rem;
                font-weight: 600;
                text-align: center;
                font-size: 1.1rem;
            }}
            
            .chart-content {{
                padding: 1.5rem;
            }}
            
            .chart-item {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 0.75rem 0;
                border-bottom: 1px solid var(--border);
            }}
            
            .chart-item:last-child {{
                border-bottom: none;
            }}
            
            .chart-label {{
                font-weight: 500;
                flex: 1;
                min-width: 0;
            }}
            
            .chart-values {{
                display: flex;
                gap: 1rem;
                font-size: 0.9rem;
                flex-shrink: 0;
            }}
            
            .quality-badge {{
                padding: 0.25rem 0.5rem;
                border-radius: 6px;
                font-size: 0.8rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }}
            
            .quality-high {{
                background: #dcfce7;
                color: #166534;
            }}
            
            .quality-medium {{
                background: #fef3c7;
                color: #92400e;
            }}
            
            .quality-low {{
                background: #fee2e2;
                color: #991b1b;
            }}
            
            .section-subtitle {{
                color: var(--text-color);
                margin: 1.5rem 0;
                font-size: 1.3rem;
                font-weight: 500;
                border-left: 4px solid var(--primary-green);
                padding-left: 1rem;
            }}
            
            @keyframes fadeIn {{
                from {{ opacity: 0; }}
                to {{ opacity: 1; }}
            }}
            
            @keyframes slideDown {{
                from {{ 
                    opacity: 0;
                    transform: translateY(-30px);
                }}
                to {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}
            
            @media (max-width: 768px) {{
                .header {{
                    flex-direction: column;
                    gap: 1rem;
                }}
                
                .header h1 {{
                    font-size: 2rem;
                }}
                
                .stats-grid {{
                    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
                    gap: 1rem;
                    padding: 1.5rem;
                }}
                
                .actions-grid {{
                    grid-template-columns: 1fr;
                }}
                
                .dashboard-grid {{
                    grid-template-columns: 1fr;
                    gap: 1rem;
                    padding: 1rem;
                }}
                
                .sidebar {{
                    position: relative;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="header-logo">
                    <img src="https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png" alt="Secretaria da Saúde do Ceará">
                </div>
                <div class="header-content">
                    <h1>Portal de Análise SESA 2025</h1>
                    <div class="subtitle">Centro de Inteligência de Dados • Secretaria da Saúde do Ceará</div>
                    <div class="subtitle">Análise Completa de Performance • Gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}</div>
                </div>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_pautas']):,}</span>
                    <div class="stat-label">Pautas Analisadas</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_visualizacoes']):,}</span>
                    <div class="stat-label">Visualizações</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_usuarios']):,}</span>
                    <div class="stat-label">Usuários Únicos</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_eventos']):,}</span>
                    <div class="stat-label">Interações</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['taxa_vinculacao']:.1f}%</span>
                    <div class="stat-label">Taxa Vinculação</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['tempo_medio_engajamento']:.0f}s</span>
                    <div class="stat-label">Tempo Engajamento</div>
                </div>
            </div>
    
            <div class="section">
                <h2 class="section-title">Ferramentas de Análise</h2>
                <div class="actions-grid">
                    <div class="action-card" onclick="openModal('relatorio')">
                        <div class="action-icon">📊</div>
                        <div class="action-title">Relatório Completo</div>
                        <div class="action-description">
                            Relatório detalhado com rankings, análises temporais, 
                            performance por áreas e métricas de engajamento.
                        </div>
                    </div>
                    
                    <div class="action-card" onclick="openModal('dashboard')">
                        <div class="action-icon">📈</div>
                        <div class="action-title">Dashboard Interativo</div>
                        <div class="action-description">
                            Visualizações interativas com gráficos de barras, 
                            rankings de performance e nuvem de palavras.
                        </div>
                    </div>
                    
                    <div class="action-card" onclick="openPresentationModal()">
                        <div class="action-icon">🎯</div>
                        <div class="action-title">Apresentação Executiva</div>
                        <div class="action-description">
                            Slides executivos para apresentações com insights 
                            principais e métricas estratégicas em reveal.js.
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Export buttons sempre visíveis -->
        <div class="export-buttons">
            <button class="export-btn" onclick="downloadJSON()" title="Baixar dados completos em JSON">
                <span>📄</span> Baixar JSON
            </button>
            <button class="export-btn secondary" onclick="copyToClipboard()" title="Copiar resumo para área de transferência">
                <span>📋</span> Copiar Texto
            </button>
            <button class="export-btn tertiary" onclick="captureScreen()" title="Capturar tela como imagem">
                <span>📷</span> Capturar PNG
            </button>
        </div>
        
        <!-- Modal Relatório -->
        <div id="relatorio-modal" class="modal">
            <span class="modal-close" onclick="closeModal('relatorio')">&times;</span>
            <div class="modal-export-buttons">
                <button class="modal-export-btn" onclick="downloadReportPNG()" title="Baixar relatório como PNG">
                    📸 PNG
                </button>
                <button class="modal-export-btn" onclick="copyReportContent()" title="Copiar relatório">
                    📋 Copiar
                </button>
            </div>
            <div class="modal-content">
                <div class="header">
                    <div class="header-logo">
                        <img src="https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png" alt="Secretaria da Saúde do Ceará">
                    </div>
                    <div class="header-content">
                        <h1>Relatório de Performance 2025</h1>
                        <div class="subtitle">Histórico Completo do Site • Período: 01/01/2025 a 31/12/2025</div>
                        <div class="subtitle">Análise de Dados • Gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}</div>
                        <div class="subtitle">Fonte: Google Analytics + Base de Conteúdo</div>
                    </div>
                </div>
                
                <div class="section">
                    <h2 class="section-title">Rankings de Performance</h2>
        
                    <h3 class="section-subtitle">Top 10 Pautas Mais Vistas</h3>
                    <div class="table-container">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th style="width: 60px;">Posição</th>
                                    <th>Título da Pauta</th>
                                    <th style="width: 120px;">Visualizações</th>
                                    <th style="width: 100px;">Interações</th>
                                    <th style="width: 120px;">Engajamento</th>
                                </tr>
                            </thead>
                            <tbody>
                                {conteudo_relatorio['top_pautas_html']}
                            </tbody>
                        </table>
                    </div>
        
                    <h3 class="section-subtitle">Top 10 Pautas com Mais Interações</h3>
                    <div class="table-container">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th style="width: 60px;">Posição</th>
                                    <th>Título da Pauta</th>
                                    <th style="width: 120px;">Visualizações</th>
                                    <th style="width: 100px;">Interações</th>
                                    <th style="width: 120px;">Engajamento</th>
                                </tr>
                            </thead>
                            <tbody>
                                {conteudo_relatorio['top_eventos_html']}
                            </tbody>
                        </table>
                    </div>
                </div>
        
                <div class="section">
                    <h2 class="section-title">Análise Temporal</h2>
                    
                    <div class="chart-card" style="margin-bottom: 2rem;">
                        <div class="chart-header">Publicações por Mês - 2025</div>
                        <div class="chart-content">
                            {conteudo_relatorio['analise_mensal_html']}
                        </div>
                    </div>
                    
                    <div class="chart-card">
                        <div class="chart-header">Análise Completa por Áreas</div>
                        <div style="margin-bottom: 1rem; padding: 0.5rem; background: #f8f9fa; border-radius: 8px; font-size: 0.9rem; color: #666;">
                            <strong>Índice de Performance:</strong> Alto (>500 v/pauta) | Médio (200-500 v/pauta) | Baixo (<200 v/pauta)
                        </div>
                        <div class="chart-content">
                            {conteudo_relatorio['analise_areas_html']}
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Modal Dashboard -->
        <div id="dashboard-modal" class="modal">
            <span class="modal-close" onclick="closeModal('dashboard')">&times;</span>
            <div class="modal-export-buttons">
                <button class="modal-export-btn" onclick="downloadDashboardPNG()" title="Baixar gráfico como PNG">
                    📸 PNG
                </button>
                <button class="modal-export-btn" onclick="copyChartContent()" title="Copiar dados do gráfico">
                    📋 Dados
                </button>
            </div>
            <div class="modal-content">
                <div class="dashboard-container">
                    <div class="header">
                        <div class="header-logo">
                            <img src="https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png" alt="Secretaria da Saúde do Ceará">
                        </div>
                        <div class="header-content">
                            <h1>Dashboard SESA 2025</h1>
                            <div class="subtitle">Análise de Performance e Engajamento</div>
                            <div class="subtitle">Secretaria da Saúde do Ceará • Visualização Interativa</div>
                        </div>
                    </div>
                    
                    <div class="dashboard-grid">
                        <div class="sidebar">
                            <h3>Gráficos Disponíveis</h3>
                            <a class="menu-item active" onclick="showChart('welcome')">Início</a>
                            <a class="menu-item" onclick="showChart('top_pautas_vistas')">Top 10 Pautas Mais Vistas</a>
                            <a class="menu-item" onclick="showChart('top_reporters_views')">Top 5 Reporters - Views</a>
                            <a class="menu-item" onclick="showChart('top_reporters_pautas')">Top 5 Reporters - Pautas</a>
                            <a class="menu-item" onclick="showChart('top_areas_views')">Top 5 Áreas - Views</a>
                            <a class="menu-item" onclick="showChart('top_areas_pautas')">Top 5 Áreas - Pautas</a>
                            <a class="menu-item" onclick="showChart('top_temas_views')">Top 5 Temas - Views</a>
                            <a class="menu-item" onclick="showChart('wordcloud_temas')">Nuvem de Palavras - Temas</a>
                        </div>
                        
                        <div class="dashboard-content">
                            <div id="welcome" class="chart-container active">
                                <div class="welcome">
                                    <h2>Bem-vindo ao Dashboard SESA 2025</h2>
                                    <p>Explore os dados de performance e engajamento da Secretaria da Saúde do Ceará. 
                                    Use o menu lateral para navegar entre os diferentes gráficos e análises disponíveis.</p>
                                    <br>
                                    <p><strong>Dados analisados:</strong> Performance completa de 2025 com base no Google Analytics e arquivo de conteúdo.</p>
                                </div>
                            </div>
                            {dashboard_charts}
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Modal Apresentação -->
        <div id="apresentacao-modal" class="modal">
            <span class="modal-close" onclick="closeModal('apresentacao')">&times;</span>
            <div class="modal-content">
                <div class="section">
                    <h2 class="section-title">Apresentação Executiva</h2>
                    <div style="text-align: center; padding: 4rem; color: var(--text-light);">
                        <h3>🚧 Em Desenvolvimento</h3>
                        <p style="margin-top: 1rem; font-size: 1.1rem;">
                            A apresentação executiva com slides interativos em Reveal.js estará disponível em breve.
                        </p>
                        <p style="margin-top: 1rem;">
                            Esta seção incluirá insights estratégicos, métricas de ROI e recomendações executivas.
                        </p>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Modal Apresentação -->
        <div id="apresentacao-modal" class="modal">
            <span class="modal-close" onclick="closeModal('apresentacao')">&times;</span>
            <div class="modal-content" style="max-width: 95%; height: 95%;">
                <iframe id="apresentacao-frame" 
                        src="apresentacao_relatorio_ascom_sesa_2025.html" 
                        style="width: 100%; height: 100%; border: none; border-radius: 8px;">
                </iframe>
            </div>
        </div>
        
        <script>
            function openModal(modalType) {{
                document.getElementById(modalType + '-modal').style.display = 'block';
                document.body.style.overflow = 'hidden';
            }}
            
            function closeModal(modalType) {{
                document.getElementById(modalType + '-modal').style.display = 'none';
                document.body.style.overflow = 'auto';
            }}
            
            function openPresentationModal() {{
                // Abre apresentação em nova aba
                window.open('apresentacao_relatorio_ascom_sesa_2025.html', '_blank');
            }}
            
            function showChart(chartId) {{
                // Remove active de todos os charts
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
            
            // Fechar modal clicando no fundo
            window.onclick = function(event) {{
                if (event.target.classList.contains('modal')) {{
                    event.target.style.display = 'none';
                    document.body.style.overflow = 'auto';
                }}
            }}
            
            // Esc para fechar modal
            document.addEventListener('keydown', function(event) {{
                if (event.key === 'Escape') {{
                    document.querySelectorAll('.modal').forEach(modal => {{
                        modal.style.display = 'none';
                    }});
                    document.body.style.overflow = 'auto';
                }}
            }});
            
            // Dados para export (serão injetados pelo Python)
            const exportData = {export_json};
            const clipboardData = `{export_clipboard.replace('`', '\\`')}`;
            
            // Função para baixar JSON
            function downloadJSON() {{
                const blob = new Blob([JSON.stringify(exportData, null, 2)], {{ type: 'application/json' }});
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'relatorio_sesa_2025_dados_completos.json';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
                
                // Feedback visual
                showNotification('JSON baixado com sucesso!', 'success');
            }}
            
            // Função para copiar para clipboard
            async function copyToClipboard() {{
                try {{
                    await navigator.clipboard.writeText(clipboardData);
                    showNotification('Conteúdo copiado para área de transferência!', 'success');
                }} catch (err) {{
                    // Fallback para navegadores mais antigos
                    const textArea = document.createElement('textarea');
                    textArea.value = clipboardData;
                    document.body.appendChild(textArea);
                    textArea.select();
                    document.execCommand('copy');
                    document.body.removeChild(textArea);
                    showNotification('Conteúdo copiado!', 'success');
                }}
            }}
            
            // Função para capturar tela usando html2canvas (será carregado dinamicamente)
            async function captureScreen() {{
                try {{
                    // Carrega html2canvas se não estiver presente
                    if (typeof html2canvas === 'undefined') {{
                        const script = document.createElement('script');
                        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
                        document.head.appendChild(script);
                        
                        await new Promise((resolve) => {{
                            script.onload = resolve;
                        }});
                    }}
                    
                    showNotification('Preparando captura...', 'info');
                    
                    // Captura o elemento principal
                    const element = document.querySelector('.container') || document.body;
                    const canvas = await html2canvas(element, {{
                        backgroundColor: '#ffffff',
                        useCORS: true,
                        allowTaint: true,
                        scale: 2,
                        scrollX: 0,
                        scrollY: 0
                    }});
                    
                    // Download da imagem
                    const link = document.createElement('a');
                    link.download = `portal_sesa_2025_${{new Date().toISOString().slice(0,10)}}.png`;
                    link.href = canvas.toDataURL('image/png');
                    link.click();
                    
                    showNotification('Imagem PNG capturada e baixada!', 'success');
                }} catch (error) {{
                    console.error('Erro ao capturar tela:', error);
                    showNotification('Erro ao capturar imagem. Tente novamente.', 'error');
                }}
            }}
            
            // Funções específicas para modais
            async function downloadReportPNG() {{
                await captureModalContent('relatorio-modal', 'relatorio_sesa_2025');
            }}
            
            async function downloadDashboardPNG() {{
                const activeChart = document.querySelector('.chart-container.active');
                if (activeChart) {{
                    await captureElement(activeChart, 'grafico_dashboard_sesa_2025');
                }} else {{
                    await captureModalContent('dashboard-modal', 'dashboard_sesa_2025');
                }}
            }}
            
            async function copyReportContent() {{
                const reportText = generateReportText();
                try {{
                    await navigator.clipboard.writeText(reportText);
                    showNotification('Relatório copiado para área de transferência!', 'success');
                }} catch (err) {{
                    showNotification('Erro ao copiar. Use Ctrl+C manualmente.', 'error');
                }}
            }}
            
            async function copyChartContent() {{
                const activeChart = document.querySelector('.chart-container.active');
                if (activeChart) {{
                    const chartTitle = activeChart.querySelector('img')?.alt || 'Gráfico';
                    const chartText = `GRÁFICO: ${{chartTitle}}\\nGerado em: ${{new Date().toLocaleString('pt-BR')}}\\n\\nPara visualização completa, acesse o dashboard interativo.`;
                    
                    try {{
                        await navigator.clipboard.writeText(chartText);
                        showNotification('Dados do gráfico copiados!', 'success');
                    }} catch (err) {{
                        showNotification('Erro ao copiar dados.', 'error');
                    }}
                }}
            }}
            
            // Função auxiliar para capturar modal
            async function captureModalContent(modalId, filename) {{
                try {{
                    if (typeof html2canvas === 'undefined') {{
                        const script = document.createElement('script');
                        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
                        document.head.appendChild(script);
                        await new Promise((resolve) => {{ script.onload = resolve; }});
                    }}
                    
                    const modal = document.getElementById(modalId);
                    const modalContent = modal.querySelector('.modal-content');
                    
                    showNotification('Capturando conteúdo...', 'info');
                    
                    const canvas = await html2canvas(modalContent, {{
                        backgroundColor: '#ffffff',
                        useCORS: true,
                        allowTaint: true,
                        scale: 2,
                        scrollX: 0,
                        scrollY: 0
                    }});
                    
                    const link = document.createElement('a');
                    link.download = `${{filename}}_${{new Date().toISOString().slice(0,10)}}.png`;
                    link.href = canvas.toDataURL('image/png');
                    link.click();
                    
                    showNotification('Conteúdo capturado como PNG!', 'success');
                }} catch (error) {{
                    console.error('Erro ao capturar modal:', error);
                    showNotification('Erro ao capturar conteúdo.', 'error');
                }}
            }}
            
            // Função auxiliar para capturar elemento específico
            async function captureElement(element, filename) {{
                try {{
                    if (typeof html2canvas === 'undefined') {{
                        const script = document.createElement('script');
                        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
                        document.head.appendChild(script);
                        await new Promise((resolve) => {{ script.onload = resolve; }});
                    }}
                    
                    showNotification('Capturando gráfico...', 'info');
                    
                    const canvas = await html2canvas(element, {{
                        backgroundColor: '#ffffff',
                        useCORS: true,
                        allowTaint: true,
                        scale: 3
                    }});
                    
                    const link = document.createElement('a');
                    link.download = `${{filename}}_${{new Date().toISOString().slice(0,10)}}.png`;
                    link.href = canvas.toDataURL('image/png');
                    link.click();
                    
                    showNotification('Gráfico capturado como PNG!', 'success');
                }} catch (error) {{
                    console.error('Erro ao capturar elemento:', error);
                    showNotification('Erro ao capturar gráfico.', 'error');
                }}
            }}
            
            // Gerar texto do relatório para cópia
            function generateReportText() {{
                return clipboardData + "\\n\\n--- RELATÓRIO COMPLETO ---\\n\\nPara dados completos e visualizações, acesse o portal web SESA 2025.";
            }}
            
            // Sistema de notificações
            function showNotification(message, type = 'info') {{
                // Remove notificações anteriores
                const existingNotifications = document.querySelectorAll('.notification');
                existingNotifications.forEach(n => n.remove());
                
                const notification = document.createElement('div');
                notification.className = `notification notification-${{type}}`;
                notification.textContent = message;
                
                // Estilos da notificação
                Object.assign(notification.style, {{
                    position: 'fixed',
                    top: '20px',
                    left: '50%',
                    transform: 'translateX(-50%)',
                    padding: '12px 24px',
                    borderRadius: '25px',
                    color: 'white',
                    fontWeight: '600',
                    fontSize: '14px',
                    zIndex: '9999',
                    opacity: '0',
                    transition: 'all 0.3s ease',
                    maxWidth: '400px',
                    textAlign: 'center'
                }});
                
                // Cores por tipo
                const colors = {{
                    success: '#00b894',
                    error: '#e74c3c',
                    info: '#fd7900',
                    warning: '#f39c12'
                }};
                
                notification.style.backgroundColor = colors[type] || colors.info;
                
                document.body.appendChild(notification);
                
                // Animação de entrada
                setTimeout(() => {{
                    notification.style.opacity = '1';
                    notification.style.transform = 'translateX(-50%) translateY(0)';
                }}, 100);
                
                // Auto-remover após 4 segundos
                setTimeout(() => {{
                    notification.style.opacity = '0';
                    notification.style.transform = 'translateX(-50%) translateY(-20px)';
                    setTimeout(() => {{
                        if (notification.parentNode) {{
                            notification.remove();
                        }}
                    }}, 300);
                }}, 4000);
            }}
            
            // Detecta se o usuário está em um dispositivo móvel
            function isMobile() {{
                return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
            }}
            
            // Ajusta funcionalidades para mobile
            if (isMobile()) {{
                // Reduz funcionalidades em mobile por limitações de performance
                document.querySelector('.export-btn[onclick="captureScreen()"]').style.display = 'none';
            }}
        </script>
    </body>
    </html>
    """
    
    return html

def main():
    """Função principal"""
    print("INICIANDO GERAÇÃO DO PORTAL PRINCIPAL SESA 2025")
    print("=" * 60)
    
    # Carrega dados
    dados = carregar_dados()
    if not dados:
        print("Erro: Não foi possível carregar os dados")
        return
    
    # Gera gráficos do dashboard
    graficos_dashboard = gerar_graficos_dashboard(dados['dados_processados'], dados)
    
    # Gera conteúdo do relatório
    conteudo_relatorio = gerar_conteudo_relatorio(dados)
    
    # Gera página principal
    print("Gerando página principal...")
    html_content = gerar_main_page(dados, graficos_dashboard, conteudo_relatorio)
    
    # Salva arquivo
    caminho = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/portal_sesa_2025.html"
    
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Portal principal salvo em: {caminho}")
    print("Para visualizar, abra o arquivo no navegador")
    print("\nPORTAL PRINCIPAL GERADO COM SUCESSO!")
    print("=" * 60)

if __name__ == "__main__":
    main()