#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utilitário para Injeção de Conteúdo no Portal SESA
Funções auxiliares para injetar conteúdo nas divs do portal base
"""

import os
import re

def injetar_conteudo_no_portal(arquivo_portal, marcador, conteudo):
    """
    Injeta conteúdo em uma div específica do portal base
    
    Args:
        arquivo_portal: Caminho para o arquivo HTML do portal
        marcador: Marcador onde o conteúdo será injetado (ex: 'CONTEUDO_DASHBOARD')
        conteudo: HTML a ser injetado
    """
    try:
        # Lê o arquivo atual
        with open(arquivo_portal, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Procura pelo marcador e injeta o conteúdo
        marcador_completo = f"<!-- {marcador} será injetado aqui -->"
        
        if marcador_completo not in html_content:
            print(f"⚠️ Marcador '{marcador}' não encontrado no portal")
            return False
            
        # Remove div de loading se existir
        div_id = marcador.replace('CONTEUDO_', '').lower()
        pattern_loading = rf'<div class="loading">.*?</div>\s*<!-- {marcador} será injetado aqui -->'
        
        if re.search(pattern_loading, html_content, re.DOTALL):
            html_content = re.sub(pattern_loading, f"<!-- {marcador} será injetado aqui -->", html_content, flags=re.DOTALL)
        
        # Injeta o conteúdo
        html_content = html_content.replace(marcador_completo, conteudo)
        
        # Salva o arquivo atualizado
        with open(arquivo_portal, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Conteúdo injetado em {marcador}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao injetar conteúdo em {marcador}: {e}")
        return False

def verificar_portal_existe(arquivo_portal="portal_sesa_2025.html"):
    """Verifica se o arquivo do portal base existe"""
    return os.path.exists(arquivo_portal)

def gerar_portal_se_necessario(arquivo_portal="portal_sesa_2025.html"):
    """Gera o portal base se ele não existir"""
    if not verificar_portal_existe(arquivo_portal):
        print("🔄 Portal base não encontrado, gerando...")
        import subprocess
        import sys
        
        result = subprocess.run([sys.executable, 'gerar_main_page_novo.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Portal base gerado com sucesso")
            return True
        else:
            print(f"❌ Erro ao gerar portal base: {result.stderr}")
            return False
    return True

def remover_loading_e_injetar(arquivo_portal, div_id, conteudo):
    """Remove a div de loading e injeta o conteúdo diretamente na div da aba"""
    try:
        with open(arquivo_portal, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Padrão para encontrar a div da aba e substituir seu conteúdo
        pattern = rf'(<div id="{div_id}" class="tab-content[^"]*">).*?(</div>)'
        
        # Novo conteúdo da div
        novo_conteudo_div = f'\\g<1>\n{conteudo}\n\\g<2>'
        
        # Substitui o conteúdo
        html_atualizado = re.sub(pattern, novo_conteudo_div, html_content, flags=re.DOTALL)
        
        if html_atualizado == html_content:
            print(f"⚠️ Div '{div_id}' não encontrada para injeção")
            return False
        
        # Salva o arquivo
        with open(arquivo_portal, 'w', encoding='utf-8') as f:
            f.write(html_atualizado)
        
        print(f"✅ Conteúdo injetado na div '{div_id}'")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao injetar na div '{div_id}': {e}")
        return False

if __name__ == "__main__":
    print("📋 Utilitário de Injeção de Conteúdo")
    print("Este arquivo deve ser importado pelos outros scripts")