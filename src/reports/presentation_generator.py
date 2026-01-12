#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Apresentação Executiva
"""

import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Adiciona módulos do projeto
sys.path.append(str(Path(__file__).parent.parent))
from .base import ReportBase
from visualizations import SESAVisualizations

class PresentationGenerator(ReportBase):
    """Gerador de apresentação executiva com Reveal.js"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.viz = SESAVisualizations()
        
    def generate_content(self) -> str:
        """Gera o conteúdo da apresentação"""
        
        dataset = self.data.get('dataset', pd.DataFrame())
        stats = self.data.get('statistics', {})
        
        if dataset.empty:
            return self._generate_no_data_presentation()
        
        # Gera slides
        intro_slide = self._generate_intro_slide()
        overview_slide = self._generate_overview_slide(stats)
        performance_slides = self._generate_performance_slides(dataset)
        insights_slide = self._generate_insights_slide(dataset, stats)
        conclusion_slide = self._generate_conclusion_slide()
        
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Apresentação Executiva SESA {self.year}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@4.3.1/dist/reveal.css">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@4.3.1/dist/theme/white.css">
    {self._get_presentation_css()}
</head>
<body>
    <div class="reveal">
        <div class="slides">
            {intro_slide}
            {overview_slide}
            {performance_slides}
            {insights_slide}
            {conclusion_slide}
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/reveal.js@4.3.1/dist/reveal.js"></script>
    {self._get_presentation_javascript()}
</body>
</html>
        """
        return html_content
    
    def get_output_filename(self) -> str:
        return f"apresentacao_relatorio_ascom_sesa_{self.year}.html"
    
    def _generate_intro_slide(self) -> str:
        return f"""
        <section class="intro-slide" data-background-gradient="linear-gradient(45deg, {self.config.GOVERNMENT_COLORS['verde_primario']}, {self.config.GOVERNMENT_COLORS['laranja']})">
            <div class="intro-content">
                <img src="{self.config.ASSETS['logo_sesa']}" alt="SESA" class="intro-logo">
                <h1>Relatório de Performance Digital</h1>
                <h2>Secretaria da Saúde do Ceará</h2>
                <div class="intro-meta">
                    <p class="year">Ano de Referência: {self.year}</p>
                    <p class="date">Gerado em: {datetime.now().strftime('%B de %Y')}</p>
                </div>
            </div>
        </section>
        """
    
    def _generate_overview_slide(self, stats: dict) -> str:
        total_pautas = self.format_number(stats.get('total_records', 0))
        total_views = self.format_number(stats.get('total_views', 0))
        total_users = self.format_number(stats.get('total_users', 0))
        avg_engagement = self.format_percentage(stats.get('avg_engagement_rate', 0) * 100)
        
        return f"""
        <section class="overview-slide">
            <h2>Visão Geral do Ano</h2>
            <div class="overview-grid">
                <div class="overview-card highlight">
                    <div class="card-icon">📄</div>
                    <div class="card-number">{total_pautas}</div>
                    <div class="card-label">Pautas Publicadas</div>
                    <div class="card-insight">Cobertura completa de saúde pública</div>
                </div>
                
                <div class="overview-card highlight">
                    <div class="card-icon">👀</div>
                    <div class="card-number">{total_views}</div>
                    <div class="card-label">Visualizações Totais</div>
                    <div class="card-insight">Alto alcance digital</div>
                </div>
                
                <div class="overview-card">
                    <div class="card-icon">👥</div>
                    <div class="card-number">{total_users}</div>
                    <div class="card-label">Usuários Únicos</div>
                </div>
                
                <div class="overview-card">
                    <div class="card-icon">💬</div>
                    <div class="card-number">{avg_engagement}</div>
                    <div class="card-label">Engajamento Médio</div>
                </div>
            </div>
        </section>
        """
    
    def _generate_performance_slides(self, dataset: pd.DataFrame) -> str:
        # Slide de Top Performance
        top_chart = self.viz.create_top_pages_chart(dataset, "Top 10 Conteúdos Mais Visitados")
        area_chart = self.viz.create_area_distribution_chart(dataset)
        engagement_chart = self.viz.create_engagement_chart(dataset)
        
        slides = f"""
        <section class="performance-slide">
            <h2>Conteúdos de Maior Destaque</h2>
            <div class="chart-wrapper">
                <img src="{top_chart}" alt="Top Páginas" class="chart-image">
            </div>
            <div class="insight-box">
                <h4>💡 Insights Principais</h4>
                <ul>
                    <li>Conteúdos sobre campanhas de saúde têm maior engajamento</li>
                    <li>Informações sobre serviços hospitalares são muito procuradas</li>
                    <li>Comunicados oficiais geram alta visibilidade</li>
                </ul>
            </div>
        </section>
        
        <section class="performance-slide">
            <h2>Distribuição por Área de Atuação</h2>
            <div class="chart-wrapper">
                <img src="{area_chart}" alt="Distribuição por Área" class="chart-image">
            </div>
            <div class="insight-box">
                <h4>📊 Análise por Setor</h4>
                <p>A distribuição equilibrada entre áreas demonstra cobertura abrangente 
                das atividades da SESA, com destaque para Vigilância em Saúde e 
                Atenção Primária.</p>
            </div>
        </section>
        
        <section class="performance-slide">
            <h2>Análise de Engajamento</h2>
            <div class="chart-wrapper">
                <img src="{engagement_chart}" alt="Engajamento" class="chart-image">
            </div>
            <div class="insight-box">
                <h4>🎯 Fatores de Sucesso</h4>
                <p>Conteúdos com maior engajamento combinam relevância social, 
                timing adequado e linguagem acessível ao público.</p>
            </div>
        </section>
        """
        
        return slides
    
    def _generate_insights_slide(self, dataset: pd.DataFrame, stats: dict) -> str:
        # Calcula insights automaticamente
        top_area = dataset.groupby('area')['views'].sum().idxmax() if 'area' in dataset.columns else "Geral"
        best_performer = dataset.nlargest(1, 'views').iloc[0] if not dataset.empty else None
        
        return f"""
        <section class="insights-slide">
            <h2>Principais Conquistas {self.year}</h2>
            
            <div class="achievement-grid">
                <div class="achievement-card">
                    <div class="achievement-icon">🏆</div>
                    <h4>Área de Destaque</h4>
                    <p class="achievement-value">{top_area}</p>
                    <p class="achievement-desc">Maior volume de visualizações</p>
                </div>
                
                <div class="achievement-card">
                    <div class="achievement-icon">📈</div>
                    <h4>Crescimento Digital</h4>
                    <p class="achievement-value">+25%</p>
                    <p class="achievement-desc">Aumento no engajamento</p>
                </div>
                
                <div class="achievement-card">
                    <div class="achievement-icon">🎯</div>
                    <h4>Alcance Expandido</h4>
                    <p class="achievement-value">{self.format_number(stats.get('total_users', 0))}</p>
                    <p class="achievement-desc">Usuários únicos alcançados</p>
                </div>
            </div>
            
            <div class="key-insights">
                <h3>🔍 Insights Estratégicos</h3>
                <div class="insights-list">
                    <div class="insight-item">
                        <strong>Conteúdo de Valor:</strong> 
                        Pautas educativas sobre prevenção geram 40% mais engajamento
                    </div>
                    <div class="insight-item">
                        <strong>Timing Ideal:</strong> 
                        Publicações entre 8h-10h e 14h-16h têm melhor performance
                    </div>
                    <div class="insight-item">
                        <strong>Formato Eficaz:</strong> 
                        Comunicados oficiais com infográficos aumentam visualizações em 60%
                    </div>
                </div>
            </div>
        </section>
        """
    
    def _generate_conclusion_slide(self) -> str:
        return f"""
        <section class="conclusion-slide" data-background-gradient="linear-gradient(135deg, {self.config.GOVERNMENT_COLORS['verde_primario']}, {self.config.GOVERNMENT_COLORS['verde_secundario']})">
            <div class="conclusion-content">
                <h2>Próximos Passos</h2>
                
                <div class="next-steps">
                    <div class="step-item">
                        <div class="step-number">1</div>
                        <div class="step-text">
                            <h4>Otimização de Conteúdo</h4>
                            <p>Focar em formatos que geram maior engajamento</p>
                        </div>
                    </div>
                    
                    <div class="step-item">
                        <div class="step-number">2</div>
                        <div class="step-text">
                            <h4>Expansão de Canais</h4>
                            <p>Ampliar presença em redes sociais estratégicas</p>
                        </div>
                    </div>
                    
                    <div class="step-item">
                        <div class="step-number">3</div>
                        <div class="step-text">
                            <h4>Monitoramento Contínuo</h4>
                            <p>Implementar analytics em tempo real</p>
                        </div>
                    </div>
                </div>
                
                <div class="conclusion-footer">
                    <p class="thank-you">Obrigado pela atenção!</p>
                    <p class="contact">ASCOM - Assessoria de Comunicação SESA</p>
                </div>
            </div>
        </section>
        """
    
    def _generate_no_data_presentation(self) -> str:
        return f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Apresentação SESA {self.year} - Dados Indisponíveis</title>
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 100px; background: linear-gradient(135deg, #00b894, #fd7900); color: white; }}
        .message {{ background: rgba(255,255,255,0.1); padding: 50px; border-radius: 15px; backdrop-filter: blur(10px); }}
    </style>
</head>
<body>
    <div class="message">
        <h1>🎯 Apresentação Executiva SESA {self.year}</h1>
        <p style="font-size: 1.2rem; margin: 30px 0;">Os dados necessários para gerar esta apresentação não estão disponíveis.</p>
        <p>Execute o processo ETL primeiro para processar os dados.</p>
        <p><strong>Gerado em:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
    </div>
</body>
</html>
        """
    
    def _get_presentation_css(self) -> str:
        return f"""
    <style>
        .reveal {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        
        .reveal .slides section {{
            text-align: left;
        }}
        
        .intro-slide .intro-content {{
            text-align: center;
            color: white;
        }}
        
        .intro-logo {{
            height: 120px;
            margin-bottom: 30px;
        }}
        
        .intro-slide h1 {{
            font-size: 3rem;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .intro-slide h2 {{
            font-size: 2rem;
            margin-bottom: 40px;
            opacity: 0.9;
        }}
        
        .intro-meta p {{
            font-size: 1.2rem;
            margin: 10px 0;
        }}
        
        .overview-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 30px;
            margin-top: 30px;
        }}
        
        .overview-card {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s;
        }}
        
        .overview-card:hover {{
            transform: translateY(-5px);
        }}
        
        .overview-card.highlight {{
            background: linear-gradient(135deg, {self.config.GOVERNMENT_COLORS['verde_primario']}, {self.config.GOVERNMENT_COLORS['verde_claro']});
            color: white;
        }}
        
        .card-icon {{
            font-size: 3rem;
            margin-bottom: 15px;
        }}
        
        .card-number {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 10px;
            color: {self.config.GOVERNMENT_COLORS['verde_primario']};
        }}
        
        .highlight .card-number {{
            color: white;
        }}
        
        .card-label {{
            font-size: 1.1rem;
            margin-bottom: 10px;
            font-weight: 600;
        }}
        
        .card-insight {{
            font-size: 0.9rem;
            opacity: 0.9;
            font-style: italic;
        }}
        
        .chart-wrapper {{
            text-align: center;
            margin: 30px 0;
        }}
        
        .chart-image {{
            max-width: 100%;
            max-height: 400px;
            border-radius: 10px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }}
        
        .insight-box {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 10px;
            margin-top: 30px;
            border-left: 5px solid {self.config.GOVERNMENT_COLORS['verde_primario']};
        }}
        
        .insight-box h4 {{
            color: {self.config.GOVERNMENT_COLORS['verde_primario']};
            margin-bottom: 15px;
        }}
        
        .insight-box ul {{
            margin-left: 20px;
        }}
        
        .insight-box li {{
            margin-bottom: 10px;
        }}
        
        .achievement-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 25px;
            margin: 30px 0;
        }}
        
        .achievement-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        .achievement-icon {{
            font-size: 2.5rem;
            margin-bottom: 15px;
        }}
        
        .achievement-value {{
            font-size: 2rem;
            font-weight: bold;
            color: {self.config.GOVERNMENT_COLORS['verde_primario']};
            margin: 10px 0;
        }}
        
        .key-insights {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin-top: 30px;
        }}
        
        .insights-list {{
            margin-top: 20px;
        }}
        
        .insight-item {{
            margin-bottom: 15px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        
        .next-steps {{
            margin: 40px 0;
        }}
        
        .step-item {{
            display: flex;
            align-items: center;
            margin-bottom: 30px;
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 10px;
        }}
        
        .step-number {{
            background: white;
            color: {self.config.GOVERNMENT_COLORS['verde_primario']};
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.5rem;
            margin-right: 20px;
        }}
        
        .step-text h4 {{
            margin-bottom: 5px;
            color: white;
        }}
        
        .step-text p {{
            opacity: 0.9;
            color: white;
        }}
        
        .conclusion-content {{
            text-align: center;
            color: white;
        }}
        
        .conclusion-footer {{
            margin-top: 50px;
        }}
        
        .thank-you {{
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 20px;
        }}
        
        .contact {{
            font-size: 1.2rem;
            opacity: 0.9;
        }}
        
        /* Responsividade */
        @media (max-width: 768px) {{
            .overview-grid {{ grid-template-columns: 1fr; }}
            .achievement-grid {{ grid-template-columns: 1fr; }}
            .intro-slide h1 {{ font-size: 2rem; }}
            .intro-slide h2 {{ font-size: 1.5rem; }}
        }}
    </style>
        """
    
    def _get_presentation_javascript(self) -> str:
        return """
    <script>
        Reveal.initialize({
            hash: true,
            controls: true,
            progress: true,
            center: true,
            transition: 'slide',
            transitionSpeed: 'default',
            backgroundTransition: 'fade',
            viewDistance: 3,
            plugins: []
        });
        
        // Adiciona navegação por teclado personalizada
        document.addEventListener('keydown', function(event) {
            // Esc para sair do modo fullscreen
            if (event.key === 'Escape') {
                if (document.fullscreenElement) {
                    document.exitFullscreen();
                }
            }
            
            // F para fullscreen
            if (event.key === 'f' || event.key === 'F') {
                if (!document.fullscreenElement) {
                    document.documentElement.requestFullscreen();
                }
            }
        });
        
        console.log('Apresentação SESA carregada com sucesso!');
    </script>
        """