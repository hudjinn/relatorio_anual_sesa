#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Relatório HTML Completo
"""

import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Adiciona módulos do projeto
sys.path.append(str(Path(__file__).parent.parent))
from .base import ReportBase
from visualizations import SESAVisualizations

class ReportGenerator(ReportBase):
    """Gerador do relatório HTML principal"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.viz = SESAVisualizations()
        
    def generate_content(self) -> str:
        """Gera o conteúdo completo do relatório HTML"""
        
        # Obtém dados necessários
        dataset = self.data.get('dataset', pd.DataFrame())
        stats = self.data.get('statistics', {})
        
        if dataset.empty:
            return self._generate_no_data_report()
        
        # Gera seções do relatório
        header = self._generate_header()
        summary = self._generate_executive_summary(stats)
        charts = self._generate_charts_section(dataset)
        rankings = self._generate_rankings_section()
        analysis = self._generate_analysis_section()
        footer = self._generate_footer()
        
        # Combina tudo
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Comunicação SESA {self.year}</title>
    {self._get_css_styles()}
</head>
<body>
    {header}
    <main class="container">
        {summary}
        {charts}
        {rankings}
        {analysis}
    </main>
    {footer}
    {self._get_javascript()}
</body>
</html>
"""
        return html_content
    
    def get_output_filename(self) -> str:
        """Nome do arquivo de saída"""
        return f"relatorio_ascom_sesa_{self.year}.html"
    
    def _generate_header(self) -> str:
        """Gera cabeçalho do relatório"""
        return f"""
        <header class="report-header">
            <div class="header-content">
                <div class="logo-section">
                    <img src="{self.config.ASSETS['logo_sesa']}" alt="SESA" class="logo">
                </div>
                <div class="title-section">
                    <h1>Relatório de Comunicação Digital</h1>
                    <h2>Secretaria da Saúde do Ceará</h2>
                    <p class="period">Período de Análise: {self.year}</p>
                    <p class="generated-date">Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
                </div>
            </div>
        </header>
        """
    
    def _generate_executive_summary(self, stats: dict) -> str:
        """Gera resumo executivo"""
        total_pautas = self.format_number(stats.get('total_records', 0))
        total_views = self.format_number(stats.get('total_views', 0))
        total_users = self.format_number(stats.get('total_users', 0))
        avg_engagement = self.format_percentage(stats.get('avg_engagement_rate', 0) * 100)
        
        return f"""
        <section class="executive-summary">
            <h2>Resumo Executivo</h2>
            <div class="summary-cards">
                <div class="metric-card">
                    <div class="metric-number">{total_pautas}</div>
                    <div class="metric-label">Pautas Publicadas</div>
                </div>
                <div class="metric-card">
                    <div class="metric-number">{total_views}</div>
                    <div class="metric-label">Visualizações Totais</div>
                </div>
                <div class="metric-card">
                    <div class="metric-number">{total_users}</div>
                    <div class="metric-label">Usuários Únicos</div>
                </div>
                <div class="metric-card">
                    <div class="metric-number">{avg_engagement}</div>
                    <div class="metric-label">Taxa de Engajamento Média</div>
                </div>
            </div>
        </section>
        """
    
    def _generate_charts_section(self, dataset: pd.DataFrame) -> str:
        """Gera seção de gráficos"""
        
        # Gera gráficos
        top_pages_chart = self.viz.create_top_pages_chart(dataset)
        area_chart = self.viz.create_area_distribution_chart(dataset)
        engagement_chart = self.viz.create_engagement_chart(dataset)
        wordcloud = self.viz.create_wordcloud(dataset)
        
        return f"""
        <section class="charts-section">
            <h2>Análise Visual</h2>
            
            <div class="chart-container">
                <h3>Páginas Mais Visitadas</h3>
                <img src="{top_pages_chart}" alt="Top Páginas" class="chart-image">
            </div>
            
            <div class="chart-container">
                <h3>Distribuição por Área</h3>
                <img src="{area_chart}" alt="Distribuição por Área" class="chart-image">
            </div>
            
            <div class="chart-container">
                <h3>Análise de Engajamento</h3>
                <img src="{engagement_chart}" alt="Engajamento" class="chart-image">
            </div>
            
            <div class="chart-container">
                <h3>Palavras Mais Frequentes</h3>
                <img src="{wordcloud}" alt="WordCloud" class="chart-image">
            </div>
        </section>
        """
    
    def _generate_rankings_section(self) -> str:
        """Gera seção de rankings"""
        
        rankings_html = """
        <section class="rankings-section">
            <h2>Rankings de Performance</h2>
        """
        
        # Ranking de visualizações
        views_ranking = self.data.get('ranking_views', pd.DataFrame())
        if not views_ranking.empty:
            rankings_html += self._create_ranking_table(
                views_ranking.head(10), 
                "Páginas Mais Visitadas", 
                ['titulo_final', 'views', 'users']
            )
        
        # Ranking de engajamento
        engagement_ranking = self.data.get('ranking_engagement', pd.DataFrame())
        if not engagement_ranking.empty:
            rankings_html += self._create_ranking_table(
                engagement_ranking.head(10),
                "Maior Engajamento",
                ['titulo_final', 'engagement_rate', 'events', 'views']
            )
        
        rankings_html += "</section>"
        return rankings_html
    
    def _generate_analysis_section(self) -> str:
        """Gera seção de análises"""
        
        analysis_html = """
        <section class="analysis-section">
            <h2>Análises Detalhadas</h2>
        """
        
        # Análise por área
        area_analysis = self.data.get('analysis_area', pd.DataFrame())
        if not area_analysis.empty:
            analysis_html += f"""
            <div class="analysis-container">
                <h3>Performance por Área</h3>
                {self._create_analysis_table(area_analysis)}
            </div>
            """
        
        # Análise temporal
        month_analysis = self.data.get('analysis_month', pd.DataFrame())
        if not month_analysis.empty:
            chart = self.viz.create_monthly_trend_chart(month_analysis)
            analysis_html += f"""
            <div class="analysis-container">
                <h3>Tendência Mensal</h3>
                <img src="{chart}" alt="Tendência Mensal" class="chart-image">
            </div>
            """
        
        analysis_html += "</section>"
        return analysis_html
    
    def _generate_footer(self) -> str:
        """Gera rodapé"""
        return f"""
        <footer class="report-footer">
            <div class="footer-content">
                <p>&copy; {self.year} Secretaria da Saúde do Ceará - SESA</p>
                <p>Relatório gerado automaticamente pelo Sistema de Analytics SESA</p>
                <p class="disclaimer">
                    Este relatório contém informações confidenciais destinadas ao uso interno da SESA.
                </p>
            </div>
        </footer>
        """
    
    def _create_ranking_table(self, df: pd.DataFrame, title: str, columns: list) -> str:
        """Cria tabela de ranking"""
        table_html = f"""
        <div class="ranking-container">
            <h3>{title}</h3>
            <table class="ranking-table">
                <thead>
                    <tr>
        """
        
        # Cabeçalhos
        column_names = {
            'titulo_final': 'Título',
            'views': 'Visualizações',
            'users': 'Usuários',
            'events': 'Eventos',
            'engagement_rate': 'Engajamento (%)'
        }
        
        for col in columns:
            table_html += f"<th>{column_names.get(col, col.title())}</th>"
        
        table_html += "</tr></thead><tbody>"
        
        # Dados
        for idx, row in df.iterrows():
            table_html += "<tr>"
            for col in columns:
                value = row.get(col, '')
                if col in ['views', 'users', 'events']:
                    value = self.format_number(value)
                elif col == 'engagement_rate':
                    value = self.format_percentage(value * 100)
                elif col == 'titulo_final':
                    value = str(value)[:80] + '...' if len(str(value)) > 80 else str(value)
                
                table_html += f"<td>{value}</td>"
            table_html += "</tr>"
        
        table_html += "</tbody></table></div>"
        return table_html
    
    def _create_analysis_table(self, df: pd.DataFrame) -> str:
        """Cria tabela de análise"""
        table_html = """
        <table class="analysis-table">
            <thead>
                <tr>
                    <th>Área</th>
                    <th>Total Pautas</th>
                    <th>Visualizações</th>
                    <th>Usuários</th>
                    <th>Engajamento Médio</th>
                </tr>
            </thead>
            <tbody>
        """
        
        for idx, row in df.iterrows():
            table_html += f"""
            <tr>
                <td>{row.get('area', '')}</td>
                <td>{self.format_number(row.get('total_pautas', 0))}</td>
                <td>{self.format_number(row.get('total_views', 0))}</td>
                <td>{self.format_number(row.get('total_users', 0))}</td>
                <td>{self.format_percentage(row.get('avg_engagement', 0) * 100)}</td>
            </tr>
            """
        
        table_html += "</tbody></table>"
        return table_html
    
    def _generate_no_data_report(self) -> str:
        """Gera relatório indicando falta de dados"""
        return f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Relatório SESA {self.year} - Dados Indisponíveis</title>
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; }}
        .message {{ background: #f8f9fa; padding: 30px; border-radius: 8px; margin: 20px auto; max-width: 600px; }}
    </style>
</head>
<body>
    <div class="message">
        <h1>Relatório de Comunicação SESA {self.year}</h1>
        <p>Os dados necessários para gerar este relatório não estão disponíveis.</p>
        <p>Execute o processo ETL primeiro para processar os dados.</p>
        <p><strong>Gerado em:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
    </div>
</body>
</html>
        """
    
    def _get_css_styles(self) -> str:
        """Retorna estilos CSS"""
        return f"""
    <style>
        :root {{
            --primary-color: {self.config.GOVERNMENT_COLORS['verde_primario']};
            --secondary-color: {self.config.GOVERNMENT_COLORS['laranja']};
            --light-green: {self.config.GOVERNMENT_COLORS['verde_claro']};
            --gray: {self.config.GOVERNMENT_COLORS['cinza']};
        }}
        
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f8f9fa;
        }}
        
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        
        .report-header {{
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            color: white;
            padding: 30px 0;
            margin-bottom: 30px;
        }}
        
        .header-content {{
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            align-items: center;
            padding: 0 20px;
        }}
        
        .logo {{ height: 80px; margin-right: 30px; }}
        
        .title-section h1 {{ font-size: 2.5rem; margin-bottom: 10px; }}
        .title-section h2 {{ font-size: 1.5rem; margin-bottom: 20px; opacity: 0.9; }}
        .title-section p {{ font-size: 1rem; opacity: 0.8; }}
        
        .executive-summary {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .metric-card {{
            background: linear-gradient(135deg, var(--primary-color), var(--light-green));
            color: white;
            padding: 25px;
            border-radius: 8px;
            text-align: center;
        }}
        
        .metric-number {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .metric-label {{
            font-size: 0.9rem;
            opacity: 0.9;
            text-transform: uppercase;
        }}
        
        .charts-section, .rankings-section, .analysis-section {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .chart-container {{
            margin-bottom: 40px;
            text-align: center;
        }}
        
        .chart-image {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .ranking-table, .analysis-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        
        .ranking-table th, .ranking-table td,
        .analysis-table th, .analysis-table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        
        .ranking-table th, .analysis-table th {{
            background: var(--primary-color);
            color: white;
            font-weight: bold;
        }}
        
        .ranking-table tr:hover, .analysis-table tr:hover {{
            background: #f8f9fa;
        }}
        
        .report-footer {{
            background: var(--gray);
            color: white;
            text-align: center;
            padding: 30px;
            margin-top: 50px;
        }}
        
        .disclaimer {{
            font-size: 0.8rem;
            opacity: 0.7;
            margin-top: 10px;
        }}
        
        h2 {{
            color: var(--primary-color);
            font-size: 1.8rem;
            margin-bottom: 20px;
            border-bottom: 2px solid var(--light-green);
            padding-bottom: 10px;
        }}
        
        h3 {{
            color: var(--gray);
            font-size: 1.3rem;
            margin-bottom: 15px;
        }}
        
        @media (max-width: 768px) {{
            .header-content {{ flex-direction: column; text-align: center; }}
            .logo {{ margin-right: 0; margin-bottom: 20px; }}
            .title-section h1 {{ font-size: 2rem; }}
            .summary-cards {{ grid-template-columns: repeat(2, 1fr); }}
            .metric-number {{ font-size: 2rem; }}
        }}
    </style>
        """
    
    def _get_javascript(self) -> str:
        """Retorna JavaScript adicional se necessário"""
        return """
    <script>
        // Adiciona interatividade se necessário
        document.addEventListener('DOMContentLoaded', function() {
            console.log('Relatório SESA carregado com sucesso!');
        });
    </script>
        """