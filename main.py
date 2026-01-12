#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Análise SESA - Script Principal
Executa todo o pipeline de análise de forma simples e configurável

Uso:
    python main.py                           # Execução completa padrão
    python main.py --year 2026               # Ano específico
    python main.py --etl-only                # Apenas ETL
    python main.py --reports-only            # Apenas relatórios
    python main.py --output-dir ./custom     # Diretório customizado
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

# Adiciona src ao path
sys.path.append(str(Path(__file__).parent / "src"))
sys.path.append(str(Path(__file__).parent))

from config.settings import config
from src.etl import ETLPipeline
from src.reports import ReportGenerator, DashboardGenerator, PresentationGenerator

class SESAAnalyticsManager:
    """Gerenciador principal do sistema de analytics"""
    
    def __init__(self, year: int = None, output_dir: Path = None):
        self.year = year or config.CURRENT_YEAR
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.start_time = datetime.now()
        self.results = {
            'etl': {'success': False, 'message': ''},
            'reports': {'success': False, 'message': '', 'files': []},
            'total_time': 0
        }
        
        # Configura diretórios
        config.setup_directories()
        if output_dir:
            config.OUTPUT_DIR = output_dir
            
    def log(self, message: str, level: str = "INFO"):
        """Log centralizado"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        levels = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
        icon = levels.get(level, "ℹ️")
        print(f"[{timestamp}] {icon} [SESA-MANAGER] {message}")
        
    def run_complete_pipeline(self) -> bool:
        """Executa o pipeline completo"""
        self.log("=== INICIANDO ANÁLISE COMPLETA SESA ===", "INFO")
        self.log(f"Ano de análise: {self.year}", "INFO")
        
        # 1. Executa ETL
        if not self.run_etl():
            return False
            
        # 2. Gera relatórios
        if not self.run_reports():
            return False
            
        # 3. Finaliza
        self._finalize_execution()
        return True
        
    def run_etl_only(self) -> bool:
        """Executa apenas o ETL"""
        self.log("=== EXECUTANDO APENAS ETL ===", "INFO")
        return self.run_etl()
        
    def run_reports_only(self) -> bool:
        """Executa apenas a geração de relatórios"""
        self.log("=== EXECUTANDO APENAS RELATÓRIOS ===", "INFO")
        
        # Verifica se dados estão disponíveis
        if not self._check_processed_data():
            self.log("Dados processados não encontrados. Execute o ETL primeiro.", "ERROR")
            return False
            
        return self.run_reports()
        
    def run_etl(self) -> bool:
        """Executa o pipeline de ETL"""
        self.log("Iniciando processo ETL...", "INFO")
        
        try:
            pipeline = ETLPipeline(self.year)
            
            if not pipeline.validate_prerequisites():
                self.results['etl']['message'] = "Pré-requisitos não atendidos"
                return False
            
            etl_results = pipeline.execute()
            
            if etl_results['success']:
                self.results['etl']['success'] = True
                self.results['etl']['message'] = f"ETL concluído: {etl_results['processed_records']} registros"
                self.log(f"ETL concluído com sucesso: {etl_results['processed_records']} registros", "SUCCESS")
                return True
            else:
                self.results['etl']['message'] = etl_results.get('error', 'Erro desconhecido no ETL')
                self.log(f"ETL falhou: {self.results['etl']['message']}", "ERROR")
                return False
                
        except Exception as e:
            error_msg = f"Erro inesperado no ETL: {e}"
            self.results['etl']['message'] = error_msg
            self.log(error_msg, "ERROR")
            return False
            
    def run_reports(self) -> bool:
        """Executa a geração de todos os relatórios"""
        self.log("Iniciando geração de relatórios...", "INFO")
        
        generators = [
            ('Relatório HTML', ReportGenerator(self.year)),
            ('Dashboard Interativo', DashboardGenerator(self.year)),
            ('Apresentação Executiva', PresentationGenerator(self.year))
        ]
        
        success_count = 0
        generated_files = []
        
        for name, generator in generators:
            try:
                self.log(f"Gerando {name}...", "INFO")
                
                if generator.execute():
                    success_count += 1
                    generated_files.append({
                        'name': name,
                        'file': generator.output_file,
                        'success': True
                    })
                    self.log(f"{name} gerado com sucesso", "SUCCESS")
                else:
                    generated_files.append({
                        'name': name,
                        'file': None,
                        'success': False
                    })
                    self.log(f"Falha ao gerar {name}", "ERROR")
                    
            except Exception as e:
                generated_files.append({
                    'name': name,
                    'file': None,
                    'success': False,
                    'error': str(e)
                })
                self.log(f"Erro ao gerar {name}: {e}", "ERROR")
        
        # Atualiza resultados
        self.results['reports']['files'] = generated_files
        self.results['reports']['success'] = success_count > 0
        
        if success_count == len(generators):
            self.results['reports']['message'] = f"Todos os {success_count} relatórios gerados com sucesso"
            self.log("Todos os relatórios gerados com sucesso", "SUCCESS")
            return True
        elif success_count > 0:
            self.results['reports']['message'] = f"{success_count}/{len(generators)} relatórios gerados"
            self.log(f"Geração parcial: {success_count}/{len(generators)} relatórios", "WARNING")
            return True
        else:
            self.results['reports']['message'] = "Falha na geração de todos os relatórios"
            self.log("Falha na geração de todos os relatórios", "ERROR")
            return False
            
    def _check_processed_data(self) -> bool:
        """Verifica se os dados processados estão disponíveis"""
        main_data_file = config.get_data_path(config.DATA_FILES['processed_data'])
        stats_file = config.get_data_path(config.DATA_FILES['statistics'])
        
        return main_data_file.exists() and stats_file.exists()
        
    def _finalize_execution(self):
        """Finaliza a execução e mostra resumo"""
        execution_time = (datetime.now() - self.start_time).total_seconds()
        self.results['total_time'] = execution_time
        
        self.log("=== RESUMO DA EXECUÇÃO ===", "INFO")
        self.log(f"Tempo total: {execution_time:.1f}s", "INFO")
        
        # ETL
        if self.results['etl']['success']:
            self.log(f"✅ ETL: {self.results['etl']['message']}", "SUCCESS")
        else:
            self.log(f"❌ ETL: {self.results['etl']['message']}", "ERROR")
        
        # Relatórios
        if self.results['reports']['success']:
            self.log(f"✅ Relatórios: {self.results['reports']['message']}", "SUCCESS")
            
            # Lista arquivos gerados
            for file_info in self.results['reports']['files']:
                if file_info['success']:
                    self.log(f"   📄 {file_info['name']}: {file_info['file']}", "INFO")
        else:
            self.log(f"❌ Relatórios: {self.results['reports']['message']}", "ERROR")
            
        self.log("=== ANÁLISE CONCLUÍDA ===", "SUCCESS")
        
    def get_results_summary(self) -> dict:
        """Retorna resumo dos resultados"""
        return {
            'execution_summary': {
                'year': self.year,
                'total_time': self.results['total_time'],
                'start_time': self.start_time.isoformat(),
                'end_time': datetime.now().isoformat(),
                'overall_success': self.results['etl']['success'] and self.results['reports']['success']
            },
            'etl_results': self.results['etl'],
            'report_results': self.results['reports']
        }

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(
        description="Sistema de Análise SESA - Pipeline Completo de Analytics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python main.py                           # Execução completa padrão
  python main.py --year 2026               # Ano específico
  python main.py --etl-only                # Apenas ETL
  python main.py --reports-only            # Apenas relatórios
  python main.py --output-dir ./output     # Diretório customizado
        """
    )
    
    parser.add_argument(
        '--year', '-y',
        type=int,
        help=f'Ano para análise (padrão: {config.CURRENT_YEAR})'
    )
    
    parser.add_argument(
        '--etl-only',
        action='store_true',
        help='Executa apenas o processo ETL'
    )
    
    parser.add_argument(
        '--reports-only', '-r',
        action='store_true',
        help='Executa apenas a geração de relatórios'
    )
    
    parser.add_argument(
        '--output-dir', '-o',
        type=Path,
        help='Diretório para salvar arquivos de saída'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Saída verbosa (detalhes adicionais)'
    )
    
    args = parser.parse_args()
    
    # Validações
    if args.etl_only and args.reports_only:
        print("❌ Erro: --etl-only e --reports-only são mutuamente exclusivos")
        sys.exit(1)
    
    # Cria gerenciador
    try:
        manager = SESAAnalyticsManager(
            year=args.year,
            output_dir=args.output_dir
        )
        
        # Executa operação solicitada
        if args.etl_only:
            success = manager.run_etl_only()
        elif args.reports_only:
            success = manager.run_reports_only()
        else:
            success = manager.run_complete_pipeline()
            
        # Saída final
        if args.verbose:
            import json
            print("\n" + "="*60)
            print("RESUMO DETALHADO:")
            print(json.dumps(manager.get_results_summary(), indent=2, default=str))
            
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n❌ Execução cancelada pelo usuário")
        sys.exit(130)
    except Exception as e:
        print(f"❌ Erro fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()