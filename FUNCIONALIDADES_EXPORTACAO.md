# 📸 Funcionalidades de Exportação - Portal SESA 2025

## 🎯 Visão Geral

Foram implementadas funcionalidades avançadas de exportação que permitem **baixar conteúdo como imagem PNG** e **copiar para Google Docs sem perder formatação**. As funcionalidades estão integradas tanto no **Portal Principal** quanto na **Apresentação Executiva**.

## 🚀 Funcionalidades Implementadas

### 📱 Portal Principal (portal_sesa_2025.html)

#### Botões Flutuantes (sempre visíveis)
- **📄 Baixar JSON**: Download dos dados completos em formato JSON estruturado
- **📋 Copiar Texto**: Copia resumo executivo formatado para área de transferência
- **📷 Capturar PNG**: Captura o portal completo como imagem PNG de alta qualidade

#### Botões Específicos dos Modais
- **Modal Relatório**: Botões para capturar relatório como PNG e copiar conteúdo
- **Modal Dashboard**: Botões para capturar gráficos individuais e copiar dados

### 🎯 Apresentação Executiva (apresentacao_relatorio_ascom_sesa_2025.html)

#### Botões de Exportação na Apresentação
- **📸 PNG**: Captura o slide atual como imagem PNG (1920x1080)
- **📋 Copiar**: Copia dados executivos da apresentação
- **📄 JSON**: Download dos dados estruturados da apresentação

## 🛠️ Tecnologias Utilizadas

### Frontend
- **html2canvas**: Biblioteca JavaScript para captura de tela
- **Clipboard API**: API nativa do navegador para cópia
- **Blob/File API**: Para geração e download de arquivos

### Backend (Python)
- **JSON Export**: Conversão de dados pandas/numpy para JSON serializável
- **Base64 Encoding**: Para embarcação de gráficos matplotlib
- **Unicode Handling**: Suporte completo a caracteres especiais

## 💡 Como Usar

### 📊 No Portal Principal

1. **Para baixar dados completos**:
   - Clique no botão flutuante "📄 Baixar JSON"
   - Arquivo será salvo como `relatorio_sesa_2025_dados_completos.json`

2. **Para copiar para Google Docs**:
   - Clique no botão "📋 Copiar Texto" 
   - Abra o Google Docs
   - Pressione `Ctrl+V` (Windows/Linux) ou `Cmd+V` (Mac)
   - O conteúdo será colado com formatação preservada

3. **Para capturar como PNG**:
   - Clique no botão "📷 Capturar PNG"
   - Aguarde o processamento
   - Arquivo será salvo como `portal_sesa_2025_AAAA-MM-DD.png`

### 🎯 Na Apresentação

1. **Capturar slide atual**:
   - Navegue até o slide desejado
   - Clique no botão "📸 PNG" no canto superior direito
   - Slide será salvo como `slide_sesa_2025_[timestamp].png`

2. **Copiar dados executivos**:
   - Clique no botão "📋 Copiar"
   - Cole no Google Docs ou qualquer editor de texto

## 🔧 Detalhes Técnicos

### Qualidade das Capturas
- **Resolução**: 2x (Retina/High DPI)
- **Formato**: PNG com fundo branco
- **Compressão**: Sem perda de qualidade
- **Slides**: Formato 1920x1080 (Full HD)

### Compatibilidade
- **Navegadores**: Chrome 76+, Firefox 70+, Safari 14+, Edge 79+
- **Mobile**: Funcionalidade de captura desabilitada por limitações de performance
- **CORS**: Configurado para funcionar com imagens externas

### Dados Exportados

#### JSON do Portal
```json
{
  "metadata": {
    "gerado_em": "2026-01-12T14:58:30",
    "periodo": "01/01/2025 a 31/12/2025",
    "fonte": "Google Analytics + Base de Conteúdo ASCOM"
  },
  "estatisticas_gerais": {
    "total_pautas": 909,
    "total_visualizacoes": 1234567,
    "taxa_vinculacao": 85.2
  },
  "rankings": {
    "top_pautas_vistas": [...],
    "top_pautas_eventos": [...]
  }
}
```

#### Texto para Clipboard
```text
RELATÓRIO SESA 2025 - ANÁLISE DE PERFORMANCE
Gerado em: 12/01/2026 às 14:58

RESUMO EXECUTIVO:
• Total de Pautas: 909
• Visualizações: 1.234.567
• Taxa de Vinculação: 85,2%

TOP 10 PAUTAS MAIS VISTAS:
1. [Título da pauta] - 15.000 views
...
```

## 🎨 Integração com Google Docs

### Formatação Preservada
- ✅ **Títulos e subtítulos**: Hierarquia mantida
- ✅ **Bullets e numeração**: Listas estruturadas
- ✅ **Negrito e itálico**: Ênfases preservadas
- ✅ **Tabelas**: Estrutura de dados mantida
- ✅ **Quebras de linha**: Espaçamento correto

### Fluxo Recomendado
1. Capture PNG para elementos visuais (gráficos, cards)
2. Copie texto estruturado para conteúdo
3. No Google Docs: Cole texto primeiro, depois insira PNGs
4. Ajuste layout conforme necessário

## 🚨 Limitações e Considerações

### Performance
- Capturas podem levar 2-5 segundos dependendo do tamanho do conteúdo
- Recomendado fechar abas desnecessárias durante a captura
- Em dispositivos móveis, algumas funcionalidades são limitadas

### Segurança
- Todas as operações são realizadas localmente no navegador
- Nenhum dado é enviado para servidores externos
- HTML2Canvas é carregado de CDN confiável (cdnjs.cloudflare.com)

### Browser Storage
- Arquivos grandes podem impactar temporariamente a performance
- Downloads são gerenciados pelo navegador (pasta de Downloads padrão)

## 🔄 Atualizações e Manutenção

### Versionamento
- Sistema gera timestamps únicos para evitar conflitos de arquivos
- JSON inclui metadados de versão e origem dos dados

### Monitoramento
- Console do navegador registra erros detalhados
- Sistema de notificações informa sucesso/falha das operações
- Feedback visual em tempo real para o usuário

---

**📝 Nota**: Essas funcionalidades foram integradas diretamente nos geradores Python (`gerar_main_page.py` e `gerar_apresentacao.py`), garantindo que sempre estejam disponíveis quando os arquivos HTML forem regenerados.