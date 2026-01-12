#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orquestrador do Sistema de Análise SESA
Executa todos os scripts na ordem correta para gerar o portal completo.

Uso:
    python3 orquestrar.py                           # Execução completa automática
    python3 orquestrar.py --ano 2026                # Especifica ano
    python3 orquestrar.py --etl-only                # Apenas ETL
    python3 orquestrar.py --reports-only            # Apenas relatórios
    python3 orquestrar.py --help                    # Ajuda
"""

import subprocess
import sys
import os
import argparse
import time
from datetime import datetime
from pathlib import Path

class OrquestradorSESA:
    def __init__(self, base_path=None):
        self.base_path = base_path or os.getcwd()
        self.scripts = {
            'etl': 'etl_sesa.py',
            'portal_base': 'gerar_main_page.py',
            'relatorio': 'gerar_relatorio.py', 
            'dashboard': 'gerar_dashboard.py',
            'apresentacao': 'gerar_apresentacao.py',
            'portal': 'gerar_main_page.py',
            'portal_unico': 'gerar_portal_unico.py'
        }
        self.start_time = datetime.now()
        
    def log(self, message, level="INFO"):
        """Log com timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        levels = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
        icon = levels.get(level, "ℹ️")
        print(f"[{timestamp}] {icon} {message}")
        
    def verificar_dependencias(self):
        """Verifica se todos os scripts existem"""
        self.log("Verificando dependências...", "INFO")
        missing = []
        
        for nome, script in self.scripts.items():
            script_path = os.path.join(self.base_path, script)
            if not os.path.exists(script_path):
                missing.append(script)
                
        if missing:
            self.log(f"Scripts não encontrados: {', '.join(missing)}", "ERROR")
            return False
            
        self.log("Todos os scripts encontrados!", "SUCCESS")
        return True
        
    def verificar_dados_entrada(self, arquivo_ga=None, arquivo_conteudo=None):
        """Verifica se os arquivos de entrada existem"""
        self.log("Verificando arquivos de entrada...", "INFO")
        
        # Arquivo padrão do Google Analytics
        if not arquivo_ga:
            dados_brutos = os.path.join(self.base_path, "Dados Brutos")
            if os.path.exists(dados_brutos):
                # Procura arquivo do GA
                for arquivo in os.listdir(dados_brutos):
                    if "Páginas_e_telas" in arquivo and arquivo.endswith(".csv"):
                        arquivo_ga = os.path.join(dados_brutos, arquivo)
                        break
                        
        if not arquivo_ga or not os.path.exists(arquivo_ga):
            self.log("Arquivo do Google Analytics não encontrado!", "ERROR")
            self.log("Esperado: Dados Brutos/Páginas_e_telas_*.csv", "INFO")
            return False, None, None
            
        # Arquivo de conteúdo
        if not arquivo_conteudo:
            dados_brutos = os.path.join(self.base_path, "Dados Brutos") 
            if os.path.exists(dados_brutos):
                for arquivo in os.listdir(dados_brutos):
                    if "CONTEÚDO" in arquivo and arquivo.endswith(".csv"):
                        arquivo_conteudo = os.path.join(dados_brutos, arquivo)
                        break
                        
        if not arquivo_conteudo or not os.path.exists(arquivo_conteudo):
            self.log("Arquivo de conteúdo não encontrado!", "ERROR")
            self.log("Esperado: Dados Brutos/*CONTEÚDO.csv", "INFO")
            return False, None, None
            
        self.log(f"Arquivo GA: {os.path.basename(arquivo_ga)}", "SUCCESS")
        self.log(f"Arquivo Conteúdo: {os.path.basename(arquivo_conteudo)}", "SUCCESS")
        return True, arquivo_ga, arquivo_conteudo
        
    def executar_script(self, script_name, args=None):
        """Executa um script específico"""
        script_path = os.path.join(self.base_path, self.scripts[script_name])
        
        cmd = [sys.executable, script_path]
        if args:
            cmd.extend(args)
            
        self.log(f"Executando {script_name}...", "INFO")
        start = time.time()
        
        try:
            # Muda para o diretório base
            original_cwd = os.getcwd()
            os.chdir(self.base_path)
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            # Volta para diretório original
            os.chdir(original_cwd)
            
            duration = time.time() - start
            self.log(f"{script_name} concluído em {duration:.1f}s", "SUCCESS")
            
            # Mostra últimas linhas da saída se houver
            if result.stdout.strip():
                output_lines = result.stdout.strip().split('\n')
                for line in output_lines[-3:]:  # Últimas 3 linhas
                    if line.strip():
                        self.log(f"  {line.strip()}", "INFO")
                        
            return True, result.stdout
            
        except subprocess.CalledProcessError as e:
            duration = time.time() - start
            self.log(f"{script_name} falhou após {duration:.1f}s", "ERROR")
            if e.stderr:
                self.log(f"Erro: {e.stderr.strip()}", "ERROR")
            return False, e.stderr
            
        except Exception as e:
            self.log(f"Erro inesperado em {script_name}: {e}", "ERROR")
            return False, str(e)
            
    def executar_etl(self, arquivo_ga=None, arquivo_conteudo=None, ano=None):
        """Executa o ETL com parâmetros opcionais"""
        args = []
        if arquivo_ga:
            args.append(arquivo_ga)
        if arquivo_conteudo and arquivo_ga:
            args.append(arquivo_conteudo)
        if ano and arquivo_ga and arquivo_conteudo:
            args.append(str(ano))
            
        return self.executar_script('etl', args)
        
    def executar_pipeline_completo(self, arquivo_ga=None, arquivo_conteudo=None, ano=None):
        """Executa o pipeline completo"""
        self.log("🚀 INICIANDO PIPELINE COMPLETO SESA", "INFO")
        self.log("=" * 60, "INFO")
        
        # 1. ETL
        success, output = self.executar_etl(arquivo_ga, arquivo_conteudo, ano)
        if not success:
            self.log("Pipeline interrompido - ETL falhou", "ERROR")
            return False
            
        # 2. Portal Base (estrutura com abas vazias)
        success, output = self.executar_script('portal_base')
        if not success:
            self.log("Falha ao gerar portal base - continuando...", "WARNING")
            
        # 3. Dashboard (injeta na aba dashboard)
        success, output = self.executar_script('dashboard')
        if not success:
            self.log("Falha no dashboard - continuando...", "WARNING")
            
        # 4. Relatório (injeta na aba relatório)
        success, output = self.executar_script('relatorio')
        if not success:
            self.log("Falha no relatório - continuando...", "WARNING")
            
        # 5. Apresentação (injeta na aba apresentação)
        success, output = self.executar_script('apresentacao')
        if not success:
            self.log("Falha na apresentação - continuando...", "WARNING")
            
        # Resumo final
        total_time = (datetime.now() - self.start_time).total_seconds()
        self.log("=" * 60, "INFO")
        self.log(f"🎉 PIPELINE CONCLUÍDO EM {total_time:.1f}s", "SUCCESS")
        
        # Verifica arquivos gerados
        arquivos_esperados = [
            'portal_sesa_2025.html',
            'relatorio_ascom_sesa_2025.html', 
            'dashboard_sesa_2025.html',
            'apresentacao_relatorio_ascom_sesa_2025.html',
            'dados_processados.csv'
        ]
        
        self.log("Verificando arquivos gerados:", "INFO")
        for arquivo in arquivos_esperados:
            path = os.path.join(self.base_path, arquivo)
            if os.path.exists(path):
                size_kb = os.path.getsize(path) / 1024
                if 'portal_sesa_2025' in arquivo:
                    self.log(f"  🌟 {arquivo} ({size_kb:.1f} KB) - PORTAL INTEGRADO", "SUCCESS")
                else:
                    self.log(f"  ✅ {arquivo} ({size_kb:.1f} KB)", "SUCCESS")
            else:
                self.log(f"  ❌ {arquivo} (não encontrado)", "WARNING")
                
        self.log("", "INFO")
        self.log("🌐 Para visualizar o portal integrado:", "INFO")
        self.log("  python3 -m http.server 8000", "INFO")
        self.log("  http://localhost:8000/portal_sesa_2025.html", "INFO")
        
        return True
        
    def executar_apenas_etl(self, arquivo_ga=None, arquivo_conteudo=None, ano=None):
        """Executa apenas o ETL"""
        self.log("🔄 EXECUTANDO APENAS ETL", "INFO")
        success, output = self.executar_etl(arquivo_ga, arquivo_conteudo, ano)
        return success
        
    def executar_apenas_relatorios(self):
        """Executa apenas a geração de relatórios"""
        self.log("📊 EXECUTANDO APENAS RELATÓRIOS", "INFO")
        
        # Verifica se dados processados existem
        dados_processados = os.path.join(self.base_path, 'dados_processados.csv')
        if not os.path.exists(dados_processados):
            self.log("Dados processados não encontrados. Execute primeiro o ETL.", "ERROR")
            return False
            
        success_count = 0
        
        # Portal base (estrutura)
        success, output = self.executar_script('portal_base')
        if success:
            success_count += 1
        
        # Dashboard
        success, output = self.executar_script('dashboard')
        if success:
            success_count += 1
        
        # Relatório
        success, output = self.executar_script('relatorio')
        if success:
            success_count += 1
            
        # Apresentação
        success, output = self.executar_script('apresentacao')
        if success:
            success_count += 1
            
        # Portal principal (versões standalone)
        success, output = self.executar_script('portal')
        if success:
            success_count += 1
            
        # Portal único (integra todos)
        success, output = self.executar_script('portal_unico')
        if success:
            success_count += 1
            
        if success_count >= 4:
            self.log("✅ Portal integrado gerado com sucesso!", "SUCCESS")
            self.log("🌐 Acesse: portal_sesa_2025.html", "INFO")
            return True
        else:
            self.log(f"⚠️ {success_count}/6 componentes gerados", "WARNING")
            return False
            
    def executar_apenas_portal_unico(self):
        """Executa apenas a geração do portal único"""
        self.log("🌐 EXECUTANDO APENAS PORTAL ÚNICO", "INFO")
        
        # Verifica se dados processados existem
        dados_processados = os.path.join(self.base_path, 'dados_processados.csv')
        if not os.path.exists(dados_processados):
            self.log("Dados processados não encontrados. Execute primeiro o ETL.", "ERROR")
            return False
            
        # Verifica se os arquivos HTML individuais existem
        arquivos_necessarios = [
            'portal_sesa_2025.html',
            'relatorio_ascom_sesa_2025.html', 
            'dashboard_sesa_2025.html',
            'apresentacao_relatorio_ascom_sesa_2025.html'
        ]
        
        missing_files = []
        for arquivo in arquivos_necessarios:
            if not os.path.exists(os.path.join(self.base_path, arquivo)):
                missing_files.append(arquivo)
                
        if missing_files:
            self.log(f"Arquivos faltando: {', '.join(missing_files)}", "WARNING")
            self.log("Executando geração completa dos relatórios primeiro...", "INFO")
            return self.executar_apenas_relatorios()
            
        # Gera apenas o portal único
        success, output = self.executar_script('portal_unico')
        if success:
            self.log("✅ Portal único gerado com sucesso!", "SUCCESS")
            self.log("🌐 Acesse: portal_unico_sesa_2025.html", "INFO")
            return True
        else:
            self.log("❌ Falha na geração do portal único", "ERROR")
            return False

def main():
    parser = argparse.ArgumentParser(
        description="Orquestrador do Sistema de Análise SESA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python3 orquestrar.py                                    # Execução completa
  python3 orquestrar.py --ano 2026                         # Para ano específico
  python3 orquestrar.py --etl-only                         # Apenas ETL
  python3 orquestrar.py --reports-only                     # Apenas relatórios
  python3 orquestrar.py --portal-only                      # Apenas portal único
  python3 orquestrar.py --arquivo-ga "dados/ga_2026.csv"   # Arquivo específico
        """
    )
    
    parser.add_argument('--ano', type=int, help='Ano específico para processamento')
    parser.add_argument('--arquivo-ga', help='Caminho para arquivo do Google Analytics')
    parser.add_argument('--arquivo-conteudo', help='Caminho para arquivo de conteúdo')
    parser.add_argument('--etl-only', action='store_true', help='Executar apenas ETL')
    parser.add_argument('--reports-only', action='store_true', help='Executar apenas relatórios')
    parser.add_argument('--portal-only', action='store_true', help='Executar apenas portal único')
    parser.add_argument('--diretorio', help='Diretório base (padrão: atual)')
    
    args = parser.parse_args()
    
    # Inicializa orquestrador
    orquestrador = OrquestradorSESA(args.diretorio)
    
    # Verifica dependências
    if not orquestrador.verificar_dependencias():
        sys.exit(1)
        
    # Modo ETL apenas
    if args.etl_only:
        # Verifica arquivos de entrada apenas se necessário
        if not args.arquivo_ga:
            ok, ga_file, conteudo_file = orquestrador.verificar_dados_entrada(
                args.arquivo_ga, args.arquivo_conteudo
            )
            if not ok:
                sys.exit(1)
        else:
            ga_file = args.arquivo_ga
            conteudo_file = args.arquivo_conteudo
            
        success = orquestrador.executar_apenas_etl(ga_file, conteudo_file, args.ano)
        sys.exit(0 if success else 1)
        
    # Modo relatórios apenas
    if args.reports_only:
        success = orquestrador.executar_apenas_relatorios()
        sys.exit(0 if success else 1)
        
    # Modo portal único apenas
    if args.portal_only:
        success = orquestrador.executar_apenas_portal_unico()
        sys.exit(0 if success else 1)
        
    # Pipeline completo
    # Verifica arquivos de entrada
    ok, ga_file, conteudo_file = orquestrador.verificar_dados_entrada(
        args.arquivo_ga, args.arquivo_conteudo
    )
    if not ok:
        sys.exit(1)
        
    success = orquestrador.executar_pipeline_completo(ga_file, conteudo_file, args.ano)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()