#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
from datetime import datetime
import os

def carregar_dados():
    """Carrega todos os dados processados"""
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    dados = {}
    
    try:
        # Dataset principal
        dados['dataset'] = pd.read_csv(f"{base_path}dados_processados.csv")
        
        # Rankings
        dados['ranking_mais_vistas'] = pd.read_csv(f"{base_path}ranking_mais_vistas.csv")
        dados['ranking_mais_eventos'] = pd.read_csv(f"{base_path}ranking_mais_eventos.csv")
        dados['ranking_mais_engajamento'] = pd.read_csv(f"{base_path}ranking_mais_engajamento.csv")
        
        # Análises
        dados['analise_por_mes'] = pd.read_csv(f"{base_path}analise_por_mes.csv")
        dados['analise_por_area'] = pd.read_csv(f"{base_path}analise_por_area.csv")
        
        try:
            dados['analise_por_reporter'] = pd.read_csv(f"{base_path}analise_por_reporter.csv")
        except FileNotFoundError:
            dados['analise_por_reporter'] = pd.DataFrame()
        
        # Estatísticas
        dados['stats'] = pd.read_csv(f"{base_path}estatisticas_gerais.csv").iloc[0]
        
        print("Dados carregados com sucesso")
        return dados
        
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return None

def gerar_conteudo_relatorio_apenas(dados):
    """Gera apenas o conteúdo do relatório para injeção"""
    
    stats = dados['stats']
    
    # Extração de estatísticas
    total_pautas = "0"
    total_views = "0"
    total_eventos = "0"
    taxa_vinc = "0"
    
    for linha in stats.split('\n'):
        if 'Total de pautas' in linha:
            import re
            match = re.search(r'(\d+)', linha)
            total_pautas = match.group(1) if match else "0"
        elif 'Total de visualizações' in linha:
            match = re.search(r'(\d+)', linha)
            total_views = match.group(1) if match else "0"
        elif 'Total de eventos' in linha:
            match = re.search(r'(\d+)', linha)
            total_eventos = match.group(1) if match else "0"
        elif 'Taxa de vinculação' in linha:
            match = re.search(r'(\d+(?:\.\d+)?)%', linha)
            taxa_vinc = match.group(1) if match else "0"
    
    conteudo = f'''
    <div class="container" style="max-width: 1000px; margin: 0 auto; padding: 2rem;">
        <h2 style="text-align: center; margin-bottom: 2rem; color: rgb(70,85,100); font-weight: 600;">Relatório Detalhado</h2>
        
        <div style="background: linear-gradient(135deg, #00b894 0%, #27ae60 100%); color: white; padding: 2rem; border-radius: 15px; margin-bottom: 2rem; text-align: center;">
            <h3 style="margin-bottom: 1rem;">Resumo Executivo</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px;">
                    <div style="font-size: 2rem; font-weight: bold;">{total_pautas}</div>
                    <div>Pautas Analisadas</div>
                </div>
                <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px;">
                    <div style="font-size: 2rem; font-weight: bold;">{int(total_views):,}</div>
                    <div>Total de Visualizações</div>
                </div>
                <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px;">
                    <div style="font-size: 2rem; font-weight: bold;">{int(total_eventos):,}</div>
                    <div>Total de Eventos</div>
                </div>
                <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px;">
                    <div style="font-size: 2rem; font-weight: bold;">{taxa_vinc}%</div>
                    <div>Taxa de Vinculação</div>
                </div>
            </div>
        </div>
        
        <div style="background: white; padding: 2rem; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
            <h3 style="color: rgb(70,85,100); margin-bottom: 1rem;">Análise de Performance</h3>
            <p style="line-height: 1.6; color: rgb(70,85,100);">O relatório apresenta um panorama completo da comunicação digital da SESA em 2025. Os dados revelam o engajamento do público com o conteúdo publicado e fornecem insights valiosos para otimização da estratégia de comunicação.</p>
            
            <h4 style="color: #fd7900; margin: 1.5rem 0 0.5rem 0;">Principais Insights:</h4>
            <ul style="color: rgb(70,85,100); line-height: 1.8;">
                <li>Performance geral das publicações digitais</li>
                <li>Engajamento por tipo de conteúdo</li>
                <li>Análise temporal de publicações</li>
                <li>Efetividade por área de atuação</li>
            </ul>
        </div>
    </div>
    '''
    
    return conteudo

def gerar_html_relatorio(dados):
    """Gera o relatório HTML com identidade visual do governo"""
    
    stats = dados['stats']
    
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Relatório de Performance SESA 2025</title>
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
                background-color: var(--background);
                color: var(--text-color);
                line-height: 1.6;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background: var(--white);
                min-height: 100vh;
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
                filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));            }}
            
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
                background: var(--light-blue);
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
                position: relative;
            }}
            
            .section-subtitle {{
                color: var(--text-color);
                margin: 1.5rem 0;
                font-size: 1.3rem;
                font-weight: 500;
                border-left: 4px solid var(--primary-green);
                padding-left: 1rem;
            }}
            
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
            
            .title-link {{
                color: var(--primary-green);
                text-decoration: none;
                transition: color 0.2s ease;
            }}
            
            .title-link:hover {{
                color: var(--secondary-green);
                text-decoration: underline;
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
            
            .date-cell {{
                color: var(--text-light);
                font-size: 0.9rem;
                text-align: center;
                white-space: nowrap;
            }}
            
            .area-cell {{
                color: var(--text-color);
                font-size: 0.9rem;
                max-width: 150px;
                font-weight: 500;
            }}
            
            .reporter-cell {{
                color: var(--text-light);
                font-size: 0.9rem;
                font-style: italic;
                max-width: 150px;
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
            
            .footer {{
                background: var(--primary-green);
                color: var(--white);
                padding: 2rem;
                text-align: center;
            }}
            
            .footer p {{
                margin: 0.5rem 0;
                opacity: 0.9;
            }}
            
            @media (max-width: 768px) {{
                .header h1 {{
                    font-size: 2rem;
                }}
                
                .stats-grid {{
                    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
                    gap: 1rem;
                    padding: 1.5rem;
                }}
                
                .section {{
                    padding: 2rem 1rem;
                }}
                
                .data-table {{
                    font-size: 0.85rem;
                }}
                
                .data-table th,
                .data-table td {{
                    padding: 0.5rem 0.4rem;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="header-logo">
                    <img src="https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png" alt="Secretaria da Saúde do Ceará" style="height: 80px; width: auto;">
                </div>
                <div class="header-content">
                    <h1>Relatório de Performance 2025</h1>
                    <div class="subtitle">Histórico Completo do Site • Período: 01/01/2025 a 31/12/2025</div>
                    <div class="subtitle">Análise de Dados • Gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}</div>
                    <div class="subtitle">Fonte: Google Analytics + Base de Conteúdo</div>
                </div>
            </div>
            
            <div class="section" style="padding: 1.5rem 2rem; background: var(--light-green); border-bottom: 1px solid var(--border);">
                <h2 class="section-title" style="margin-bottom: 1rem; text-align: center; font-size: 1.6rem;">
                    Estatísticas Históricas Completas do Portal da Saúde
                </h2>
                <p style="text-align: center; color: var(--text-light); font-size: 1.1rem; margin: 0;">
                    Dados acumulados desde o início do portal até 31/12/2025 • Histórico completo de performance
                </p>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_pautas']):,}</span>
                    <div class="stat-label">Pautas no Histórico</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_visualizacoes']):,}</span>
                    <div class="stat-label">Visualizações Históricas</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_usuarios']):,}</span>
                    <div class="stat-label">Usuários do Site</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{int(stats['total_eventos']):,}</span>
                    <div class="stat-label">Interações Registradas</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['taxa_vinculacao']:.1f}%</span>
                    <div class="stat-label">Taxa Vinculação</div>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['tempo_medio_engajamento']:.0f}s</span>
                    <div class="stat-label">Tempo Médio Engajamento</div>
                </div>
            </div>
    """
    
    # Seção Rankings
    html += """
            <div class="section">
                <h2 class="section-title">Rankings de Performance</h2>
    """
    
    # Top 10 Mais Vistas
    html += """
                <h3 class="section-subtitle">Top 10 Pautas Mais Vistas</h3>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Pauta</th>
                                <th>Visualizações</th>
                                <th>Usuários</th>
                                <th>Data</th>
                                <th>Área</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    for i, (_, row) in enumerate(dados['ranking_mais_vistas'].head(10).iterrows(), 1):
        rank_class = "rank-number top-3" if i <= 3 else "rank-number"
        
        if pd.notna(row.get('url_completa')) and row['url_completa'] != '':
            titulo_html = f'<a href="{row["url_completa"]}" target="_blank" class="title-link">{row["titulo"]}</a>'
        else:
            titulo_html = row['titulo']
        
        area = row.get('area', 'Não informado')
        if area == '-' or pd.isna(area):
            area = 'Não informado'
        
        html += f"""
                            <tr>
                                <td><span class="{rank_class}">{i}</span></td>
                                <td class="title-cell">{titulo_html}</td>
                                <td class="number-cell">{int(row['visualizacoes']):,}</td>
                                <td class="number-cell">{int(row['usuarios_ativos']):,}</td>
                                <td class="date-cell">{row['data_publicacao']}</td>
                                <td class="area-cell">{area}</td>
                            </tr>
        """
    
    html += """
                        </tbody>
                    </table>
                </div>
    """
    
    # Top 10 Mais Eventos
    html += """
                <h3 class="section-subtitle">Top 10 Pautas com Mais Interações</h3>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Pauta</th>
                                <th>Eventos</th>
                                <th>Visualizações</th>
                                <th>Data</th>
                                <th>Área</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    for i, (_, row) in enumerate(dados['ranking_mais_eventos'].head(10).iterrows(), 1):
        rank_class = "rank-number top-3" if i <= 3 else "rank-number"
        
        if pd.notna(row.get('url_completa')) and row['url_completa'] != '':
            titulo_html = f'<a href="{row["url_completa"]}" target="_blank" class="title-link">{row["titulo"]}</a>'
        else:
            titulo_html = row['titulo']
        
        area = row.get('area', 'Não informado')
        if area == '-' or pd.isna(area):
            area = 'Não informado'
        
        html += f"""
                            <tr>
                                <td><span class="{rank_class}">{i}</span></td>
                                <td class="title-cell">{titulo_html}</td>
                                <td class="number-cell events">{int(row['eventos']):,}</td>
                                <td class="number-cell">{int(row['visualizacoes']):,}</td>
                                <td class="date-cell">{row['data_publicacao']}</td>
                                <td class="area-cell">{area}</td>
                            </tr>
        """
    
    html += """
                        </tbody>
                    </table>
                </div>
            </div>
    """
    
    # Seção Análise Temporal
    html += """
            <div class="section">
                <h2 class="section-title">Análise Temporal</h2>
                
                <!-- Publicações por Mês - Largura Total -->
                <div class="chart-card" style="margin-bottom: 2rem;">
                    <div class="chart-header">Publicações por Mês</div>
                    <div class="chart-content">
    """
    
    for _, row in dados['analise_por_mes'].iterrows():
        html += f"""
                        <div class="chart-item">
                            <div class="chart-label">{row['nome_mes']}</div>
                            <div class="chart-values">
                                <span>{int(row['total_publicacoes'])} pautas</span>
                                <span>{int(row['total_views']):,} views</span>
                            </div>
                        </div>
        """
    
    html += """
                    </div>
                </div>
                
                <!-- Análise Completa por Áreas - Largura Total -->
                <div class="chart-card">
                    <div class="chart-header">Análise Completa por Áreas</div>
                    <div class="chart-content">
    """
    
    for _, row in dados['analise_por_area'].iterrows():
        area = row['area']
        if area == '-' or pd.isna(area):
            area = 'Não informado'
        
        html += f"""
                            <div class="chart-item">
                                <div class="chart-label">{area[:25]}</div>
                                <div class="chart-values">
                                    <span>{int(row['total_publicacoes'])} pautas</span>
                                    <span>{int(row['total_views']):,} views</span>
                                </div>
                            </div>
        """
    
    html += """
                    </div>
                </div>
            </div>
    """
    
    # Seção Top 10 Histórico + Análise por Reporter
    html += """
            <div class="section">
                <h2 class="section-title">Top 10 Histórico + Análise por Reporter</h2>
                <div class="chart-grid">
    """
    
    # Top 10 Matérias de Todos os Tempos
    html += """
                    <div class="chart-card" style="grid-column: 1 / -1;">
                        <div class="chart-header">Top 10 Matérias Mais Vistas de Todos os Tempos</div>
                        <div class="chart-content">
                            <div class="table-container">
                                <table class="data-table">
                                    <thead>
                                        <tr>
                                            <th>Rank</th>
                                            <th>Pauta</th>
                                            <th>Visualizações</th>
                                            <th>Usuários</th>
                                            <th>Data</th>
                                        </tr>
                                    </thead>
                                    <tbody>
    """
    
    # Top 10 das mais vistas de todos os tempos
    for i, (_, row) in enumerate(dados['ranking_mais_vistas'].head(10).iterrows(), 1):
        rank_class = "rank-number top-3" if i <= 3 else "rank-number"
        
        if pd.notna(row.get('url_completa')) and row['url_completa'] != '':
            titulo_html = f'<a href="{row["url_completa"]}" target="_blank" class="title-link">{row["titulo"]}</a>'
        else:
            titulo_html = row['titulo']
        
        html += f"""
                                        <tr>
                                            <td><span class="{rank_class}">{i}</span></td>
                                            <td class="title-cell">{titulo_html}</td>
                                            <td class="number-cell">{int(row['visualizacoes']):,}</td>
                                            <td class="number-cell">{int(row['usuarios_ativos']):,}</td>
                                            <td class="date-cell">{row['data_publicacao']}</td>
                                        </tr>
        """
    
    html += """
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
    """
    
    # Análise por Reporter (se disponível)
    if not dados['analise_por_reporter'].empty:
        html += """
                    </div>
                </div>
            </div>
            
            <div class="section">
                <h2 class="section-title">Análise por Reporter</h2>
                <div class="chart-grid">
                    <div class="chart-card">
                        <div class="chart-header">Histórico Completo - Top Reporters</div>
                        <div class="chart-content">
        """
        
        for _, row in dados['analise_por_reporter'].head(12).iterrows():
            reporter = row['reporter']
            if reporter == '-' or pd.isna(reporter):
                reporter = 'Não informado'
            
            html += f"""
                            <div class="chart-item">
                                <div class="chart-label">{reporter[:35]}</div>
                                <div class="chart-values">
                                    <span>{int(row['total_publicacoes'])} pautas</span>
                                    <span>{int(row['total_views']):,} views</span>
                                </div>
                            </div>
            """
        
        html += """
                        </div>
                    </div>
        """
        
        # Top Reporters em 2025 com Views por Pauta (mesmo estilo)
        html += """
                    <div class="chart-card">
                        <div class="chart-header">Top 10 Reporters em 2025</div>
                        <div class="chart-content">
        """
        
        # Top 10 reporters de 2025 com views por pauta
        for _, row in dados['analise_por_reporter'].head(10).iterrows():
            reporter = row['reporter']
            if reporter == '-' or pd.isna(reporter):
                reporter = 'Não informado'
            
            views_por_pauta = row.get('views_por_pauta', 0)
            
            html += f"""
                            <div class="chart-item">
                                <div class="chart-label">{reporter[:35]}</div>
                                <div class="chart-values">
                                    <span>{int(row['total_publicacoes'])} pautas</span>
                                    <span>{int(row['total_views']):,} views</span>
                                    <span style="color: var(--accent-orange); font-weight: 600;">{views_por_pauta:.1f} v/p</span>
                                </div>
                            </div>
            """
        
        html += """
                        </div>
                    </div>
                </div>
            </div>
    """
    
    html += """
                </div>
            </div>
    """
    
    html += f"""
            <div class="footer">
                <p>Relatório gerado automaticamente pelo Sistema ETL SESA 2025</p>
                <p>Histórico Completo: 01/01/2025 a 31/12/2025 • Google Analytics + Base de Conteúdo</p>
                <p>{int(stats['total_pautas']):,} pautas analisadas • {int(stats['total_visualizacoes']):,} visualizações • {int(stats['total_eventos']):,} interações</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html

def main():
    """Gera o relatório HTML"""
    print("INICIANDO GERAÇÃO DO RELATÓRIO HTML")
    print("=" * 50)
    
    # Carrega dados
    dados = carregar_dados()
    if dados is None:
        print("Erro: não foi possível carregar os dados")
        return
    
    # Gera HTML
    print("Gerando relatório HTML...")
    html_content = gerar_html_relatorio(dados)
    
    # Salva arquivo
    ano = 2025
    caminho = f"/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/relatorio_ascom_sesa_{ano}.html"
    
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Relatório HTML salvo em: {caminho}")
    print(f"Para visualizar: file://{os.path.abspath(caminho)}")
    print("\nRELATÓRIO HTML GERADO COM SUCESSO!")
    print("=" * 50)

if __name__ == "__main__":
    main()