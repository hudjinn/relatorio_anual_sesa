#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import re
import unicodedata
from datetime import datetime
from difflib import SequenceMatcher
import requests
from bs4 import BeautifulSoup
import time
import sys
import os

def normalizar_url_para_comparacao(url):
    """Normaliza URL para detectar duplicatas com variações"""
    if pd.isna(url):
        return ''
    
    url = str(url).strip()
    
    # Remove caracteres especiais e de controle
    url = ''.join(char for char in url if ord(char) < 127)
    
    # Remove acentos e normaliza
    url_nfd = unicodedata.normalize('NFD', url)
    url_sem_acentos = ''.join(char for char in url_nfd if unicodedata.category(char) != 'Mn')
    
    # Converte para lowercase
    url_norm = url_sem_acentos.lower()
    
    # Remove pontuação extra e espaços
    url_norm = re.sub(r'[^\w/\-]', '', url_norm)
    
    # Normaliza hífens múltiplos
    url_norm = re.sub(r'-+', '-', url_norm)
    
    return url_norm

def calcular_similaridade_url(url1, url2):
    """Calcula similaridade entre duas URLs"""
    url1_norm = normalizar_url_para_comparacao(url1)
    url2_norm = normalizar_url_para_comparacao(url2)
    
    return SequenceMatcher(None, url1_norm, url2_norm).ratio()

def detectar_urls_duplicadas(df_ga):
    """Detecta e remove URLs duplicadas com variações"""
    print("Detectando URLs duplicadas com variações...")
    
    df_ga = df_ga.copy()
    urls_para_remover = set()
    urls_processadas = set()
    
    # Ordena por visualizações (descendente) para priorizar URLs com mais views
    df_ordenado = df_ga.sort_values('visualizacoes', ascending=False)
    
    for i, row1 in df_ordenado.iterrows():
        if i in urls_para_remover or i in urls_processadas:
            continue
            
        url1 = row1['caminho_pagina']
        urls_processadas.add(i)
        
        # Procura URLs similares
        for j, row2 in df_ordenado.iterrows():
            if i >= j or j in urls_para_remover or j in urls_processadas:
                continue
                
            url2 = row2['caminho_pagina']
            
            # Otimização: se as URLs têm datas diferentes, provavelmente são matérias diferentes
            data1 = re.search(r'/(\d{4}/\d{1,2}/\d{1,2})/', url1)
            data2 = re.search(r'/(\d{4}/\d{1,2}/\d{1,2})/', url2)
            
            if data1 and data2 and data1.group(1) != data2.group(1):
                continue
            
            # Calcula similaridade
            similaridade = calcular_similaridade_url(url1, url2)
            
            # Se URLs são muito similares (>85% de similaridade) ou uma contém a outra
            if similaridade > 0.85:
                # Remove a URL com menos visualizações
                urls_para_remover.add(j)
                print(f"Removendo duplicata: {url2[:80]}... ({row2['visualizacoes']} views)")
                print(f"  Mantendo: {url1[:80]}... ({row1['visualizacoes']} views)")
    
    # Remove as URLs duplicadas
    df_limpo = df_ga.drop(urls_para_remover).reset_index(drop=True)
    
    print(f"URLs duplicadas removidas: {len(urls_para_remover)}")
    print(f"Registros restantes: {len(df_limpo)}")
    
    return df_limpo
import os

def normalizar_reporter(reporter):
    """Normaliza nomes de reporters removendo Casa Civil e outros prefixos"""
    if pd.isna(reporter) or reporter == '' or reporter == '-':
        return 'Não informado'
    
    reporter = str(reporter).strip()
    
    # Se for apenas "Casa Civil" ou variações, retorna "Não informado"
    if reporter.lower() in ['casa civil', 'gabinete', 'ascom']:
        return 'Não informado'
    
    # Remove prefixos organizacionais
    prefixos_remover = [
        'Casa Civil/',
        'Casa civil/',
        'CASA CIVIL/',
        'Gabinete/',
        'GABINETE/',
        'Ascom/',
        'ASCOM/',
        'SEVIG/',
        'SEADE/',
        'SEAPS/'
    ]
    
    for prefixo in prefixos_remover:
        if reporter.startswith(prefixo):
            reporter = reporter[len(prefixo):].strip()
            break
    
    # Se sobrou apenas espaços ou ficou vazio, retorna 'Não informado'
    if not reporter.strip():
        return 'Não informado'
    
    return reporter.strip()

def normalizar_area(area):
    """Normaliza e padroniza nomes de áreas para evitar duplicações"""
    if pd.isna(area) or area == '' or area == '-':
        return 'Não informado'
    
    area = str(area).strip()
    
    # Dicionário de normalizações
    normalizacoes = {
        # Capitalizações
        'casa civil': 'Casa Civil',
        'gabinete': 'Gabinete',
        'ascom': 'Ascom',
        
        # Variações de "Não informado"
        'não identificado': 'Não informado',
        'nao informado': 'Não informado',
        'nao identificado': 'Não informado',
        
        # Abreviações padronizadas
        'hsm': 'HSM',
        'hsj': 'HSJ',
        'svo': 'SVO',
        'srfor': 'SRFOR',
        'cesau': 'CESAU',
        'hias': 'HIAS',
        'ccc': 'CCC',
        'cderm': 'CDERM',
        'ccad': 'CCAD',
        
        # Combinações problemáticas - padronizar ordem
        'casa civil/ sepgi': 'Casa Civil/SEPGI',
        'sepgi/ seaps': 'SEPGI/SEAPS',
        'sevig/ seaps': 'SEVIG/SEAPS',
        'seade/seaps': 'SEADE/SEAPS',
        'seaps/seade': 'SEADE/SEAPS',  # Mesma ordem
        'seade/sevig': 'SEADE/SEVIG',
        'sevig/seade': 'SEADE/SEVIG',  # Mesma ordem
        'seaps/ hias/ ccc': 'SEAPS/HIAS/CCC',
        'hias/ sevig': 'HIAS/SEVIG',
        'hsj/ sevig': 'HSJ/SEVIG',
        'cderm/ ccad/ sevig': 'CDERM/CCAD/SEVIG',
        'seaps/ gabinete': 'SEAPS/Gabinete',
        'seaps/ seade': 'SEADE/SEAPS',  # Mesma ordem
        'dona libânia/ telessaúde': 'Dona Libânia/Telessaúde',
        'seade/ sepgi': 'SEADE/SEPGI'
    }
    
    # Aplica normalização do dicionário
    area_lower = area.lower()
    if area_lower in normalizacoes:
        return normalizacoes[area_lower]
    
    # Normalização geral de siglas (maiúsculas)
    siglas = ['SEVIG', 'SEADE', 'SEAPS', 'SEPGI', 'HSM', 'HSJ', 'SVO', 'SRFOR', 
              'CESAU', 'HIAS', 'CCC', 'CDERM', 'CCAD', 'CONASS', 'SEPLAG', 'SEINFRA']
    
    for sigla in siglas:
        if area.upper() == sigla:
            return sigla
    
    # Capitalização padrão para outras palavras
    palavras_especiais = {
        'gabinete': 'Gabinete',
        'casa civil': 'Casa Civil',
        'ascom': 'Ascom',
        'ouvidoria': 'Ouvidoria'
    }
    
    area_lower = area.lower()
    if area_lower in palavras_especiais:
        return palavras_especiais[area_lower]
    
    return area

def tratar_valores_nulos(valor):
    """Trata valores nulos, vazios e hífens como 'Não informado'"""
    if pd.isna(valor) or valor == '' or valor == '-':
        return 'Não informado'
    return str(valor).strip()

def normalizar_texto(texto):
    """Remove acentos e normaliza caracteres especiais para comparação"""
    if pd.isna(texto) or texto == '':
        return ''
    texto = str(texto)
    texto_nfd = unicodedata.normalize('NFD', texto)
    sem_acentos = ''.join(char for char in texto_nfd if unicodedata.category(char) != 'Mn')
    return sem_acentos.strip().lower()

def extrair_palavras_chave(texto):
    """Extrai palavras-chave de um texto para matching"""
    if pd.isna(texto) or texto == '':
        return set()
    
    texto_norm = normalizar_texto(texto)
    palavras = re.findall(r'\b\w+\b', texto_norm)
    stopwords = {'de', 'da', 'do', 'dos', 'das', 'em', 'no', 'na', 'nos', 'nas', 'e', 'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas', 'para', 'por', 'com', 'se', 'que', 'mais', 'seu', 'sua', 'seus', 'suas', 'este', 'esta', 'estes', 'estas', 'esse', 'essa', 'esses', 'essas'}
    palavras_filtradas = {p for p in palavras if len(p) > 3 and p not in stopwords}
    return palavras_filtradas

def calcular_similaridade(texto1, texto2):
    """Calcula similaridade entre dois textos baseado em palavras-chave"""
    palavras1 = extrair_palavras_chave(texto1)
    palavras2 = extrair_palavras_chave(texto2)
    
    if len(palavras1) == 0 or len(palavras2) == 0:
        return 0
    
    intersecao = len(palavras1.intersection(palavras2))
    uniao = len(palavras1.union(palavras2))
    
    return intersecao / uniao if uniao > 0 else 0

def extrair_ano_periodo_csv(arquivo_ga):
    """Extrai o ano do período das linhas 8-9 do CSV do Google Analytics"""
    try:
        with open(arquivo_ga, 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        
        # Linha 8: Data de início
        # Linha 9: Data de término
        if len(linhas) >= 9:
            linha_inicio = linhas[7].strip()  # Linha 8 (índice 7)
            linha_fim = linhas[8].strip()     # Linha 9 (índice 8)
            
            # Extrai ano da data de início (formato: # Data de início: YYYYMMDD)
            match_inicio = re.search(r'(\d{4})\d{4}', linha_inicio)
            if match_inicio:
                return int(match_inicio.group(1))
        
        # Fallback: tenta extrair do nome do arquivo
        match_arquivo = re.search(r'(\d{4})', os.path.basename(arquivo_ga))
        if match_arquivo:
            return int(match_arquivo.group(1))
            
        # Default: 2025
        return 2025
        
    except Exception as e:
        print(f"Erro ao extrair ano do CSV: {e}")
        return 2025

def buscar_titulo_real(url):
    """Busca o título real da pauta via web scraping"""
    if pd.isna(url) or not url.startswith('/'):
        return None
        
    try:
        # Monta URL completa
        url_completa = f"https://www.saude.ce.gov.br{url}"
        
        # Headers para simular um browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Faz a requisição
        response = requests.get(url_completa, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Procura por elemento com classe '-bold'
            titulo_element = soup.find(class_='-bold')
            if titulo_element:
                return titulo_element.get_text().strip()
            
            # Fallback: procura por h1, h2 ou title
            for tag in ['h1', 'h2', 'title']:
                element = soup.find(tag)
                if element:
                    titulo = element.get_text().strip()
                    if titulo and titulo != 'Secretaria da Saúde':
                        return titulo
                        
        return None
        
    except Exception as e:
        print(f"Erro ao buscar título de {url}: {e}")
        return None

def extrair_data_da_url(url):
    """Extrai data da URL no formato /2025/12/31/"""
    if pd.isna(url):
        return None
    
    padrao = r'/(\d{4})/(\d{1,2})/(\d{1,2})/'
    match = re.search(padrao, str(url))
    
    if match:
        ano, mes, dia = match.groups()
        try:
            data = datetime(int(ano), int(mes), int(dia))
            return data.strftime('%d/%m/%Y')
        except ValueError:
            return None
    return None

def processar_google_analytics(arquivo_ga=None, ano_filtro=None):
    """Processa o arquivo do Google Analytics"""
    print("Carregando dados do Google Analytics...")
    
    # Define arquivo padrão se não fornecido
    if arquivo_ga is None:
        arquivo_ga = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/Dados Brutos/Páginas_e_telas_Caminho_da_página_e_classe_da_tela.csv"
    
    # Extrai ano do arquivo se não fornecido
    if ano_filtro is None:
        ano_filtro = extrair_ano_periodo_csv(arquivo_ga)
    
    print(f"Processando dados para o ano: {ano_filtro}")
    
    # Encontra linha de início dos dados
    with open(arquivo_ga, 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    
    linha_inicio = 0
    for i, linha in enumerate(linhas):
        if linha.startswith('Caminho da página'):
            linha_inicio = i
            break
    
    # Carrega dados
    df_ga = pd.read_csv(arquivo_ga, skiprows=linha_inicio)
    df_ga.columns = ['caminho_pagina', 'visualizacoes', 'usuarios_ativos', 
                     'views_por_usuario', 'tempo_engajamento', 'eventos', 
                     'eventos_principais', 'receita']
    
    # Filtra apenas URLs de pautas do ano especificado
    padrao_pauta = rf'/{ano_filtro}/\d{{1,2}}/\d{{1,2}}/'
    df_pautas = df_ga[df_ga['caminho_pagina'].str.contains(padrao_pauta, na=False)].copy()
    
    print(f"Encontradas {len(df_pautas)} pautas de {ano_filtro} no Google Analytics")
    
    # Remove URLs duplicadas com variações antes do processamento
    df_pautas = detectar_urls_duplicadas(df_pautas)
    
    # Extrai informações da URL
    df_pautas['data_url'] = df_pautas['caminho_pagina'].apply(extrair_data_da_url)
    df_pautas['titulo_url'] = df_pautas['caminho_pagina'].apply(lambda x: 
        re.search(r'/\d{4}/\d{1,2}/\d{1,2}/([^/]+)/?$', str(x)).group(1).replace('-', ' ').replace('_', ' ').title() 
        if re.search(r'/\d{4}/\d{1,2}/\d{1,2}/([^/]+)/?$', str(x)) else ''
    )
    
    # Busca títulos reais via web scraping (para os top 20 mais visualizados)
    print("Buscando títulos reais das principais pautas...")
    df_top = df_pautas.nlargest(20, 'visualizacoes').copy()
    df_pautas['titulo_real'] = None
    
    for idx, row in df_top.iterrows():
        titulo_real = buscar_titulo_real(row['caminho_pagina'])
        if titulo_real:
            df_pautas.loc[idx, 'titulo_real'] = titulo_real
            print(f"✓ Título encontrado: {titulo_real[:60]}...")
        time.sleep(0.5)  # Pausa para não sobrecarregar o servidor
    
    # Remove registros inválidos
    df_pautas = df_pautas.dropna(subset=['data_url'])
    
    print(f"Após limpeza: {len(df_pautas)} pautas válidas")
    
    return df_pautas

def processar_conteudo(arquivo_conteudo=None):
    """Processa o arquivo de conteúdo"""
    print("Carregando dados de conteúdo...")
    
    if arquivo_conteudo is None:
        arquivo_conteudo = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/Dados Brutos/2025 Sesa - Relatório Geral 2025 - CONTEÚDO.csv"
    
    # Carrega pulando a primeira linha (cabeçalho extra)
    df_conteudo = pd.read_csv(arquivo_conteudo, skiprows=1)
    
    # Remove linhas vazias
    df_conteudo = df_conteudo.dropna(subset=['Data', 'Pauta'])
    
    # Converte data para formato padrão
    df_conteudo['data_formatada'] = pd.to_datetime(df_conteudo['Data'], format='%d/%m', errors='coerce')
    df_conteudo['data_formatada'] = df_conteudo['data_formatada'].apply(lambda x: x.replace(year=2025) if pd.notna(x) else None)
    df_conteudo['data_publicacao'] = df_conteudo['data_formatada'].apply(lambda x: x.strftime('%d/%m/%Y') if pd.notna(x) else None)
    
    # Trata valores nulos e normaliza áreas
    for col in ['Pauta', 'Subárea/ Célula', 'Repórter', 'Arte gráfica', 'Tema (tag)']:
        df_conteudo[col] = df_conteudo[col].apply(tratar_valores_nulos)
    
    # Normaliza área separadamente
    df_conteudo['Área'] = df_conteudo['Área'].apply(normalizar_area)
    
    print(f"Carregados {len(df_conteudo)} registros de conteúdo")
    
    return df_conteudo

def fazer_vinculacao(df_ga, df_conteudo):
    """Faz vinculação inteligente entre as bases - BASE PRINCIPAL: GOOGLE ANALYTICS"""
    print("Fazendo vinculação inteligente entre bases...")
    print("Base principal: Google Analytics (todas as pautas serão preservadas)")
    
    df_resultado = []
    matches_encontrados = 0
    conteudos_utilizados = set()  # Para evitar reutilização do mesmo conteúdo
    
    # ITERA SOBRE O GOOGLE ANALYTICS (base principal)
    for idx_ga, row_ga in df_ga.iterrows():
        melhor_match = None
        melhor_score = 0
        melhor_idx = None
        
        # Tenta encontrar match no arquivo de conteúdo
        for idx_conteudo, row_conteudo in df_conteudo.iterrows():
            # Se este conteúdo já foi usado, pula
            if idx_conteudo in conteudos_utilizados:
                continue
                
            score = 0
            
            # Similaridade de título
            similaridade_titulo = calcular_similaridade(row_ga['titulo_url'], row_conteudo['Pauta'])
            score += similaridade_titulo * 0.8
            
            # Bonus se as datas coincidem
            if row_ga['data_url'] == row_conteudo['data_publicacao']:
                score += 0.3
            
            # Bonus se há palavras-chave em comum
            palavras_url = extrair_palavras_chave(row_ga['caminho_pagina'])
            palavras_pauta = extrair_palavras_chave(row_conteudo['Pauta'])
            if len(palavras_url.intersection(palavras_pauta)) > 0:
                score += 0.2
            
            if score > melhor_score and score > 0.3:
                melhor_score = score
                melhor_match = row_conteudo
                melhor_idx = idx_conteudo
        
        # Cria registro baseado no GOOGLE ANALYTICS (sempre incluído)
        # Usa título real se disponível, senão título da URL
        titulo_final = row_ga.get('titulo_real') if pd.notna(row_ga.get('titulo_real')) else row_ga['titulo_url']
        
        novo_registro = {
            # Dados obrigatórios do Google Analytics
            'caminho_pagina': row_ga['caminho_pagina'],
            'url_completa': f"https://www.saude.ce.gov.br{row_ga['caminho_pagina']}",
            'titulo_ga': titulo_final,  # Título do Google Analytics (real ou URL)
            'titulo_url': row_ga['titulo_url'],  # Título extraído da URL
            'titulo_real': row_ga.get('titulo_real'),  # Título real capturado
            'visualizacoes': row_ga['visualizacoes'],
            'usuarios_ativos': row_ga['usuarios_ativos'],
            'views_por_usuario': row_ga['views_por_usuario'],
            'tempo_engajamento': row_ga['tempo_engajamento'],
            'eventos': row_ga['eventos'],
            'eventos_principais': row_ga['eventos_principais'],
            'receita': row_ga['receita']
        }
        
        if melhor_match is not None:
            # Marca este conteúdo como usado
            conteudos_utilizados.add(melhor_idx)
            
            # Dados do conteúdo encontrados
            novo_registro['titulo'] = melhor_match['Pauta']  # Prioriza título do conteúdo
            novo_registro['data_publicacao'] = melhor_match['data_publicacao']
            novo_registro['area'] = normalizar_area(melhor_match['Área'])
            novo_registro['subarea'] = melhor_match['Subárea/ Célula']
            novo_registro['reporter'] = normalizar_reporter(melhor_match['Repórter'])
            novo_registro['arte_grafica'] = melhor_match['Arte gráfica']
            novo_registro['tema'] = melhor_match['Tema (tag)']
            novo_registro['site_proprio'] = melhor_match.get('Site próprio', 'Não informado')
            novo_registro['site_sesa'] = melhor_match.get('Site Sesa', 'Não informado')
            novo_registro['site_governo'] = melhor_match.get('Site Governo', 'Não informado')
            novo_registro['vinculado'] = True
            novo_registro['score_vinculacao'] = melhor_score
            matches_encontrados += 1
        else:
            # Usa dados da URL quando não há match
            novo_registro['titulo'] = titulo_final  # Usa título real se disponível
            novo_registro['data_publicacao'] = row_ga['data_url']
            novo_registro['area'] = 'Não informado'
            novo_registro['subarea'] = 'Não informado'
            novo_registro['reporter'] = 'Não informado'
            novo_registro['arte_grafica'] = 'Não informado'
            novo_registro['tema'] = 'Não informado'
            novo_registro['site_proprio'] = 'Não informado'
            novo_registro['site_sesa'] = 'Não informado'
            novo_registro['site_governo'] = 'Não informado'
            novo_registro['vinculado'] = False
            novo_registro['score_vinculacao'] = 0
        
        # Extração de dados temporais
        if novo_registro['data_publicacao']:
            try:
                data_obj = datetime.strptime(novo_registro['data_publicacao'], '%d/%m/%Y')
                novo_registro['mes_publicacao'] = data_obj.month
                novo_registro['ano_publicacao'] = data_obj.year
                
                meses_pt = {1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
                           5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
                           9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'}
                novo_registro['nome_mes'] = meses_pt.get(data_obj.month, 'Não informado')
            except (ValueError, TypeError):
                novo_registro['mes_publicacao'] = None
                novo_registro['ano_publicacao'] = None
                novo_registro['nome_mes'] = 'Não informado'
        else:
            novo_registro['mes_publicacao'] = None
            novo_registro['ano_publicacao'] = None
            novo_registro['nome_mes'] = 'Não informado'
        
        df_resultado.append(novo_registro)
    
    df_final = pd.DataFrame(df_resultado)
    
    # Remove duplicatas baseadas na URL (se houver)
    df_final = df_final.drop_duplicates(subset=['caminho_pagina'], keep='first')
    
    # Remove duplicatas baseadas no título (caso tenham sido vinculadas incorretamente)
    df_final = df_final.drop_duplicates(subset=['titulo'], keep='first')
    
    print(f"Vinculação concluída: {matches_encontrados}/{len(df_ga)} registros vinculados ({matches_encontrados/len(df_ga)*100:.1f}%)")
    print(f"Após remoção de duplicatas: {len(df_final)} registros únicos")
    
    return df_final

def gerar_rankings(df):
    """Gera rankings principais"""
    print("Gerando rankings...")
    
    rankings = {}
    
    # Top 10 pautas mais vistas (apenas com dados do GA)
    df_com_ga = df[df['vinculado'] == True]
    
    if len(df_com_ga) > 0:
        rankings['mais_vistas'] = df_com_ga.nlargest(10, 'visualizacoes')[
            ['titulo', 'visualizacoes', 'usuarios_ativos', 'data_publicacao', 'area', 'reporter', 'url_completa']
        ]
        
        # Top 10 com mais eventos
        rankings['mais_eventos'] = df_com_ga.nlargest(10, 'eventos')[
            ['titulo', 'eventos', 'visualizacoes', 'data_publicacao', 'area', 'reporter', 'url_completa']
        ]
        
        # Top 10 com mais engajamento
        rankings['mais_engajamento'] = df_com_ga.nlargest(10, 'tempo_engajamento')[
            ['titulo', 'tempo_engajamento', 'visualizacoes', 'data_publicacao', 'area', 'reporter', 'url_completa']
        ]
    else:
        # Se não há dados do GA, cria DataFrames vazios
        colunas_base = ['titulo', 'visualizacoes', 'usuarios_ativos', 'data_publicacao', 'area', 'reporter', 'url_completa']
        rankings['mais_vistas'] = pd.DataFrame(columns=colunas_base)
        rankings['mais_eventos'] = pd.DataFrame(columns=['titulo', 'eventos', 'visualizacoes', 'data_publicacao', 'area', 'reporter', 'url_completa'])
        rankings['mais_engajamento'] = pd.DataFrame(columns=['titulo', 'tempo_engajamento', 'visualizacoes', 'data_publicacao', 'area', 'reporter', 'url_completa'])
    
    return rankings

def gerar_analises_temporais(df):
    """Gera análises temporais"""
    print("Gerando análises temporais...")
    
    analises = {}
    
    # Dicionário de meses
    meses_pt = {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }
    
    # Publicações por mês (todas as pautas, não só vinculadas)
    pub_mes = df.groupby('mes_publicacao').agg({
        'titulo': 'count',
        'visualizacoes': ['sum', 'mean'],
        'usuarios_ativos': 'sum',
        'eventos': 'sum'
    }).round(2)
    
    pub_mes.columns = ['total_publicacoes', 'total_views', 'media_views', 'total_usuarios', 'total_eventos']
    pub_mes = pub_mes.reset_index()
    pub_mes['nome_mes'] = pub_mes['mes_publicacao'].map(meses_pt)
    analises['por_mes'] = pub_mes.sort_values('mes_publicacao')
    
    # Publicações por área (todas as pautas)
    pub_area = df.groupby('area').agg({
        'titulo': 'count',
        'visualizacoes': ['sum', 'mean'],
        'usuarios_ativos': 'sum',
        'eventos': 'sum'
    }).round(2)
    
    pub_area.columns = ['total_publicacoes', 'total_views', 'media_views', 'total_usuarios', 'total_eventos']
    analises['por_area'] = pub_area.sort_values('total_views', ascending=False).reset_index()
    
    # Publicações por repórter (apenas os identificados)
    df_rep = df[df['reporter'] != 'Não informado']
    if len(df_rep) > 0:
        pub_rep = df_rep.groupby('reporter').agg({
            'titulo': 'count',
            'visualizacoes': ['sum', 'mean'],
            'usuarios_ativos': 'sum',
            'eventos': 'sum'
        }).round(2)
        
        pub_rep.columns = ['total_publicacoes', 'total_views', 'media_views', 'total_usuarios', 'total_eventos']
        pub_rep = pub_rep.reset_index()
        
        # Adiciona coluna de views por pauta
        pub_rep['views_por_pauta'] = (pub_rep['total_views'] / pub_rep['total_publicacoes']).round(2)
        
        analises['por_reporter'] = pub_rep.sort_values('total_views', ascending=False)
    else:
        analises['por_reporter'] = pd.DataFrame()
    
    return analises

def calcular_estatisticas(df):
    """Calcula estatísticas gerais"""
    print("Calculando estatísticas gerais...")
    
    # Separa dados vinculados e não vinculados
    df_vinculado = df[df['vinculado'] == True]
    
    stats = {
        'total_pautas': len(df),  # Todas as pautas do conteúdo
        'total_visualizacoes': int(df['visualizacoes'].sum()),
        'total_usuarios': int(df['usuarios_ativos'].sum()),
        'total_eventos': int(df['eventos'].sum()),
        'registros_vinculados': len(df_vinculado),
        'taxa_vinculacao': (len(df_vinculado) / len(df) * 100) if len(df) > 0 else 0,
        'tempo_medio_engajamento': df_vinculado['tempo_engajamento'].mean() if len(df_vinculado) > 0 else 0,
    }
    
    # Datas do período
    datas_validas = df['data_publicacao'].dropna()
    if len(datas_validas) > 0:
        datas_obj = pd.to_datetime(datas_validas, format='%d/%m/%Y')
        stats['periodo_inicio'] = datas_obj.min().strftime('%d/%m/%Y')
        stats['periodo_fim'] = datas_obj.max().strftime('%d/%m/%Y')
    else:
        stats['periodo_inicio'] = 'N/A'
        stats['periodo_fim'] = 'N/A'
    
    return stats

def salvar_resultados(df, rankings, analises, stats):
    """Salva todos os resultados em arquivos CSV"""
    print("Salvando resultados...")
    
    base_path = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/"
    
    # Dataset principal
    df.to_csv(f"{base_path}dados_processados.csv", index=False, encoding='utf-8')
    
    # Rankings
    rankings['mais_vistas'].to_csv(f"{base_path}ranking_mais_vistas.csv", index=False, encoding='utf-8')
    rankings['mais_eventos'].to_csv(f"{base_path}ranking_mais_eventos.csv", index=False, encoding='utf-8')
    rankings['mais_engajamento'].to_csv(f"{base_path}ranking_mais_engajamento.csv", index=False, encoding='utf-8')
    
    # Análises
    analises['por_mes'].to_csv(f"{base_path}analise_por_mes.csv", index=False, encoding='utf-8')
    analises['por_area'].to_csv(f"{base_path}analise_por_area.csv", index=False, encoding='utf-8')
    analises['por_reporter'].to_csv(f"{base_path}analise_por_reporter.csv", index=False, encoding='utf-8')
    
    # Estatísticas
    stats_df = pd.DataFrame([stats])
    stats_df.to_csv(f"{base_path}estatisticas_gerais.csv", index=False, encoding='utf-8')
    
    print("Resultados salvos com sucesso!")

def main(arquivo_ga=None, arquivo_conteudo=None, ano=None):
    """Função principal do ETL"""
    # Define arquivos padrão se não fornecidos
    if arquivo_ga is None:
        arquivo_ga = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/Dados Brutos/Páginas_e_telas_Caminho_da_página_e_classe_da_tela.csv"
    
    if arquivo_conteudo is None:
        arquivo_conteudo = "/home/jefferson.galvao/Documentos/personal/analise-sesa-2025/Dados Brutos/2025 Sesa - Relatório Geral 2025 - CONTEÚDO.csv"
    
    # Extrai ano se não fornecido
    if ano is None:
        ano = extrair_ano_periodo_csv(arquivo_ga)
    
    print(f"INICIANDO ETL SESA {ano}")
    print("=" * 50)
    
    # 1. Processa dados
    df_ga = processar_google_analytics(arquivo_ga, ano)
    df_conteudo = processar_conteudo(arquivo_conteudo)
    
    # 2. Faz vinculação (BASE: CONTEÚDO)
    df_final = fazer_vinculacao(df_ga, df_conteudo)
    
    # 3. Gera análises
    rankings = gerar_rankings(df_final)
    analises = gerar_analises_temporais(df_final)
    stats = calcular_estatisticas(df_final)
    
    # 4. Salva resultados
    salvar_resultados(df_final, rankings, analises, stats)
    
    # 5. Mostra resumo
    print("\nRESUMO DOS RESULTADOS:")
    print(f"Total de pautas: {stats['total_pautas']:,}")
    print(f"Total de visualizações: {stats['total_visualizacoes']:,}")
    print(f"Total de eventos: {stats['total_eventos']:,}")
    print(f"Taxa de vinculação: {stats['taxa_vinculacao']:.1f}%")
    print(f"Período: {stats['periodo_inicio']} até {stats['periodo_fim']}")
    
    print("\nTOP 5 PAUTAS MAIS VISTAS:")
    if len(rankings['mais_vistas']) > 0:
        for i, (_, row) in enumerate(rankings['mais_vistas'].head().iterrows(), 1):
            titulo = row['titulo'][:60] + '...' if len(str(row['titulo'])) > 60 else row['titulo']
            print(f"{i}. {titulo} | {int(row['visualizacoes']):,} views")
    else:
        print("(Nenhuma pauta com dados do Google Analytics)")
    
    print("\nETL CONCLUÍDO COM SUCESSO!")
    print("=" * 50)

if __name__ == "__main__":
    # Suporte a argumentos de linha de comando
    if len(sys.argv) > 1:
        arquivo_ga = sys.argv[1] if len(sys.argv) > 1 else None
        arquivo_conteudo = sys.argv[2] if len(sys.argv) > 2 else None
        ano = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else None
        main(arquivo_ga, arquivo_conteudo, ano)
    else:
        main()