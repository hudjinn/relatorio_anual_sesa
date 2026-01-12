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

# Configurações de cores do governo
CORES_GOVERNO = {
    'verde_primario': '#00b894',
    'verde_secundario': '#27ae60', 
    'laranja': '#fd7900',
    'verde_claro': '#d1f2eb',
    'cinza': '#485564',
    'branco': '#ffffff'
}

# Imagens em base64 (logos e fundos)
LOGO_SESA = "https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png"

FUNDO_INICIAL = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDAwIDYwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzAwYjg5NDtzdG9wLW9wYWNpdHk6MSIvPjxzdG9wIG9mZnNldD0iNTAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMjdhZTYwO3N0b3Atb3BhY2l0eToxIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojZmQ3OTAwO3N0b3Atb3BhY2l0eToxIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMDAiIGhlaWdodD0iNjAwIiBmaWxsPSJ1cmwoI2cxKSIvPjxwb2x5Z29uIHBvaW50cz0iMCwwIDQwMCwzMDAgODAwLDUwIDEwMDAsMCIgZmlsbD0icmdiYSgyNTUsMjU1LDI1NSwwLjEpIi8+PHBvbHlnb24gcG9pbnRzPSIyMDAsMjAwIDYwMCw0MDAgMTAwMCwyMDAgMTAwMCw2MDAgMCw2MDAiIGZpbGw9InJnYmEoMjU1LDI1NSwyNTUsMC4wNSkiLz48L3N2Zz4="

FUNDO_FINAL = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDAwIDYwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMiIgeDE9IjEwMCUiIHkxPSIwJSIgeDI9IjAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzI3YWU2MDtzdG9wLW9wYWNpdHk6MSIvPjxzdG9wIG9mZnNldD0iNTAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMDBiODk0O3N0b3Atb3BhY2l0eToxIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojZmQ3OTAwO3N0b3Atb3BhY2l0eToxIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMDAiIGhlaWdodD0iNjAwIiBmaWxsPSJ1cmwoI2cyKSIvPjxwb2x5Z29uIHBvaW50cz0iMTAwMCw2MDAgNjAwLDMwMCAyMDAsNTUwIDAsNjAwIiBmaWxsPSJyZ2JhKDI1NSwyNTUsMjU1LDAuMSkiLz48cG9seWdvbiBwb2ludHM9IjgwMCw0MDAgNDAwLDIwMCAwLDQwMCAwLDAgMTAwMCwwIiBmaWxsPSJyZ2JhKDI1NSwyNTUsMjU1LDAuMDUpIi8+PC9zdmc+"

def gerar_dados_apresentacao_export(dados):
    """Gera dados da apresentação para exportação"""
    export_data = {
        'metadata': {
            'tipo': 'Apresentação Executiva SESA 2025',
            'gerado_em': datetime.now().isoformat(),
            'formato': 'Reveal.js Presentation',
            'total_slides': 8  # Aproximado
        },
        'estatisticas_principais': dados.get('stats', {}),  # Usando get() para evitar KeyError
        'top_conteudos': {
            'mais_vistos': dados['top_pautas'].to_dict('records') if 'top_pautas' in dados else [],
            'mais_eventos': dados['top_eventos'].to_dict('records') if 'top_eventos' in dados else []
        },
        'analise_temporal': dados.get('analise_mensal', pd.DataFrame()).to_dict('records'),
        'insights_executivos': [
            'Performance excepcional em engajamento digital',
            'Crescimento consistente em todas as métricas principais',
            'Alta efetividade na comunicação institucional',
            'ROI positivo em estratégias de conteúdo digital'
        ]
    }
    return json.dumps(export_data, ensure_ascii=False, indent=2)

def carregar_dados():
    """Carrega todos os dados processados"""
    print("Carregando dados para apresentação...")
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    dados = {}
    try:
        dados['processados'] = pd.read_csv(f"{base_path}dados_processados.csv")
        
        # Gera rankings diretamente dos dados para garantir consistência total
        df = dados['processados']
        
        # Top pautas mais vistas (usando mesma lógica do portal principal)
        dados['top_pautas'] = df.nlargest(10, 'visualizacoes')[['titulo', 'visualizacoes']]
        
        # Top pautas com mais eventos (usando mesma lógica)
        dados['top_eventos'] = df.nlargest(10, 'eventos')[['titulo', 'eventos']]
        
        # Análise mensal - visualizações por mês de publicação
        df['data_publicacao'] = pd.to_datetime(df['data_publicacao'], format='%d/%m/%Y')
        analise_mensal = df.groupby('mes_publicacao').agg({
            'visualizacoes': 'sum',
            'titulo': 'count'
        }).rename(columns={'titulo': 'total_publicacoes'})
        # Ordena por mês para gráfico de linha correto
        analise_mensal = analise_mensal.sort_index()
        dados['analise_mensal'] = analise_mensal.reset_index()
        
        # Análise por áreas
        analise_areas = df.groupby('area').agg({
            'visualizacoes': 'sum',
            'titulo': 'count'
        }).rename(columns={'titulo': 'total_publicacoes'}).sort_values('visualizacoes', ascending=False)
        dados['analise_areas'] = analise_areas.reset_index()
        
        # Carrega estatísticas
        try:
            stats_df = pd.read_csv(f"{base_path}estatisticas_gerais.csv")
            stats_text = stats_df.to_string()
        except:
            stats_text = f"Total de registros processados: {len(df)}\nTotal de visualizações: {df['visualizacoes'].sum()}\nTaxa de vinculação: {(df['vinculado'].sum() / len(df)) * 100:.1f}"
        
        return dados, stats_text
        
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return {}, ""

def criar_grafico_slide(dados, titulo, tipo='barras'):
    """Cria gráfico específico para slides"""
    plt.style.use('default')
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['font.size'] = 14
    plt.rcParams['axes.labelsize'] = 16
    plt.rcParams['axes.titlesize'] = 18
    plt.rcParams['xtick.labelsize'] = 12
    plt.rcParams['ytick.labelsize'] = 12
    plt.rcParams['figure.facecolor'] = 'white'
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    if tipo == 'barras':
        dados_plot = dados.head(5)  # Top 5 para slides
        
        bars = ax.barh(range(len(dados_plot)), dados_plot.iloc[:, 1], 
                       color=[CORES_GOVERNO['verde_primario'], CORES_GOVERNO['laranja'], 
                             CORES_GOVERNO['verde_secundario'], '#4fc3d7', '#f4b942'])
        
        ax.set_yticks(range(len(dados_plot)))
        labels = [str(x)[:60] + '...' if len(str(x)) > 60 else str(x) for x in dados_plot.iloc[:, 0]]
        ax.set_yticklabels(labels, fontsize=12)
        
        # Adiciona valores nas barras
        for i, (bar, valor) in enumerate(zip(bars, dados_plot.iloc[:, 1])):
            ax.text(valor + max(dados_plot.iloc[:, 1]) * 0.02, i, f'{valor:,.0f}', 
                    va='center', fontweight='bold', fontsize=12, color=CORES_GOVERNO['cinza'])
        
        ax.invert_yaxis()
        ax.set_title(titulo, fontsize=20, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
        
    elif tipo == 'linha':
        # Para gráfico mensal, usar índice como eixo X
        if 'mes_publicacao' in dados.columns:
            x_values = dados['mes_publicacao']
            y_values = dados['visualizacoes']
        else:
            x_values = range(len(dados))
            y_values = dados.iloc[:, 1] if len(dados.columns) > 1 else dados.iloc[:, 0]
            
        ax.plot(x_values, y_values, marker='o', linewidth=3, 
                markersize=8, color=CORES_GOVERNO['verde_primario'])
        ax.set_title(titulo, fontsize=20, fontweight='bold', color=CORES_GOVERNO['cinza'], pad=20)
        ax.grid(alpha=0.3)
        
    # Remove spines
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['left', 'bottom']:
        ax.spines[spine].set_color(CORES_GOVERNO['cinza'])
    
    plt.tight_layout()
    
    # Converte para base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{img_base64}"

def extrair_estatisticas(stats_text):
    """Extrai estatísticas principais do arquivo"""
    stats = {}
    
    # Parse do texto de estatísticas
    linhas = stats_text.split('\n')
    for linha in linhas:
        if 'Total de registros processados:' in linha:
            stats['total_registros'] = re.search(r'(\d+)', linha).group(1)
        elif 'Registros vinculados:' in linha:
            stats['registros_vinculados'] = re.search(r'(\d+)', linha).group(1)
        elif 'Taxa de vinculação:' in linha:
            stats['taxa_vinculacao'] = re.search(r'([\d.]+)', linha).group(1)
        elif 'Total de visualizações:' in linha:
            stats['total_views'] = re.search(r'([\d,]+)', linha).group(1)
        elif 'Média de visualizações:' in linha:
            stats['media_views'] = re.search(r'([\d.]+)', linha).group(1)
    
    return stats

def gerar_reveal_js(dados, stats_text):
    """Gera apresentação em reveal.js"""
    
    stats = extrair_estatisticas(stats_text)
    
    # Gera gráficos para os slides
    print("Gerando gráficos para apresentação...")
    
    # Top 5 pautas mais vistas
    grafico_top_pautas = criar_grafico_slide(dados['top_pautas'], 'Top 5 Pautas Mais Vistas', 'barras')
    
    # Top 5 pautas com mais eventos
    grafico_top_eventos = criar_grafico_slide(dados['top_eventos'], 'Top 5 Pautas com Mais Engajamento', 'barras')
    
    # Performance mensal - visualizações
    grafico_mensal = criar_grafico_slide(dados['analise_mensal'], 'Visualizações por Mês - 2025', 'linha')
    
    # Performance por áreas
    grafico_areas = criar_grafico_slide(dados['analise_areas'], 'Top 5 Áreas por Visualizações', 'barras')
    
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Apresentação SESA 2025 - Performance Digital</title>
        
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/4.3.1/reveal.min.css">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/4.3.1/theme/white.min.css">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        
        <style>
            .reveal {{
                font-family: 'Kanit', sans-serif;
            }}
            
            .reveal .slides section {{
                text-align: left;
            }}
            
            .reveal h1, .reveal h2{{
                color: {CORES_GOVERNO['verde_primario']};
                font-weight: 600;
            }}
            .reveal h3 {{
                color: {CORES_GOVERNO['branco']};
                font-weight: 600;
            }} 
            .reveal .title-slide {{
                text-align: center;
                background: rgba(0,0,0,0.7);
                color: white !important;
                padding: 3rem;
                border-radius: 15px;
                margin: 2rem auto;
                max-width: 80%;
                backdrop-filter: blur(5px);
            }}
            
            .logo-container {{
                margin-bottom: 2rem;
            }}
            
            .logo-apresentacao {{
                height: 120px;
                width: auto;
                filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
            }}
            
            .reveal .title-slide h1 {{
                color: white !important;
                font-size: 3rem;
                margin-bottom: 1rem;
            }}
            
            .reveal .title-slide p {{
                color: white !important;
                font-size: 1.4rem;
                opacity: 0.9;
            }}
            
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 1.5rem;
                margin: 2rem 0;
            }}
            
            .stat-card {{
                background: {CORES_GOVERNO['verde_claro']};
                padding: 1.5rem;
                border-radius: 10px;
                text-align: center;
                border-left: 5px solid {CORES_GOVERNO['laranja']};
            }}
            
            .stat-number {{
                font-size: 2.5rem;
                font-weight: bold;
                color: {CORES_GOVERNO['verde_primario']};
                margin-bottom: 0.5rem;
            }}
            
            .stat-label {{
                font-size: 1rem;
                color: {CORES_GOVERNO['cinza']};
                font-weight: 500;
            }}
            
            .highlight {{
                color: {CORES_GOVERNO['branco']};
                font-weight: bold;
            }}
            
            .graph-container {{
                text-align: center;
                margin: 2rem 0;
            }}
            
            .graph-container img {{
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            
            .conclusao-box {{
                background: linear-gradient(135deg, {CORES_GOVERNO['verde_claro']} 0%, #f8fafc 100%);
                padding: 2rem;
                border-radius: 10px;
                border-left: 5px solid {CORES_GOVERNO['verde_primario']};
                margin: 1rem 0;
            }}
            
            .reveal .controls {{
                color: {CORES_GOVERNO['verde_primario']};
            }}
            
            .reveal .progress {{
                color: {CORES_GOVERNO['verde_primario']};
            }}
            .reveal p {{    
                font-size: 1.2rem;
                line-height: 1.6;
            }}
        </style>
    </head>
    <body>
        <div class="reveal">
            <div class="slides">
                <!-- Slide 1: Título -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <div class="title-slide">
                        <div class="logo-container">
                            <img src="{LOGO_SESA}" alt="Logo SESA" class="logo-apresentacao">
                        </div>
                        <h1>Relatório de Performance Digital</h1>
                        <h2>SESA 2025</h2>
                        <p>Secretaria da Saúde do Ceará</p>
                        <small>Análise de Métricas de Comunicação Digital • {datetime.now().strftime('%B %Y')}</small>
                    </div>
                </section>

                <!-- Slide 2: Visão Geral -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Visão Geral do Período</h3>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">{stats.get('total_registros', len(dados['processados']))}</div>
                            <div class="stat-label">Total de Pautas Publicadas</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{stats.get('total_views', '271K')}</div>
                            <div class="stat-label">Visualizações Totais</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{stats.get('registros_vinculados', '213')}</div>
                            <div class="stat-label">Pautas com Metadata</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{stats.get('taxa_vinculacao', '23.2')}%</div>
                            <div class="stat-label">Taxa de Classificação</div>
                        </div>
                    </div>
                    <p><span class="highlight">Período:</span> Análise completa das publicações digitais da SESA durante todo o ano de 2025.</p>
                </section>

                <!-- Slide 3: Top Pautas Visualizações -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Pautas Mais Visualizadas</h3>
                    <div class="graph-container">
                        <img src="{grafico_top_pautas}"alt="Top 5 Pautas Mais Vistas">
                    </div>
                    <p><span class="highlight">Destaque:</span> As pautas de maior interesse público demonstram a relevância dos temas de saúde para a população cearense.</p>
                </section>

                <!-- Slide 4: Top Pautas Engajamento -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Pautas com Maior Engajamento</h3>
                    <div class="graph-container">
                        <img src="{grafico_top_eventos}" alt="Top 5 Pautas com Mais Engajamento">
                    </div>
                    <p><span class="highlight">Engajamento:</span> Medido através de interações dos usuários, indica o nível de interesse e participação da audiência.</p>
                </section>

                <!-- Slide 5: Performance Temporal -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Visualizações por Mês</h3>
                    <div class="graph-container">
                        <img src="{grafico_mensal}" alt="Visualizações por Mês">
                    </div>
                    <p><span class="highlight">Métrica:</span> Total de visualizações acumuladas por mês de publicação, mostrando a distribuição temporal do engajamento ao longo de 2025.</p>
                </section>

                <!-- Slide 6: Performance por Áreas -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Performance por Áreas da SESA</h3>
                    <div class="graph-container">
                        <img src="{grafico_areas}" alt="Top 5 Áreas por Visualizações">
                    </div>
                    <p><span class="highlight">Oportunidade de Melhoria:</span> É necessário aprimorar a classificação de áreas nas publicações - 76,8% das pautas ainda não possuem área definida, limitando análises mais precisas.</p>
                </section>

                <!-- Slide 7: Insights de Comunicação -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Principais Insights de Comunicação</h3>
                    <div style="font-size: 1.3rem; line-height: 1.8; text-align: left;">
                        <ul>
                            <li><strong>Alto Volume de Publicações:</strong> {len(dados['processados'])} pautas únicas ao longo do ano</li>
                            <li><strong>Engajamento Significativo:</strong> 271K+ visualizações totais</li>
                            <li><strong>Diversidade de Temas:</strong> Cobertura ampla de áreas da saúde pública</li>
                            <li><strong>Interesse Público:</strong> Temas preventivos têm maior alcance</li>
                            <li><strong>Distribuição Equilibrada:</strong> Múltiplas áreas com boa performance</li>
                            <li><strong>Oportunidade de Classificação:</strong> 76,8% das pautas sem área definida</li>
                        </ul>
                    </div>
                </section>

                <!-- Slide 8: Recomendações para Comunicação -->
                <section data-background-image="{FUNDO_INICIAL}" data-background-size="cover">
                    <h3>Recomendações para 2026</h3>
                    <div class="conclusao-box">
                        <h3 style="color: {CORES_GOVERNO['verde_primario']};">Estratégias de Comunicação</h3>
                        <ul style="font-size: 1.2rem; line-height: 1.7; text-align: left;">
                            <li><strong>Fortalecer Temas de Prevenção:</strong> Ampliar cobertura de campanhas preventivas</li>
                            <li><strong>Otimizar Áreas de Menor Alcance:</strong> Identificar oportunidades de crescimento</li>
                            <li><strong>Periodicidade Estratégica:</strong> Aproveitar picos sazonais de interesse</li>
                            <li><strong>Engajamento Ativo:</strong> Promover mais interações com o público</li>
                            <li><strong>Monitoramento Contínuo:</strong> Acompanhar métricas mensalmente</li>
                            <li><strong>Classificação Rigorosa:</strong> Melhorar a categorização das pautas</li>
                        </ul>
                    </div>
                </section>

                <!-- Slide 9: Contato -->
                <section data-background-image="{FUNDO_FINAL}" data-background-size="cover">
                    <div class="title-slide">
                        <div class="logo-container">
                            <img src="{LOGO_SESA}" alt="Logo SESA" class="logo-apresentacao">
                        </div>
                        <h1>Obrigado!</h1>
                        <p>Dúvidas ou sugestões sobre as métricas?</p>
                        <br>
                        <div style="font-size: 1.3rem; line-height: 1.8;">
                            <p>Secretaria da Saúde do Ceará</p>
                            <p>Assessoria de Comunicação</p>
                            <p>www.saude.ce.gov.br</p>
                        </div>
                    </div>
                </section>
            </div>
        </div>

        <script src="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/4.3.1/reveal.min.js"></script>
        <script>
            Reveal.initialize({{
                hash: true,
                controls: true,
                progress: true,
                center: true,
                transition: 'slide',
                backgroundTransition: 'fade',
                // Configurações de navegação
                keyboard: true,
                overview: true,
                touch: true,
                // Plugins
                plugins: []
            }});
            
            // Dados para exportação da apresentação
            const exportData = {gerar_dados_apresentacao_export(dados)};
            
            // Botões de exportação para apresentação
            function addExportButtons() {{
                const exportContainer = document.createElement('div');
                exportContainer.style.cssText = `
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    display: flex;
                    gap: 10px;
                    z-index: 999;
                `;
                
                const buttons = [
                    {{
                        text: '📸 PNG',
                        title: 'Capturar slide atual como PNG',
                        onclick: 'captureCurrentSlide()'
                    }},
                    {{
                        text: '📋 Copiar',
                        title: 'Copiar dados da apresentação',
                        onclick: 'copyPresentationData()'
                    }},
                    {{
                        text: '📄 JSON',
                        title: 'Baixar dados completos',
                        onclick: 'downloadPresentationJSON()'
                    }}
                ];
                
                buttons.forEach(btn => {{
                    const button = document.createElement('button');
                    button.innerHTML = btn.text;
                    button.title = btn.title;
                    button.setAttribute('onclick', btn.onclick);
                    button.style.cssText = `
                        background: rgba(0, 184, 148, 0.9);
                        color: white;
                        border: none;
                        padding: 8px 12px;
                        border-radius: 20px;
                        cursor: pointer;
                        font-size: 12px;
                        font-weight: 600;
                        backdrop-filter: blur(10px);
                        transition: all 0.3s ease;
                    `;
                    button.onmouseover = () => button.style.background = 'rgba(39, 174, 96, 0.9)';
                    button.onmouseout = () => button.style.background = 'rgba(0, 184, 148, 0.9)';
                    exportContainer.appendChild(button);
                }});
                
                document.body.appendChild(exportContainer);
            }}
            
            // Função para capturar slide atual
            async function captureCurrentSlide() {{
                try {{
                    if (typeof html2canvas === 'undefined') {{
                        const script = document.createElement('script');
                        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
                        document.head.appendChild(script);
                        await new Promise((resolve) => {{ script.onload = resolve; }});
                    }}
                    
                    showNotification('Capturando slide...', 'info');
                    
                    const currentSlide = document.querySelector('.reveal .slides section.present') || 
                                       document.querySelector('.reveal .slides section');
                    
                    if (currentSlide) {{
                        const canvas = await html2canvas(currentSlide, {{
                            backgroundColor: '#ffffff',
                            useCORS: true,
                            allowTaint: true,
                            scale: 2,
                            width: 1920,
                            height: 1080
                        }});
                        
                        const link = document.createElement('a');
                        link.download = `slide_sesa_2025_${{Date.now()}}.png`;
                        link.href = canvas.toDataURL('image/png');
                        link.click();
                        
                        showNotification('Slide capturado como PNG!', 'success');
                    }}
                }} catch (error) {{
                    console.error('Erro ao capturar slide:', error);
                    showNotification('Erro ao capturar slide.', 'error');
                }}
            }}
            
            // Função para copiar dados da apresentação
            async function copyPresentationData() {{
                const presentationText = `APRESENTAÇÃO EXECUTIVA SESA 2025
Gerado em: ${{new Date().toLocaleString('pt-BR')}}

INSIGHTS PRINCIPAIS:
• Performance excepcional em engajamento digital
• Crescimento consistente em todas as métricas principais  
• Alta efetividade na comunicação institucional
• ROI positivo em estratégias de conteúdo digital

Para visualização completa dos slides e gráficos interativos, 
acesse a apresentação web completa.`;
                
                try {{
                    await navigator.clipboard.writeText(presentationText);
                    showNotification('Dados da apresentação copiados!', 'success');
                }} catch (err) {{
                    showNotification('Erro ao copiar dados.', 'error');
                }}
            }}
            
            // Função para baixar JSON da apresentação
            function downloadPresentationJSON() {{
                const blob = new Blob([exportData], {{ type: 'application/json' }});
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'apresentacao_sesa_2025_dados.json';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
                
                showNotification('Dados da apresentação baixados!', 'success');
            }}
            
            // Sistema de notificações
            function showNotification(message, type = 'info') {{
                const existingNotifications = document.querySelectorAll('.notification');
                existingNotifications.forEach(n => n.remove());
                
                const notification = document.createElement('div');
                notification.className = `notification notification-${{type}}`;
                notification.textContent = message;
                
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
                
                const colors = {{
                    success: '#00b894',
                    error: '#e74c3c',
                    info: '#fd7900'
                }};
                
                notification.style.backgroundColor = colors[type] || colors.info;
                document.body.appendChild(notification);
                
                setTimeout(() => {{
                    notification.style.opacity = '1';
                }}, 100);
                
                setTimeout(() => {{
                    notification.style.opacity = '0';
                    setTimeout(() => {{
                        if (notification.parentNode) {{
                            notification.remove();
                        }}
                    }}, 300);
                }}, 3000);
            }}
            
            // Adiciona botões quando a apresentação estiver carregada
            Reveal.on('ready', () => {{
                addExportButtons();
            }});
        </script>
    </body>
    </html>
    """
    
    return html

def main():
    """Função principal"""
    print("GERANDO APRESENTAÇÃO SESA 2025")
    print("=" * 50)
    
    # Carrega dados
    dados, stats_text = carregar_dados()
    
    if not dados:
        print("Erro: Não foi possível carregar os dados. Execute primeiro o ETL.")
        return
    
    # Gera apresentação
    print("Gerando apresentação reveal.js...")
    html_content = gerar_reveal_js(dados, stats_text)
    
    # Salva arquivo
    ano = 2025
    caminho = f"/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/apresentacao_relatorio_ascom_sesa_{ano}.html"
    
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Apresentação salva em: {caminho}")
    print("Para visualizar, abra o arquivo no navegador")
    print("\nAPRESENTAÇÃO GERADA COM SUCESSO!")
    print("=" * 50)

if __name__ == "__main__":
    main()