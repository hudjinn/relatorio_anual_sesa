# Sistema de Análise SESA v2.0 - Analytics Modular

## 📊 Visão Geral

Sistema **completamente refatorado** de ETL e visualização para análise de performance digital da Secretaria da Saúde do Ceará (SESA). Nova arquitetura modular, configuração centralizada e interface simplificada para execução anual automática.

### ✨ Novidades da Versão 2.0

- **🏗️ Arquitetura Modular**: Código organizado em módulos especializados
- **⚙️ Configuração Centralizada**: Todos os parâmetros configuráveis em um local
- **🔧 Sistema Reutilizável**: Pronto para execução automática todos os anos
- **📱 Interface Simplificada**: Script principal único com comandos intuitivos
- **🎨 Visualizações Avançadas**: Módulo dedicado para gráficos profissionais
- **🚀 Pipeline Otimizado**: ETL robusto com validação e recuperação de erros
- **📊 Relatórios Modernos**: Dashboard interativo e apresentação executiva

## 📁 Nova Estrutura Organizada

```
analise-sesa-2025/
├── main.py                     # 🎯 SCRIPT PRINCIPAL (NOVO!)
├── config/                     # ⚙️ Configurações centralizadas
│   ├── __init__.py
│   └── settings.py             # Todas as configurações do sistema
├── src/                        # 📦 Código fonte modular
│   ├── etl/                    # 🔄 Pipeline ETL modular
│   │   ├── base.py             # Classes base e utilitários
│   │   ├── loader.py           # Carregamento inteligente de dados
│   │   ├── processor.py        # Processamento e limpeza avançada
│   │   ├── exporter.py         # Exportação estruturada
│   │   └── pipeline.py         # Orquestração completa
│   ├── visualizations/         # 📊 Geração de gráficos
│   │   └── charts.py           # Visualizações centralizadas
│   ├── reports/                # 📄 Geradores de relatórios
│   │   ├── base.py             # Classe base para relatórios
│   │   ├── report_generator.py # Relatório HTML completo
│   │   ├── dashboard_generator.py # Dashboard interativo
│   │   └── presentation_generator.py # Apresentação executiva
├── data/                       # 💾 Dados do sistema
│   ├── raw/                    # Dados brutos (CSV do GA)
│   └── processed/              # Dados processados
├── output/                     # 📤 Arquivos gerados
├── requirements.txt            # 📋 Dependências atualizadas
└── README.md                   # 📖 Esta documentação
```

## 🚀 Execução Simplificada

### 🎯 **Uso Básico (Mais Simples)**

```bash
# Instalação única
pip install -r requirements.txt

# Execução completa (ETL + Relatórios)
python main.py

# Pronto! Todos os relatórios gerados em /output
```

### ⚙️ **Comandos Disponíveis**

```bash
# Ano específico
python main.py --year 2026

# Apenas ETL (processamento de dados)
python main.py --etl-only

# Apenas relatórios (se dados já processados)
python main.py --reports-only

# Diretório de saída personalizado
python main.py --output-dir ./meus-relatorios

# Saída detalhada para diagnóstico
python main.py --verbose

# Ajuda completa
python main.py --help
```

## 📋 Pré-requisitos Simples

1. **Arquivo do Google Analytics**: Coloque em `data/raw/` ou `Dados Brutos/`
   - Nome deve conter "Páginas_e_telas"
   - Formato CSV

2. **Arquivo de conteúdo** (opcional): Metadados das páginas
   - Nome deve conter "CONTEÚDO"  
   - Formato CSV

3. **Python 3.8+** com dependências instaladas

## 📊 Relatórios Gerados Automaticamente

### 1. **Relatório HTML Completo**
- **Arquivo**: `relatorio_ascom_sesa_{ano}.html`
- **Conteúdo**: Análise completa com gráficos integrados
- **Uso**: Documento executivo para ASCOM

### 2. **Dashboard Interativo**  
- **Arquivo**: `dashboard_sesa_{ano}.html`
- **Conteúdo**: Interface moderna com filtros dinâmicos
- **Uso**: Monitoramento em tempo real

### 3. **Apresentação Executiva**
- **Arquivo**: `apresentacao_relatorio_ascom_sesa_{ano}.html`
- **Conteúdo**: Slides profissionais com Reveal.js
- **Uso**: Apresentações para gestão

### 4. **Dados Processados** (pasta `data/processed/`)
- Rankings por diferentes critérios
- Análises segmentadas por área
- Estatísticas consolidadas
- Metadados de qualidade

## 🔧 Configuração Centralizada

### Personalização Fácil

Edite [`config/settings.py`](config/settings.py) para ajustar:

```python
# Cores da identidade visual
GOVERNMENT_COLORS = {
    'verde_primario': '#00b894',
    'laranja': '#fd7900',
    # ...
}

# Configurações do ETL
ETL_CONFIG = {
    'top_content_limit': 20,        # Quantas páginas fazer scraping
    'scraping_timeout': 30,         # Timeout em segundos
    'similarity_threshold': 0.8,    # Limiar para duplicatas
}

# URLs e recursos
ASSETS = {
    'logo_sesa': "URL_DO_LOGO",
    'base_url': "https://www.saude.ce.gov.br"
}
```

## 🔄 Pipeline ETL Robusto

### Detecção Automática
- ✅ **Ano dos dados**: Extraído automaticamente do CSV
- ✅ **Arquivos de entrada**: Busca inteligente nos diretórios
- ✅ **Encoding**: Tenta múltiplos encodings automaticamente
- ✅ **Validação**: Verifica estrutura e integridade dos dados

### Processamento Inteligente  
- ✅ **Limpeza automática**: Remove duplicatas e dados inválidos
- ✅ **Web scraping**: Busca títulos reais das páginas (top 20)
- ✅ **Categorização**: Classifica conteúdo por área automaticamente
- ✅ **Métricas derivadas**: Calcula engajamento e scores de performance

### Saída Estruturada
- ✅ **Rankings automáticos**: Por visualizações, engajamento e eventos
- ✅ **Análises segmentadas**: Por área, período e responsável
- ✅ **Controle de qualidade**: Métricas de completude e integridade

## 📈 Métricas e Insights

### KPIs Principais
- **📄 Total de Pautas**: Conteúdos únicos publicados
- **👀 Visualizações Totais**: Alcance total da comunicação
- **👥 Usuários Únicos**: Audiência real atingida
- **💬 Taxa de Engajamento**: Interação vs visualização
- **🏆 Performance Score**: Métrica combinada de sucesso

### Análises Automáticas
- **🎯 Top Conteúdos**: Rankings por diferentes critérios
- **📊 Performance por Área**: Vigilância, Atenção Primária, etc.
- **📅 Tendências Temporais**: Evolução ao longo do tempo
- **🔍 Insights Estratégicos**: Padrões e oportunidades identificados

## 🛠️ Para Desenvolvedores

### Arquitetura Modular

O sistema foi completamente refatorado para ser:

- **Extensível**: Fácil adicionar novos tipos de relatório
- **Manutenível**: Código organizado e documentado
- **Testável**: Módulos independentes e validação robusta
- **Configurável**: Parâmetros centralizados e flexíveis

### Exemplo de Extensão

```python
from src.reports.base import ReportBase

class MeuRelatorioCustom(ReportBase):
    def generate_content(self):
        # Lógica do seu relatório
        return self.meu_html_customizado()
    
    def get_output_filename(self):
        return f"meu_relatorio_{self.year}.html"

# Uso
relatorio = MeuRelatorioCustom(2025)
relatorio.execute()
```

## 🔍 Solução de Problemas

### Problemas Comuns

**❌ "Arquivo do Google Analytics não encontrado"**
```bash
# Verifique se o arquivo está nos locais corretos:
data/raw/Páginas_e_telas_*.csv
# ou
Dados Brutos/Páginas_e_telas_*.csv
```

**❌ "Erro de encoding no arquivo"**
- O sistema detecta automaticamente UTF-8, Latin1 e CP1252
- Se persistir, converta manualmente para UTF-8

**❌ "Dados processados não encontrados" (ao usar --reports-only)**
```bash
# Execute o ETL primeiro:
python main.py --etl-only
```

### Diagnóstico Completo

```bash
# Para análise detalhada de problemas:
python main.py --verbose
```

## 🎯 Início Rápido

**Para começar agora mesmo:**

1. **Clone o projeto**
2. **Instale dependências**: `pip install -r requirements.txt`
3. **Coloque dados CSV**: em `data/raw/` 
4. **Execute**: `python main.py`
5. **Veja resultados**: em `output/`

**✅ Sistema pronto para execução anual automática!**

---

## 📞 Suporte Técnico

- **ASCOM SESA**: Assessoria de Comunicação
- **Versão**: 2.0.0 (Refatorada)
- **Compatibilidade**: Python 3.8+
- **Última atualização**: Janeiro 2026

> 💡 **Dica**: Use `python main.py --verbose` para diagnósticos detalhados