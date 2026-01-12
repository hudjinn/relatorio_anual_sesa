# Guia Explicativo - Dashboard e Apresentação SESA 2025

## 📊 O que são esses dados?

Este relatório analisa a **performance das publicações digitais** da Secretaria da Saúde do Ceará durante todo o ano de 2025. Os dados vêm de duas fontes principais:

- **Google Analytics**: Mostra quantas pessoas visitaram e interagiram com cada notícia
- **Arquivo de Conteúdo**: Contém informações sobre quem escreveu, qual área, tema, etc.

## 🔍 Como foram obtidos os resultados?

### 1. **Top Pautas Mais Visualizadas**
**O que mostra:** As 5 ou 10 notícias que mais pessoas leram em 2025

**Como foi calculado:**
- Pegamos todas as notícias publicadas, isso leva em consideração pautas arquivadas, rascunhos e ativas
- Somamos o número de visualizações de cada notícia
- Ordenamos do maior para o menor número de visualizações
- Mostramos as primeiras colocadas

**Como explicar:** "Essas são as notícias que mais chamaram a atenção do público. Quanto maior a barra, mais gente leu aquela notícia."

---

### 2. **Top Pautas com Maior Engajamento**
**O que mostra:** As notícias onde as pessoas mais interagiram (clicaram, compartilharam, etc.)

**Como foi calculado:**
- Para cada notícia, contamos quantas "ações" as pessoas fizeram (cliques, compartilhamentos, downloads)
- Ordenamos do maior para o menor número de eventos/interações
- Mostramos as que tiveram mais engajamento

**Como explicar:** "Essas notícias não só foram lidas, mas as pessoas também interagiram bastante com elas - clicaram em links, baixaram arquivos, etc."

---

### 3. **Visualizações por Mês**
**O que mostra:** Em qual mês as notícias publicadas tiveram mais sucesso

**Como foi calculado:**
- Separamos as notícias por mês de publicação (janeiro, fevereiro, etc.)
- Somamos todas as visualizações das notícias de cada mês
- Criamos um gráfico de linha mostrando a evolução

**Como explicar:** "Este gráfico mostra em que meses do ano publicamos conteúdo que teve maior alcance. Se março está alto, significa que as notícias publicadas em março foram muito vistas."

---

### 4. **Performance por Áreas da SESA**
**O que mostra:** Quais setores/áreas da SESA têm conteúdo que mais interessou ao público

**Como foi calculado:**
- Agrupamos as notícias por área (SEVIG, Gabinete, SEADE, etc.)
- Somamos as visualizações de cada área
- Ordenamos da área com mais visualizações para a com menos

**Como explicar:** "Mostra quais setores da SESA publicam conteúdo que mais atrai o público. Importante: 76,8% das notícias não têm área definida, então há muito espaço para melhorar essa classificação."

---

## 📈 Estatísticas Gerais

### **914 Pautas Publicadas**
- **O que é:** Total de notícias/conteúdo publicado em 2025
- **Como contar:** Simplesmente contamos linha por linha no arquivo de dados

### **271K+ Visualizações Totais** 
- **O que é:** Quantas vezes as pessoas visitaram alguma notícia da SESA
- **Como contar:** Somamos o número de visualizações de todas as 914 notícias

### **213 Pautas com Metadata**
- **O que é:** Notícias que têm informações completas (autor, área, tema, etc.)
- **Como contar:** Contamos quantas notícias têm pelo menos uma informação além do título

### **23,2% Taxa de Classificação**
- **O que é:** Percentual de notícias que têm informações organizadas
- **Como calcular:** (213 notícias com info ÷ 914 total) × 100 = 23,2%

---

## 🎯 Como interpretar os resultados?

### ✅ **Pontos Positivos:**
- **Alto volume:** 914 notícias = boa produtividade
- **Bom alcance:** 271K visualizações = público interessado
- **Temas relevantes:** Notícias sobre prevenção têm destaque

### ⚠️ **Oportunidades de Melhoria:**
- **76,8% das notícias sem classificação de área** → Precisa organizar melhor
- **Apenas 23,2% com informações completas** → Falta padronização
- **Grandes diferenças entre áreas** → Algumas precisam de mais apoio

---

## 💡 Para Apresentações

**Linguagem simples para explicar:**

1. **"Medimos o sucesso das nossas notícias"** (em vez de "analisamos métricas")
2. **"Quantas pessoas leram"** (em vez de "visualizações") 
3. **"Como as pessoas interagiram"** (em vez de "engajamento")
4. **"Organizamos por mês/área"** (em vez de "segmentamos dados")
5. **"Precisa melhorar a organização"** (em vez de "otimizar metadata")

### Exemplo de explicação completa:
*"Analisamos todas as 914 notícias que a SESA publicou em 2025 para entender quais temas mais interessam ao público. Descobrimos que assuntos de prevenção são os mais lidos, e que precisamos organizar melhor nossas publicações por área para fazer análises mais precisas no futuro."*

---

## 📋 Dados Técnicos (para referência)

- **Fonte primária:** dados_processados.csv (914 registros)
- **Período:** 01/01/2025 a 31/12/2025
- **Ferramenta:** Google Analytics + arquivo de conteúdo
- **Processamento:** Python com pandas
- **Visualização:** Matplotlib para gráficos

---

*Este guia foi criado para facilitar a explicação dos resultados para qualquer público, independente do conhecimento técnico.*