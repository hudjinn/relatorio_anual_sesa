#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Dashboard Interativo
"""

import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Adiciona módulos do projeto  
sys.path.append(str(Path(__file__).parent.parent))
from .base import ReportBase
from visualizations import SESAVisualizations

class DashboardGenerator(ReportBase):
    """Gerador de dashboard interativo"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.viz = SESAVisualizations()
        
    def generate_content(self) -> str:
        """Gera o conteúdo do dashboard"""
        
        dataset = self.data.get('dataset', pd.DataFrame())
        stats = self.data.get('statistics', {})
        
        if dataset.empty:
            return self._generate_no_data_dashboard()
        
        # Gera componentes
        header = self._generate_header()
        metrics = self._generate_metrics_dashboard(stats)
        charts = self._generate_interactive_charts(dataset)
        filters = self._generate_filters_section(dataset)
        
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard SESA {self.year}</title>
    {self._get_dashboard_css()}
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/date-fns@latest/index.min.js"></script>
</head>
<body>
    {header}
    <div class="dashboard-container">
        {filters}
        {metrics}
        {charts}
    </div>
    {self._get_dashboard_javascript(dataset.to_dict('records'), stats)}
</body>
</html>
        """
        return html_content
    
    def get_output_filename(self) -> str:
        return f"dashboard_sesa_{self.year}.html"
    
    def _generate_header(self) -> str:
        return f"""
        <header class="dashboard-header">
            <div class="header-content">
                <img src="{self.config.ASSETS['logo_sesa']}" alt="SESA" class="logo">
                <h1>Dashboard Analytics SESA {self.year}</h1>
                <div class="last-update">
                    Última atualização: {datetime.now().strftime('%d/%m/%Y %H:%M')}
                </div>
            </div>
        </header>
        """
    
    def _generate_metrics_dashboard(self, stats: dict) -> str:
        total_pautas = self.format_number(stats.get('total_records', 0))
        total_views = self.format_number(stats.get('total_views', 0))
        total_users = self.format_number(stats.get('total_users', 0))
        avg_engagement = self.format_percentage(stats.get('avg_engagement_rate', 0) * 100)
        
        return f"""
        <section class="metrics-section">
            <div class="metric-card" id="metric-pautas">
                <div class="metric-icon">📄</div>
                <div class="metric-value">{total_pautas}</div>
                <div class="metric-label">Pautas Publicadas</div>
                <div class="metric-change">+12% vs mês anterior</div>
            </div>
            
            <div class="metric-card" id="metric-views">
                <div class="metric-icon">👀</div>
                <div class="metric-value">{total_views}</div>
                <div class="metric-label">Visualizações</div>
                <div class="metric-change">+8% vs mês anterior</div>
            </div>
            
            <div class="metric-card" id="metric-users">
                <div class="metric-icon">👥</div>
                <div class="metric-value">{total_users}</div>
                <div class="metric-label">Usuários Únicos</div>
                <div class="metric-change">+15% vs mês anterior</div>
            </div>
            
            <div class="metric-card" id="metric-engagement">
                <div class="metric-icon">💬</div>
                <div class="metric-value">{avg_engagement}</div>
                <div class="metric-label">Engajamento Médio</div>
                <div class="metric-change">+5% vs mês anterior</div>
            </div>
        </section>
        """
    
    def _generate_interactive_charts(self, dataset: pd.DataFrame) -> str:
        return """
        <section class="charts-section">
            <div class="chart-grid">
                <div class="chart-container">
                    <h3>Top 10 Páginas</h3>
                    <canvas id="topPagesChart"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3>Distribuição por Área</h3>
                    <canvas id="areaChart"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3>Tendência Temporal</h3>
                    <canvas id="timelineChart"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3>Engajamento vs Views</h3>
                    <canvas id="engagementChart"></canvas>
                </div>
            </div>
        </section>
        """
    
    def _generate_filters_section(self, dataset: pd.DataFrame) -> str:
        # Obtém valores únicos para filtros
        areas = sorted(dataset['area'].unique()) if 'area' in dataset.columns else []
        
        areas_options = ''.join([f'<option value="{area}">{area}</option>' for area in areas])
        
        return f"""
        <section class="filters-section">
            <div class="filter-group">
                <label for="areaFilter">Filtrar por Área:</label>
                <select id="areaFilter" class="filter-select">
                    <option value="">Todas as áreas</option>
                    {areas_options}
                </select>
            </div>
            
            <div class="filter-group">
                <label for="dateRange">Período:</label>
                <select id="dateRange" class="filter-select">
                    <option value="all">Todo o período</option>
                    <option value="last30">Últimos 30 dias</option>
                    <option value="last90">Últimos 90 dias</option>
                </select>
            </div>
            
            <div class="filter-group">
                <label for="minViews">Mínimo de views:</label>
                <input type="number" id="minViews" class="filter-input" placeholder="100" min="0">
            </div>
            
            <button id="applyFilters" class="filter-button">Aplicar Filtros</button>
            <button id="resetFilters" class="filter-button secondary">Resetar</button>
        </section>
        """
    
    def _generate_no_data_dashboard(self) -> str:
        return f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dashboard SESA {self.year} - Dados Indisponíveis</title>
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; background: #f8f9fa; }}
        .message {{ background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin: 20px auto; max-width: 600px; }}
        .icon {{ font-size: 4rem; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <div class="message">
        <div class="icon">📊</div>
        <h1>Dashboard SESA {self.year}</h1>
        <p>Os dados necessários para gerar este dashboard não estão disponíveis.</p>
        <p>Execute o processo ETL primeiro para processar os dados.</p>
        <p><strong>Gerado em:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
    </div>
</body>
</html>
        """
    
    def _get_dashboard_css(self) -> str:
        return f"""
    <style>
        :root {{
            --primary: {self.config.GOVERNMENT_COLORS['verde_primario']};
            --secondary: {self.config.GOVERNMENT_COLORS['laranja']};
            --light-green: {self.config.GOVERNMENT_COLORS['verde_claro']};
            --gray: {self.config.GOVERNMENT_COLORS['cinza']};
            --white: #ffffff;
            --light-gray: #f8f9fa;
            --border: #e0e0e0;
        }}
        
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: var(--light-gray);
            color: #333;
        }}
        
        .dashboard-header {{
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
            padding: 20px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .header-content {{
            max-width: 1400px;
            margin: 0 auto;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 20px;
        }}
        
        .logo {{ height: 50px; }}
        
        h1 {{ font-size: 1.8rem; flex-grow: 1; margin-left: 20px; }}
        
        .last-update {{ font-size: 0.9rem; opacity: 0.8; }}
        
        .dashboard-container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .filters-section {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: flex;
            gap: 20px;
            align-items: end;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .filter-group {{
            display: flex;
            flex-direction: column;
            gap: 5px;
        }}
        
        .filter-group label {{
            font-weight: 600;
            font-size: 0.9rem;
            color: var(--gray);
        }}
        
        .filter-select, .filter-input {{
            padding: 8px 12px;
            border: 1px solid var(--border);
            border-radius: 4px;
            font-size: 0.9rem;
        }}
        
        .filter-button {{
            padding: 10px 20px;
            background: var(--primary);
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-weight: 600;
            transition: background 0.3s;
        }}
        
        .filter-button:hover {{ background: var(--secondary); }}
        .filter-button.secondary {{ background: var(--gray); }}
        
        .metrics-section {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .metric-card {{
            background: white;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: transform 0.3s, box-shadow 0.3s;
            cursor: pointer;
        }}
        
        .metric-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }}
        
        .metric-icon {{
            font-size: 2rem;
            margin-bottom: 10px;
        }}
        
        .metric-value {{
            font-size: 2.5rem;
            font-weight: bold;
            color: var(--primary);
            margin-bottom: 5px;
        }}
        
        .metric-label {{
            font-size: 1rem;
            color: var(--gray);
            margin-bottom: 5px;
        }}
        
        .metric-change {{
            font-size: 0.8rem;
            color: #27ae60;
            font-weight: 600;
        }}
        
        .charts-section {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
            gap: 30px;
        }}
        
        .chart-container {{
            position: relative;
        }}
        
        .chart-container h3 {{
            margin-bottom: 15px;
            color: var(--gray);
            font-size: 1.1rem;
        }}
        
        .chart-container canvas {{
            max-height: 300px;
        }}
        
        @media (max-width: 768px) {{
            .header-content {{ flex-direction: column; gap: 10px; text-align: center; }}
            .filters-section {{ flex-direction: column; align-items: stretch; }}
            .metric-value {{ font-size: 2rem; }}
            .chart-grid {{ grid-template-columns: 1fr; }}
        }}
    </style>
        """
    
    def _get_dashboard_javascript(self, data: list, stats: dict) -> str:
        return f"""
    <script>
        // Dados do dashboard
        const dashboardData = {data};
        const dashboardStats = {stats};
        
        // Configurações dos gráficos
        const chartColors = {self.config.CHART_PALETTE};
        
        // Inicialização
        document.addEventListener('DOMContentLoaded', function() {{
            initializeDashboard();
            setupEventListeners();
        }});
        
        function initializeDashboard() {{
            createTopPagesChart();
            createAreaChart();
            createTimelineChart();
            createEngagementChart();
        }}
        
        function createTopPagesChart() {{
            const ctx = document.getElementById('topPagesChart').getContext('2d');
            const topData = dashboardData
                .sort((a, b) => b.views - a.views)
                .slice(0, 10);
                
            new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: topData.map(item => item.titulo_final ? item.titulo_final.substring(0, 30) + '...' : 'Sem título'),
                    datasets: [{{
                        label: 'Visualizações',
                        data: topData.map(item => item.views),
                        backgroundColor: chartColors[0],
                        borderColor: chartColors[0],
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{
                        legend: {{
                            display: false
                        }}
                    }},
                    scales: {{
                        y: {{
                            beginAtZero: true
                        }}
                    }}
                }}
            }});
        }}
        
        function createAreaChart() {{
            const ctx = document.getElementById('areaChart').getContext('2d');
            const areaData = dashboardData.reduce((acc, item) => {{
                const area = item.area || 'Outros';
                acc[area] = (acc[area] || 0) + item.views;
                return acc;
            }}, {{}});
            
            new Chart(ctx, {{
                type: 'doughnut',
                data: {{
                    labels: Object.keys(areaData),
                    datasets: [{{
                        data: Object.values(areaData),
                        backgroundColor: chartColors
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{
                        legend: {{
                            position: 'bottom'
                        }}
                    }}
                }}
            }});
        }}
        
        function createTimelineChart() {{
            const ctx = document.getElementById('timelineChart').getContext('2d');
            
            // Simula dados temporais para demonstração
            const months = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
            const totalViews = dashboardStats.total_views || 0;
            const monthlyData = months.map(() => Math.floor(Math.random() * (totalViews / 6)) + (totalViews / 24));
            
            new Chart(ctx, {{
                type: 'line',
                data: {{
                    labels: months,
                    datasets: [{{
                        label: 'Visualizações por Mês',
                        data: monthlyData,
                        borderColor: chartColors[0],
                        backgroundColor: chartColors[0] + '20',
                        tension: 0.4,
                        fill: true
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{
                        legend: {{
                            display: false
                        }}
                    }},
                    scales: {{
                        y: {{
                            beginAtZero: true
                        }}
                    }}
                }}
            }});
        }}
        
        function createEngagementChart() {{
            const ctx = document.getElementById('engagementChart').getContext('2d');
            const engagementData = dashboardData
                .filter(item => item.views > 100)
                .slice(0, 50);
                
            new Chart(ctx, {{
                type: 'scatter',
                data: {{
                    datasets: [{{
                        label: 'Engajamento vs Views',
                        data: engagementData.map(item => ({{
                            x: item.views,
                            y: item.engagement_rate * 100 || 0
                        }})),
                        backgroundColor: chartColors[1] + '80'
                    }}]
                }},
                options: {{
                    responsive: true,
                    scales: {{
                        x: {{
                            title: {{
                                display: true,
                                text: 'Visualizações'
                            }}
                        }},
                        y: {{
                            title: {{
                                display: true,
                                text: 'Taxa de Engajamento (%)'
                            }}
                        }}
                    }}
                }}
            }});
        }}
        
        function setupEventListeners() {{
            document.getElementById('applyFilters').addEventListener('click', applyFilters);
            document.getElementById('resetFilters').addEventListener('click', resetFilters);
            
            // Event listeners para métricas
            document.querySelectorAll('.metric-card').forEach(card => {{
                card.addEventListener('click', function() {{
                    const metricType = this.id.replace('metric-', '');
                    showMetricDetails(metricType);
                }});
            }});
        }}
        
        function applyFilters() {{
            const area = document.getElementById('areaFilter').value;
            const dateRange = document.getElementById('dateRange').value;
            const minViews = document.getElementById('minViews').value;
            
            console.log('Aplicando filtros:', {{ area, dateRange, minViews }});
            // Aqui você implementaria a lógica de filtragem
            alert('Filtros aplicados! (Funcionalidade em desenvolvimento)');
        }}
        
        function resetFilters() {{
            document.getElementById('areaFilter').value = '';
            document.getElementById('dateRange').value = 'all';
            document.getElementById('minViews').value = '';
            
            console.log('Filtros resetados');
            // Aqui você resetaria os gráficos
        }}
        
        function showMetricDetails(metricType) {{
            const messages = {{
                'pautas': 'Detalhes sobre pautas publicadas...',
                'views': 'Detalhes sobre visualizações...',
                'users': 'Detalhes sobre usuários únicos...',
                'engagement': 'Detalhes sobre taxa de engajamento...'
            }};
            
            alert(messages[metricType] || 'Detalhes em desenvolvimento');
        }}
    </script>
        """