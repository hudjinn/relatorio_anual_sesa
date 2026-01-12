# Sistema de Análise SESA - Analytics e Relatórios

## 📊 Visão Geral

Sistema completo de ETL e visualização para análise de performance digital da Secretaria da Saúde do Ceará (SESA). Processa dados do Google Analytics e arquivos de conteúdo, gerando relatórios interativos, dashboards e apresentações executivas.

## 🚀 Implementações Recentes

### ✅ Sistema Parametrizado por Ano
- **Detecção automática**: O ano é extraído automaticamente das linhas 8-9 do CSV do Google Analytics
- **Suporte a múltiplos anos**: Pode processar dados de qualquer ano (2024, 2025, 2026...)
- **Compatibilidade futura**: Pronto para usar com exportações futuras do GA

### ✅ Web Scraping de Títulos Reais
- **Captura automática**: Busca os títulos reais das pautas no site usando a classe `-bold`
- **Top 20 pautas**: Prioriza as mais visualizadas para otimizar performance
- **Fallback inteligente**: Usa h1, h2 ou title caso não encontre a classe específica
- **Tratamento de erros**: Timeout e recuperação automática

### ✅ Apresentação Executiva (Reveal.js)
- **Slides profissionais**: Apresentação completa com insights principais
- **Gráficos integrados**: Visualizações geradas automaticamente
- **Identidade visual**: Cores e tipografia do governo
- **Navegação interativa**: Controles de apresentação avançados

## 📁 Estrutura do Sistema

```
analise-sesa-2025/
├── orquestrar.py               # 🎯 SCRIPT ORQUESTRADOR (PRINCIPAL)
├── etl_sesa.py                 # ETL principal (parametrizado)
├── gerar_relatorio.py          # Gerador de relatórios HTML
├── gerar_dashboard.py          # Dashboard interativo standalone
├── gerar_apresentacao.py       # Apresentação reveal.js
├── gerar_main_page.py          # Página principal com modals
├── requirements.txt            # Dependências Python
├── README.md                   # Documentação completa
├── portal_sesa_2025.html       # Página principal (resultado)
├── relatorio_sesa_2025.html    # Relatório completo
├── dashboard_sesa_2025.html    # Dashboard standalone
├── apresentacao_sesa_2025.html # Apresentação executiva
└── Dados Brutos/
    ├── Páginas_e_telas_*.csv   # Export do Google Analytics
    └── *_CONTEÚDO.csv          # Arquivo de metadados
```

## 🔧 Como Usar

### 🎯 **Execução Automática (Recomendado)**

O **script orquestrador** executa todo o pipeline automaticamente:

```bash
# Execução completa automática
python3 orquestrar.py

# Para ano específico (detecta automaticamente se não especificado)
python3 orquestrar.py --ano 2026

# Com arquivos específicos
python3 orquestrar.py --arquivo-ga "Dados Brutos/GA_2026.csv" --arquivo-conteudo "Dados Brutos/2026_CONTEUDO.csv"
```

### ⚙️ **Execução Parcial**

```bash
# Apenas ETL
python3 orquestrar.py --etl-only

# Apenas relatórios (requer dados já processados)
python3 orquestrar.py --reports-only

# Ajuda completa
python3 orquestrar.py --help
```

### 🔧 **Execução Manual (Scripts Individuais)**

#### 1. ETL Básico (Ano Automático)
```bash
python3 etl_sesa.py
```
- Detecta automaticamente o ano do arquivo GA
- Processa com configurações padrão

#### 2. ETL Parametrizado
```bash
python3 etl_sesa.py [arquivo_ga] [arquivo_conteudo] [ano]
```

**Exemplo:**
```bash
python3 etl_sesa.py "Dados Brutos/GA_2026.csv" "Dados Brutos/2026_CONTEUDO.csv" 2026
```

#### 3. Geração Manual Completa
```bash
# 1. Executar ETL
python3 etl_sesa.py

# 2. Gerar apresentação
python3 gerar_apresentacao.py

# 3. Gerar página principal
python3 gerar_main_page.py
```

### 4. Visualização
```bash
# Iniciar servidor local
python3 -m http.server 8000

# Acessar portal principal: http://localhost:8000/portal_sesa_2025.html
```

## 🎯 **Script Orquestrador - Funcionalidades**

### ✅ **Verificações Automáticas**
- **Dependências**: Verifica se todos os scripts existem
- **Arquivos de entrada**: Localiza automaticamente arquivos GA e conteúdo
- **Validação**: Confirma estrutura correta antes da execução

### 📊 **Modos de Execução**
- **Pipeline completo**: ETL + Apresentação + Portal (padrão)
- **Apenas ETL**: Processa dados sem gerar relatórios
- **Apenas relatórios**: Gera visualizações (requer dados processados)

### 📝 **Logs Detalhados**
- **Timestamps**: Acompanha tempo de execução de cada etapa
- **Status em tempo real**: Feedback visual do progresso
- **Verificação final**: Lista arquivos gerados e tamanhos
- **Instruções de acesso**: Comandos para visualizar resultados

### 🔧 **Flexibilidade**
- **Detecção automática de ano**: Lê período do arquivo GA
- **Parâmetros opcionais**: Permite especificar arquivos e ano
- **Tolerância a falhas**: Continua execução mesmo com erros não críticos
- **Diretório configurável**: Pode executar em qualquer pasta

## 📋 Pré-requisitos

### Dependências Python
```bash
# Instalação automática
pip install -r requirements.txt

# Ou instalação manual
pip install pandas numpy matplotlib wordcloud requests beautifulsoup4
```

### Estrutura dos Arquivos de Entrada

#### Google Analytics CSV
- **Localização**: Linhas 8-9 devem conter o período (YYYYMMDD)
- **Colunas esperadas**: caminho_pagina, visualizacoes, usuarios_ativos, etc.
- **Formato**: Export padrão do GA4 para páginas e telas

#### Arquivo de Conteúdo CSV
- **Colunas obrigatórias**: Data, Pauta, Área, Repórter, Tema
- **Formato data**: DD/MM (ano será assumido como o do GA)
- **Encoding**: UTF-8

## 🎯 Funcionalidades

### 1. ETL Avançado
- **Deduplicação inteligente**: Remove URLs similares (85% threshold)
- **Normalização**: Padroniza nomes de reporters e áreas
- **Web scraping**: Captura títulos reais das pautas
- **Vinculação**: Conecta dados GA com metadados (score-based matching)

### 2. Relatórios Interativos
- **Página principal**: Hub central com acesso a todos os recursos
- **Relatório completo**: Análise detalhada com tabelas e estatísticas
- **Dashboard**: Visualizações interativas com gráficos e wordclouds
- **Apresentação**: Slides executivos para reuniões

### 3. Visualizações
- **Gráficos de barras**: Rankings de performance
- **Análise temporal**: Evolução mensal
- **Nuvem de palavras**: Temas mais relevantes
- **Métricas consolidadas**: KPIs principais

## 🔍 Outputs do Sistema

### Arquivos de Dados Processados
```
dados_processados.csv           # Dataset principal vinculado
ranking_mais_vistas.csv         # Top pautas por visualizações
ranking_mais_eventos.csv        # Top pautas por engajamento
analise_por_mes.csv            # Performance mensal
analise_por_area.csv           # Performance por área
estatisticas_gerais.csv        # Métricas consolidadas
```

### Arquivos HTML Gerados
```
portal_sesa_2025.html          # Página principal
relatorio_sesa_2025.html       # Relatório completo
dashboard_sesa_2025.html       # Dashboard standalone
apresentacao_sesa_2025.html    # Apresentação reveal.js
```

## 🎨 Identidade Visual

### Cores Oficiais
- **Verde primário**: #00b894
- **Verde secundário**: #27ae60
- **Laranja destaque**: #fd7900
- **Verde claro**: #d1f2eb
- **Cinza texto**: #485564

### Tipografia
- **Fonte principal**: Kanit (Google Fonts)
- **Pesos**: 300, 400, 500, 600, 700

## 🚀 Próximas Expansões

### ⚡ **Automação Avançada**
- **Agendamento**: Execução automática mensal/trimestral
- **Monitoramento**: Alertas por email/Slack para falhas
- **Versionamento**: Backup automático de dados anteriores
- **Deploy**: Publicação automática em servidor web

### 📊 **Para Outros Anos (2024, 2026...)**
1. **Preparar arquivos de entrada** no mesmo formato
2. **Executar orquestrador**: `python3 orquestrar.py --ano 2026`
3. **Verificar resultados** através dos logs automáticos

### 🎨 **Customizações Possíveis**
- **Novos tipos de gráfico**: Incluir mapas, heatmaps
- **Filtros avançados**: Por período, área, reporter  
- **Exportação**: PDF, Excel, PowerPoint
- **API**: Endpoint para consultas dinâmicas
- **Dashboard em tempo real**: Atualização automática

## 📞 Suporte

### 🚀 **Início Rápido**
```bash
# Clone ou baixe o projeto
cd analise-sesa-2025/

# Instale dependências
pip install pandas numpy matplotlib wordcloud requests beautifulsoup4

# Coloque os arquivos na pasta Dados Brutos/
# - Páginas_e_telas_*.csv (Google Analytics)
# - *_CONTEÚDO.csv (Metadados)

# Execute o orquestrador
python3 orquestrar.py

# Acesse os resultados
python3 -m http.server 8000
# http://localhost:8000/portal_sesa_2025.html
```

### 🔍 **Solução de Problemas**
1. **Erro nos arquivos de entrada**: Verificar se estão na pasta `Dados Brutos/`
2. **Erro de dependências**: Executar `pip install -r requirements.txt`
3. **Timeout no web scraping**: Normal para títulos não críticos
4. **Dados inconsistentes**: Verificar formato CSV e encoding UTF-8

### 📖 **Documentação**
1. **Este README**: Visão geral e instruções principais
2. **Logs do orquestrador**: Acompanhamento detalhado da execução
3. **Comentários nos scripts**: Documentação técnica inline
4. **Outputs dos scripts**: Mensagens informativas durante execução

---

**Sistema desenvolvido para a Secretaria da Saúde do Ceará**  
*Análise de Performance Digital • 2025*