#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataProcessor - Processa, limpa e enriquece dados
"""

import pandas as pd
import numpy as np
import re
import unicodedata
from datetime import datetime
from difflib import SequenceMatcher
import requests
from bs4 import BeautifulSoup
import time

from .base import ETLBase

class DataProcessor(ETLBase):
    """Processador de dados com limpeza, deduplicação e enriquecimento"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.processed_data = None
        self.statistics = {}
        
    def execute(self, ga_data: pd.DataFrame, content_data: pd.DataFrame = None):
        """Executa o processamento completo"""
        self.log("Iniciando processamento de dados...")
        
        if ga_data.empty:
            self.log("Dados GA vazios - não é possível processar", "ERROR")
            return False
        
        # 1. Limpa e normaliza dados básicos
        processed_df = self.clean_and_normalize(ga_data)
        
        # 2. Remove duplicatas inteligentemente
        processed_df = self.remove_duplicates(processed_df)
        
        # 3. Enriquece com dados de conteúdo se disponível
        if content_data is not None and not content_data.empty:
            processed_df = self.enrich_with_content_data(processed_df, content_data)
        
        # 4. Enriquece com web scraping (títulos reais)
        processed_df = self.enrich_with_web_scraping(processed_df)
        
        # 5. Calcula métricas derivadas
        processed_df = self.calculate_derived_metrics(processed_df)
        
        # 6. Categoriza por área
        processed_df = self.categorize_by_area(processed_df)
        
        self.processed_data = processed_df
        self.statistics = self.calculate_statistics(processed_df)
        
        self.log(f"Processamento concluído: {len(processed_df)} registros finais", "SUCCESS")
        return True
    
    def clean_and_normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpa e normaliza dados básicos"""
        self.log("Limpando e normalizando dados...")
        
        # Cópia do DataFrame
        df = df.copy()
        
        # Padroniza nomes de colunas com mapeamento mais flexível
        column_mapping = self._create_flexible_column_mapping(df.columns)
        df = df.rename(columns=column_mapping)
        
        self.log(f"Mapeamento de colunas aplicado: {column_mapping}")
        
        # Garante que colunas obrigatórias existam
        required_columns = ['url', 'views']
        for col in required_columns:
            if col not in df.columns:
                self.log(f"Erro: Coluna obrigatória '{col}' não encontrada após mapeamento", "ERROR")
                self.log(f"Colunas disponíveis: {list(df.columns)}", "ERROR")
                return df
        
        # Converte tipos de dados (com fallback para colunas que não existem)
        df['views'] = pd.to_numeric(df['views'], errors='coerce').fillna(0).astype(int)
        
        if 'users' in df.columns:
            df['users'] = pd.to_numeric(df['users'], errors='coerce').fillna(0).astype(int)
        else:
            df['users'] = 0
            self.log("Coluna 'users' não encontrada, definindo como 0", "WARNING")
            
        if 'events' in df.columns:
            df['events'] = pd.to_numeric(df['events'], errors='coerce').fillna(0).astype(int)
        else:
            df['events'] = 0
            self.log("Coluna 'events' não encontrada, definindo como 0", "WARNING")
        
        # Remove registros inválidos
        df = df[df['url'].str.startswith('/')]  # URLs válidas
        df = df[df['views'] > 0]  # Com visualizações
        
        # Normaliza URLs
        df['url_normalized'] = df['url'].apply(self.normalize_url_for_comparison)
        
        # Remove parâmetros desnecessários das URLs
        df['url_clean'] = df['url'].apply(self.clean_url)
        
        self.log(f"Dados normalizados: {len(df)} registros restantes")
        return df
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicatas usando similaridade de URL"""
        self.log("Removendo duplicatas inteligentemente...")
        
        if not self.config.ETL_CONFIG['duplicate_removal']:
            return df
        
        initial_count = len(df)
        threshold = self.config.ETL_CONFIG['similarity_threshold']
        
        # Agrupa por URL normalizada primeiro
        df_grouped = df.groupby('url_normalized').agg({
            'url': 'first',
            'url_clean': 'first', 
            'views': 'sum',
            'users': 'sum',
            'events': 'sum'
        }).reset_index()
        
        # Detecta duplicatas por similaridade
        duplicates_to_remove = []
        urls_processed = set()
        
        for i, row in df_grouped.iterrows():
            if i in duplicates_to_remove:
                continue
                
            current_url = row['url_normalized']
            if current_url in urls_processed:
                continue
                
            # Compara com URLs restantes
            for j, other_row in df_grouped.iloc[i+1:].iterrows():
                if j in duplicates_to_remove:
                    continue
                    
                similarity = self.calculate_url_similarity(current_url, other_row['url_normalized'])
                if similarity > threshold:
                    # Mantém a URL com mais visualizações
                    if row['views'] >= other_row['views']:
                        duplicates_to_remove.append(j)
                    else:
                        duplicates_to_remove.append(i)
                        break
            
            urls_processed.add(current_url)
        
        # Remove duplicatas identificadas
        df_deduplicated = df_grouped.drop(duplicates_to_remove).reset_index(drop=True)
        
        removed_count = initial_count - len(df_deduplicated)
        self.log(f"Duplicatas removidas: {removed_count} registros")
        
        return df_deduplicated
    
    def enrich_with_content_data(self, df: pd.DataFrame, content_data: pd.DataFrame) -> pd.DataFrame:
        """Enriquece dados com informações de conteúdo"""
        self.log("Enriquecendo com dados de conteúdo...")
        
        # Tenta fazer merge por URL
        if 'url' in content_data.columns:
            content_data['url_normalized'] = content_data['url'].apply(self.normalize_url_for_comparison)
            df = df.merge(content_data[['url_normalized', 'titulo', 'reporter']], 
                         on='url_normalized', how='left')
        
        return df
    
    def enrich_with_web_scraping(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enriquece com web scraping de títulos reais"""
        self.log("Iniciando web scraping de títulos...")
        
        # Pega apenas os top N para otimizar
        top_limit = self.config.ETL_CONFIG['top_content_limit']
        df_top = df.nlargest(top_limit, 'views').copy()
        
        scraped_titles = {}
        base_url = self.config.SCRAPING_CONFIG['base_url']
        timeout = self.config.SCRAPING_CONFIG['timeout']
        delay = self.config.SCRAPING_CONFIG['delay_between_requests']
        
        for idx, row in df_top.iterrows():
            try:
                url = f"{base_url}{row['url_clean']}"
                title = self.scrape_page_title(url, timeout)
                if title:
                    scraped_titles[row['url_normalized']] = title
                
                # Delay entre requests
                time.sleep(delay)
                
            except Exception as e:
                self.log(f"Erro no scraping de {row['url_clean']}: {e}", "WARNING")
                continue
        
        # Aplica os títulos scraped
        df['titulo_scraped'] = df['url_normalized'].map(scraped_titles)
        
        # Consolida título final (prioriza scraped, depois conteúdo, depois URL)
        df['titulo_final'] = df['titulo_scraped'].fillna(
            df.get('titulo', '')).fillna(
            df['url_clean'].apply(self.extract_title_from_url))
        
        scraped_count = df['titulo_scraped'].notna().sum()
        self.log(f"Web scraping concluído: {scraped_count} títulos obtidos")
        
        return df
    
    def calculate_derived_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calcula métricas derivadas"""
        self.log("Calculando métricas derivadas...")
        
        # Taxa de engajamento (eventos/visualizações)
        df['engagement_rate'] = np.where(df['views'] > 0, 
                                       df['events'] / df['views'], 0)
        
        # Score de performance combinado
        df['performance_score'] = (
            df['views'] * 0.5 + 
            df['events'] * 0.3 + 
            df['users'] * 0.2
        )
        
        # Rank por visualizações
        df['rank_views'] = df['views'].rank(method='dense', ascending=False)
        
        # Categoriza por performance
        df['performance_category'] = pd.cut(
            df['performance_score'], 
            bins=5, 
            labels=['Baixa', 'Regular', 'Boa', 'Muito Boa', 'Excelente']
        )
        
        return df
    
    def categorize_by_area(self, df: pd.DataFrame) -> pd.DataFrame:
        """Categoriza conteúdo por área baseado na URL"""
        self.log("Categorizando por área...")
        
        # Mapeamento de áreas por palavras-chave na URL
        area_keywords = {
            'Vigilância em Saúde': ['vigilancia', 'epidemiologia', 'surto', 'outbreak'],
            'Atenção Primária': ['atencao-primaria', 'psf', 'ubs', 'agente-saude'],
            'Hospitais e Urgência': ['hospital', 'emergencia', 'upa', 'samu', 'urgencia'],
            'Gestão': ['gestao', 'planejamento', 'administrativo', 'secretario'],
            'Campanhas': ['campanha', 'prevencao', 'vacina', 'imunizacao'],
            'Comunicação': ['nota', 'comunicado', 'imprensa', 'release'],
            'Outros': []  # Categoria padrão
        }
        
        def categorize_url(url):
            url_lower = url.lower()
            for area, keywords in area_keywords.items():
                if area == 'Outros':
                    continue
                if any(keyword in url_lower for keyword in keywords):
                    return area
            return 'Outros'
        
        df['area'] = df['url_clean'].apply(categorize_url)
        
        return df
    
    def calculate_statistics(self, df: pd.DataFrame) -> dict:
        """Calcula estatísticas gerais"""
        self.log("Calculando estatísticas...")
        
        stats = {
            'total_records': len(df),
            'total_views': df['views'].sum(),
            'total_users': df['users'].sum(), 
            'total_events': df['events'].sum(),
            'avg_views_per_page': df['views'].mean(),
            'avg_engagement_rate': df['engagement_rate'].mean(),
            'top_page_views': df['views'].max(),
            'processing_date': datetime.now().isoformat(),
            'year': self.year
        }
        
        return stats
    
    # Métodos auxiliares
    def normalize_url_for_comparison(self, url):
        """Normaliza URL para comparação"""
        if pd.isna(url):
            return ''
        
        url = str(url).strip()
        # Remove caracteres especiais e normaliza
        url_nfd = unicodedata.normalize('NFD', url)
        url_clean = ''.join(char for char in url_nfd if unicodedata.category(char) != 'Mn')
        url_clean = re.sub(r'[^\w/\-]', '', url_clean.lower())
        url_clean = re.sub(r'-+', '-', url_clean)
        
        return url_clean
    
    def clean_url(self, url):
        """Limpa URL removendo parâmetros"""
        if pd.isna(url):
            return ''
        
        # Remove parâmetros de query
        url = str(url).split('?')[0]
        # Remove fragmentos
        url = url.split('#')[0]
        return url
    
    def calculate_url_similarity(self, url1, url2):
        """Calcula similaridade entre URLs"""
        return SequenceMatcher(None, url1, url2).ratio()
    
    def scrape_page_title(self, url, timeout=30):
        """Faz scraping do título da página"""
        try:
            headers = {
                'User-Agent': self.config.SCRAPING_CONFIG['user_agent']
            }
            
            response = requests.get(url, timeout=timeout, headers=headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Tenta diferentes seletores
            selectors = self.config.SCRAPING_CONFIG['title_selectors']
            for selector in selectors:
                element = soup.select_one(selector)
                if element:
                    title = element.get_text(strip=True)
                    if title:
                        return title
                        
        except Exception:
            pass
            
        return None
    
    def extract_title_from_url(self, url):
        """Extrai título da URL quando não há título melhor"""
        if not url:
            return "Página Sem Título"
        
        # Remove prefixos e sufixos comuns
        title = url.strip('/')
        title = title.replace('-', ' ')
        title = title.replace('_', ' ')
        
        # Capitaliza palavras
        title = ' '.join(word.capitalize() for word in title.split('/') if word)
        
        return title[:100]  # Limita tamanho
    
    def _create_flexible_column_mapping(self, columns: list) -> dict:
        """Cria mapeamento flexível de colunas baseado em padrões"""
        mapping = {}
        used_targets = set()  # Para evitar mapeamentos duplicados
        
        # Padrões para identificar colunas (mais específicos primeiro)
        patterns = {
            'url': ['caminho.*página.*classe.*tela', 'caminho.*página', 'path.*page', 'url'],
            'views': ['^visualizações$', 'page.*views', 'views'],
            'users': ['usuários.*ativos', 'usuarios.*ativos', 'unique.*users', 'active.*users', 'usuários$', 'users'],
            'events': ['^contagem.*eventos$', '^eventos$', '^events$', 'total.*events'],
            'views_per_user': ['visualizações.*por.*usuário', 'views.*per.*user'],
            'engagement_time': ['tempo.*médio.*engajamento', 'avg.*engagement.*time', 'engagement.*time']
        }
        
        import re
        
        # Primeira passagem: mapear colunas com padrões mais específicos
        for col in columns:
            col_lower = col.lower().strip()
            for standard_name, pattern_list in patterns.items():
                if standard_name in used_targets:
                    continue
                    
                for pattern in pattern_list:
                    if re.search(pattern, col_lower):
                        mapping[col] = standard_name
                        used_targets.add(standard_name)
                        self.log(f"Mapeou '{col}' -> '{standard_name}'", "INFO")
                        break
                if col in mapping:  # Se já mapeou esta coluna, pare
                    break
        
        return mapping