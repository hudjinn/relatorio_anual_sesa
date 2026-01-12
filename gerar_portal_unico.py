#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Portal Único SESA 2025
Integra todas as páginas em um único HTML sem alterar o design individual
"""

import pandas as pd
import re
import os
from datetime import datetime

# Configurações de cores do governo
CORES_GOVERNO = {
    'verde_primario': '#00b894',
    'verde_secundario': '#27ae60', 
    'laranja': '#fd7900',
    'verde_claro': '#d1f2eb',
    'cinza': '#485564',
    'branco': '#ffffff'
}

# Logo SESA
LOGO_SESA = "https://www.saude.ce.gov.br/wp-content/uploads/sites/9/2020/03/Secretaria-da-Saude-INVERTIDA-WEB-branca.png"

def carregar_dados():
    """Carrega todos os dados processados"""
    print("Carregando dados para portal único...")
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    dados = {}
    try:
        # Tenta carregar os arquivos disponíveis
        arquivos = [
            'dados_processados.csv',
            'top_pautas_vistas.csv',
            'top_pautas_eventos.csv',
            'top_reporters.csv',
            'top_areas.csv',
            'analise_mensal.csv',
            'analise_semanal.csv',
            'analise_areas.csv'
        ]
        
        for arquivo in arquivos:
            caminho = f"{base_path}{arquivo}"
            if os.path.exists(caminho):
                try:
                    dados[arquivo.replace('.csv', '')] = pd.read_csv(caminho)
                    print(f"✅ {arquivo} carregado")
                except Exception as e:
                    print(f"⚠️ Erro ao carregar {arquivo}: {e}")
            else:
                print(f"⚠️ {arquivo} não encontrado - continuando sem ele")
        
        # Estatísticas
        stats_path = f"{base_path}estatisticas_gerais.txt"
        if os.path.exists(stats_path):
            with open(stats_path, 'r', encoding='utf-8') as f:
                dados['stats'] = f.read()
            print("✅ Estatísticas carregadas")
        else:
            dados['stats'] = "Total de pautas processadas: 0\nTotal de visualizações: 0\nTotal de eventos: 0\nTaxa de vinculação: 0%"
            print("⚠️ Estatísticas não encontradas - usando valores padrão")
            
        print("✅ Carregamento concluído!")
        return dados
        
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        return {'stats': "Total de pautas processadas: 0\nTotal de visualizações: 0\nTotal de eventos: 0\nTaxa de vinculação: 0%"}

def ler_html_existente(arquivo):
    """Lê o conteúdo HTML de um arquivo existente"""
    try:
        with open(arquivo, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"⚠️ Arquivo {arquivo} não encontrado")
        return None
    except Exception as e:
        print(f"❌ Erro ao ler {arquivo}: {e}")
        return None

def extrair_conteudo_body(html_content):
    """Extrai apenas o conteúdo do body, removendo navegação e scripts desnecessários"""
    if not html_content:
        return ""
    
    # Remove doctype, html, head
    inicio_body = html_content.find('<body')
    fim_body = html_content.rfind('</body>')
    
    if inicio_body == -1 or fim_body == -1:
        return html_content
    
    # Pega o conteúdo do body
    inicio_conteudo = html_content.find('>', inicio_body) + 1
    conteudo_body = html_content[inicio_conteudo:fim_body]
    
    # Remove navegação básica se houver
    conteudo_body = re.sub(r'<nav[^>]*>.*?</nav>', '', conteudo_body, flags=re.DOTALL)
    conteudo_body = re.sub(r'<header[^>]*>.*?</header>', '', conteudo_body, flags=re.DOTALL)
    
    return conteudo_body.strip()

def gerar_portal_unico(dados):
    """Gera o portal único integrando todas as páginas"""
    print("Gerando portal único...")
    
    # Lista de arquivos para integrar
    arquivos_html = {
        'main_page': 'portal_sesa_2025.html',
        'relatorio': 'relatorio_ascom_sesa_2025.html', 
        'dashboard': 'dashboard_sesa_2025.html',
        'apresentacao': 'apresentacao_relatorio_ascom_sesa_2025.html'
    }
    
    # Carrega o conteúdo dos HTMLs existentes
    conteudos = {}
    for nome, arquivo in arquivos_html.items():
        caminho = f"/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/{arquivo}"
        html_content = ler_html_existente(caminho)
        if html_content:
            conteudos[nome] = extrair_conteudo_body(html_content)
        else:
            conteudos[nome] = f"<p>Conteúdo de {arquivo} não disponível</p>"
    
    # Extrai estatísticas principais
    stats = extrair_estatisticas(dados['stats'])
    
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Portal SESA - Análise Digital 2025</title>
    <link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        :root {{
            --verde-primario: {CORES_GOVERNO['verde_primario']};
            --verde-secundario: {CORES_GOVERNO['verde_secundario']};
            --laranja: {CORES_GOVERNO['laranja']};
            --verde-claro: {CORES_GOVERNO['verde_claro']};
            --cinza: {CORES_GOVERNO['cinza']};
            --branco: {CORES_GOVERNO['branco']};
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Kanit', sans-serif;
            line-height: 1.6;
            color: rgb(70,85,100);
            background-color: #f8f9fa;
        }}
        
        .header {{
            background: linear-gradient(135deg, var(--verde-primario) 0%, var(--verde-secundario) 50%, var(--laranja) 100%);
            color: white;
            padding: 2rem 0;
            text-align: center;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            position: relative;
            overflow: hidden;
        }}
        
        .header::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="1"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)" /></svg>');
            opacity: 0.3;
        }}
        
        .header-content {{
            position: relative;
            z-index: 2;
        }}
        
        .logo {{
            height: 60px;
            margin-bottom: 1rem;
        }}
        
        .header h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        
        .subtitle {{
            font-size: 1.2rem;
            opacity: 0.9;
            margin-bottom: 1rem;
        }}
        
        .stats-summary {{
            display: flex;
            justify-content: center;
            gap: 2rem;
            flex-wrap: wrap;
            margin-top: 1.5rem;
        }}
        
        .stat-item {{
            background: rgba(255,255,255,0.1);
            padding: 1rem;
            border-radius: 10px;
            backdrop-filter: blur(10px);
        }}
        
        .stat-number {{
            font-size: 1.8rem;
            font-weight: 700;
            display: block;
        }}
        
        .stat-label {{
            font-size: 0.9rem;
            opacity: 0.8;
        }}
        
        .navigation {{
            background: white;
            padding: 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            position: sticky;
            top: 0;
            z-index: 1000;
        }}
        
        .nav-tabs {{
            display: flex;
            list-style: none;
            margin: 0;
            padding: 0;
            overflow-x: auto;
        }}
        
        .nav-tab {{
            flex: 1;
            min-width: 200px;
        }}
        
        .nav-tab button {{
            width: 100%;
            padding: 1rem 1.5rem;
            border: none;
            background: transparent;
            color: var(--cinza);
            font-family: 'Kanit', sans-serif;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s ease;
            border-bottom: 3px solid transparent;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
        }}
        
        .nav-tab button:hover {{
            background: #f8f9fa;
            color: var(--verde-primario);
        }}
        
        .nav-tab button.active {{
            background: var(--verde-primario);
            color: white;
            border-bottom-color: var(--laranja);
        }}
        
        .content {{
            min-height: calc(100vh - 300px);
        }}
        
        .tab-content {{
            display: none;
            padding: 0;
            background: white;
            min-height: 600px;
        }}
        
        .tab-content.active {{
            display: block;
        }}
        
        .footer {{
            background: linear-gradient(135deg, var(--cinza) 0%, rgb(52, 73, 94) 100%);
            color: white;
            padding: 2rem 0;
            text-align: center;
            margin-top: 2rem;
        }}
        
        .footer-content {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 2rem;
        }}
        
        .footer h3 {{
            margin-bottom: 1rem;
            color: var(--verde-claro);
        }}
        
        .footer p {{
            opacity: 0.8;
            margin-bottom: 0.5rem;
        }}
        
        .timestamp {{
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid rgba(255,255,255,0.2);
            font-size: 0.9rem;
            opacity: 0.7;
        }}
        
        /* Responsividade */
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8rem;
            }}
            
            .stats-summary {{
                gap: 1rem;
            }}
            
            .stat-item {{
                padding: 0.7rem;
                min-width: 120px;
            }}
            
            .nav-tab {{
                min-width: 150px;
            }}
            
            .nav-tab button {{
                padding: 0.8rem 1rem;
                font-size: 0.9rem;
            }}
        }}
        
        /* Estilo para manter o design original das páginas */
        .tab-content iframe {{
            width: 100%;
            height: 800px;
            border: none;
        }}
        
        /* Sobrescrevendo alguns estilos se necessário */
        .tab-content .container,
        .tab-content .main-container {{
            max-width: 100% !important;
            margin: 0 !important;
            padding: 1rem !important;
        }}
    </style>
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="header-content">
            <img src="{LOGO_SESA}" alt="Logo SESA" class="logo">
            <h1>Portal SESA</h1>
            <p class="subtitle">Análise de Comunicação Digital 2025</p>
            
            <div class="stats-summary">
                <div class="stat-item">
                    <span class="stat-number">{stats.get('total_pautas', '0')}</span>
                    <span class="stat-label">Pautas Analisadas</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{int(stats.get('total_visualizacoes', '0')):,}</span>
                    <span class="stat-label">Total de Visualizações</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{int(stats.get('total_eventos', '0')):,}</span>
                    <span class="stat-label">Total de Eventos</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{stats.get('taxa_vinculacao', '0')}%</span>
                    <span class="stat-label">Taxa de Vinculação</span>
                </div>
            </div>
        </div>
    </header>
    
    <!-- Navigation -->
    <nav class="navigation">
        <ul class="nav-tabs">
            <li class="nav-tab">
                <button class="nav-btn active" data-tab="main">
                    <i class="fas fa-home"></i>
                    Portal Principal
                </button>
            </li>
            <li class="nav-tab">
                <button class="nav-btn" data-tab="relatorio">
                    <i class="fas fa-file-alt"></i>
                    Relatório Detalhado
                </button>
            </li>
            <li class="nav-tab">
                <button class="nav-btn" data-tab="dashboard">
                    <i class="fas fa-chart-bar"></i>
                    Dashboard Analytics
                </button>
            </li>
            <li class="nav-tab">
                <button class="nav-btn" data-tab="apresentacao">
                    <i class="fas fa-presentation-screen"></i>
                    Apresentação
                </button>
            </li>
        </ul>
    </nav>
    
    <!-- Content -->
    <main class="content">
        <!-- Portal Principal -->
        <div id="main" class="tab-content active">
            {conteudos.get('main_page', '<p>Conteúdo do portal principal não disponível</p>')}
        </div>
        
        <!-- Relatório -->
        <div id="relatorio" class="tab-content">
            {conteudos.get('relatorio', '<p>Relatório não disponível</p>')}
        </div>
        
        <!-- Dashboard -->
        <div id="dashboard" class="tab-content">
            {conteudos.get('dashboard', '<p>Dashboard não disponível</p>')}
        </div>
        
        <!-- Apresentação -->
        <div id="apresentacao" class="tab-content">
            {conteudos.get('apresentacao', '<p>Apresentação não disponível</p>')}
        </div>
    </main>
    
    <!-- Footer -->
    <footer class="footer">
        <div class="footer-content">
            <h3>Secretaria da Saúde do Estado do Ceará</h3>
            <p>Sistema de Análise de Comunicação Digital</p>
            <p>Desenvolvido para otimização da estratégia de comunicação</p>
            <div class="timestamp">
                Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}
            </div>
        </div>
    </footer>
    
    <script>
        // Sistema de navegação por abas
        document.addEventListener('DOMContentLoaded', function() {{
            const navButtons = document.querySelectorAll('.nav-btn');
            const tabContents = document.querySelectorAll('.tab-content');
            
            navButtons.forEach(button => {{
                button.addEventListener('click', function() {{
                    const targetTab = this.getAttribute('data-tab');
                    
                    // Remove active de todos os botões e conteúdos
                    navButtons.forEach(btn => btn.classList.remove('active'));
                    tabContents.forEach(content => content.classList.remove('active'));
                    
                    // Adiciona active ao botão clicado e conteúdo correspondente
                    this.classList.add('active');
                    document.getElementById(targetTab).classList.add('active');
                    
                    // Scroll para o topo
                    window.scrollTo({{ top: 0, behavior: 'smooth' }});
                }});
            }});
            
            // Adiciona efeitos de hover e animações
            navButtons.forEach(button => {{
                button.addEventListener('mouseenter', function() {{
                    if (!this.classList.contains('active')) {{
                        this.style.transform = 'translateY(-2px)';
                    }}
                }});
                
                button.addEventListener('mouseleave', function() {{
                    this.style.transform = 'translateY(0)';
                }});
            }});
            
            // Suporte a navegação por teclado
            document.addEventListener('keydown', function(e) {{
                if (e.ctrlKey) {{
                    const activeIndex = Array.from(navButtons).findIndex(btn => btn.classList.contains('active'));
                    let newIndex = activeIndex;
                    
                    if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {{
                        newIndex = activeIndex > 0 ? activeIndex - 1 : navButtons.length - 1;
                        e.preventDefault();
                    }} else if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {{
                        newIndex = activeIndex < navButtons.length - 1 ? activeIndex + 1 : 0;
                        e.preventDefault();
                    }}
                    
                    if (newIndex !== activeIndex) {{
                        navButtons[newIndex].click();
                    }}
                }}
            }});
            
            console.log('🌐 Portal SESA carregado com sucesso!');
            console.log('📊 Use Ctrl + setas para navegar entre as abas');
        }});
    </script>
</body>
</html>"""
    
    return html

def extrair_estatisticas(stats_text):
    """Extrai estatísticas principais do arquivo"""
    stats = {}
    
    # Parse do texto de estatísticas
    linhas = stats_text.split('\n')
    for linha in linhas:
        if 'Total de pautas processadas' in linha:
            stats['total_pautas'] = re.search(r'(\d+)', linha).group(1) if re.search(r'(\d+)', linha) else '0'
        elif 'Total de visualizações' in linha:
            valor = re.search(r'(\d+)', linha).group(1) if re.search(r'(\d+)', linha) else '0'
            stats['total_visualizacoes'] = valor
        elif 'Total de eventos' in linha:
            valor = re.search(r'(\d+)', linha).group(1) if re.search(r'(\d+)', linha) else '0'
            stats['total_eventos'] = valor
        elif 'Taxa de vinculação' in linha:
            match = re.search(r'(\d+(?:\.\d+)?)%', linha)
            stats['taxa_vinculacao'] = match.group(1) if match else '0'
    
    # Garante que temos valores padrão
    stats.setdefault('total_pautas', '0')
    stats.setdefault('total_visualizacoes', '0')
    stats.setdefault('total_eventos', '0')
    stats.setdefault('taxa_vinculacao', '0')
    
    return stats

def main():
    """Função principal"""
    print("🌐 GERANDO PORTAL ÚNICO SESA")
    print("=" * 50)
    
    # Carrega dados (mesmo que limitados)
    dados = carregar_dados()
    
    # Gera o portal único
    html_content = gerar_portal_unico(dados)
    
    # Salva arquivo
    output_file = "portal_unico_sesa_2025.html"
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        file_size = os.path.getsize(output_file) / 1024
        print(f"✅ Portal único gerado: {output_file} ({file_size:.1f} KB)")
        print("🌐 Para visualizar:")
        print(f"   python3 -m http.server 8000")
        print(f"   http://localhost:8000/{output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao salvar arquivo: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)