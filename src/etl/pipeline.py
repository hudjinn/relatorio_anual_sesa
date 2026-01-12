#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ETL Pipeline - Orquestra todo o processo ETL
"""

from datetime import datetime
from pathlib import Path

from .base import ETLBase
from .loader import DataLoader
from .processor import DataProcessor  
from .exporter import DataExporter

class ETLPipeline(ETLBase):
    """Pipeline completo de ETL"""
    
    def __init__(self, year: int = None):
        super().__init__(year)
        self.loader = DataLoader(year)
        self.processor = DataProcessor(year)
        self.exporter = DataExporter(year)
        
        self.results = {
            'success': False,
            'processed_records': 0,
            'exported_files': 0,
            'statistics': {},
            'execution_time': 0
        }
        
    def execute(self, ga_file: Path = None, content_file: Path = None) -> dict:
        """Executa o pipeline completo de ETL"""
        start_time = datetime.now()
        self.log("=== INICIANDO PIPELINE ETL SESA ===", "INFO")
        
        try:
            # 1. CARREGAMENTO
            self.log("FASE 1: Carregamento de Dados", "INFO")
            if not self.loader.execute():
                return self._finalize_with_error("Falha no carregamento de dados")
            
            # 2. PROCESSAMENTO
            self.log("FASE 2: Processamento e Limpeza", "INFO")
            if not self.processor.execute(self.loader.ga_data, self.loader.content_data):
                return self._finalize_with_error("Falha no processamento de dados")
            
            # 3. EXPORTAÇÃO
            self.log("FASE 3: Exportação de Resultados", "INFO")
            if not self.exporter.execute(self.processor.processed_data, self.processor.statistics):
                return self._finalize_with_error("Falha na exportação de dados")
            
            # SUCESSO
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.results.update({
                'success': True,
                'processed_records': len(self.processor.processed_data),
                'statistics': self.processor.statistics,
                'execution_time': execution_time,
                'year': self.year
            })
            
            self.log(f"=== ETL CONCLUÍDO COM SUCESSO ===", "SUCCESS")
            self.log(f"Registros processados: {self.results['processed_records']}", "INFO")
            self.log(f"Tempo de execução: {execution_time:.2f}s", "INFO")
            
            return self.results
            
        except Exception as e:
            return self._finalize_with_error(f"Erro inesperado: {e}")
    
    def execute_partial(self, phases: list = None) -> dict:
        """Executa apenas fases específicas do ETL"""
        if phases is None:
            phases = ['load', 'process', 'export']
        
        self.log(f"Executando fases: {phases}", "INFO")
        
        if 'load' in phases:
            if not self.loader.execute():
                return self._finalize_with_error("Falha no carregamento")
        
        if 'process' in phases and self.loader.ga_data is not None:
            if not self.processor.execute(self.loader.ga_data, self.loader.content_data):
                return self._finalize_with_error("Falha no processamento")
        
        if 'export' in phases and self.processor.processed_data is not None:
            if not self.exporter.execute(self.processor.processed_data, self.processor.statistics):
                return self._finalize_with_error("Falha na exportação")
        
        self.results['success'] = True
        return self.results
    
    def get_summary(self) -> dict:
        """Retorna resumo da execução"""
        loader_summary = self.loader.get_data_summary() if hasattr(self.loader, 'get_data_summary') else {}
        
        summary = {
            'pipeline_status': 'SUCCESS' if self.results['success'] else 'FAILED',
            'execution_time': self.results.get('execution_time', 0),
            'data_loading': loader_summary,
            'processing_results': {
                'records_processed': self.results.get('processed_records', 0),
                'year_detected': self.year
            },
            'statistics': self.results.get('statistics', {})
        }
        
        return summary
    
    def validate_prerequisites(self) -> bool:
        """Valida se todos os pré-requisitos estão atendidos"""
        self.log("Validando pré-requisitos...", "INFO")
        
        # Verifica se diretórios existem
        required_dirs = [
            self.config.DATA_DIR,
            self.config.RAW_DATA_DIR,
            self.config.PROCESSED_DATA_DIR
        ]
        
        for directory in required_dirs:
            if not directory.exists():
                self.log(f"Criando diretório: {directory}", "INFO")
                directory.mkdir(parents=True, exist_ok=True)
        
        # Verifica se há arquivos de entrada
        ga_file = self.loader.find_ga_file()
        if not ga_file:
            self.log("Arquivo do Google Analytics não encontrado", "ERROR")
            return False
        
        self.log("Pré-requisitos validados com sucesso", "SUCCESS")
        return True
    
    def _finalize_with_error(self, error_message: str) -> dict:
        """Finaliza pipeline com erro"""
        self.log(f"ERRO: {error_message}", "ERROR")
        self.results.update({
            'success': False,
            'error': error_message
        })
        return self.results
    
    @classmethod
    def run_quick_etl(cls, year: int = None) -> dict:
        """Execução rápida do ETL com configurações padrão"""
        pipeline = cls(year)
        
        if not pipeline.validate_prerequisites():
            return {'success': False, 'error': 'Pré-requisitos não atendidos'}
        
        return pipeline.execute()