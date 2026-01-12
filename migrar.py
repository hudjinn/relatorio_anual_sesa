#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Migração para SESA Analytics v2.0
Migra dados da estrutura antiga para a nova estrutura modular
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def migrar_estrutura():
    """Migra arquivos da estrutura v1 para v2"""
    
    base_path = Path(__file__).parent
    print("🔄 Iniciando migração para SESA Analytics v2.0...")
    
    # 1. Criar diretórios da nova estrutura (se não existirem)
    print("📁 Criando estrutura de diretórios...")
    dirs_to_create = [
        base_path / "data" / "raw",
        base_path / "data" / "processed", 
        base_path / "output",
        base_path / "templates"
    ]
    
    for directory in dirs_to_create:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {directory}")
    
    # 2. Migrar dados brutos
    print("\n📊 Migrando dados brutos...")
    dados_brutos = base_path / "Dados Brutos"
    data_raw = base_path / "data" / "raw"
    
    if dados_brutos.exists():
        for arquivo in dados_brutos.glob("*.csv"):
            destino = data_raw / arquivo.name
            if not destino.exists():
                shutil.copy2(arquivo, destino)
                print(f"   📄 {arquivo.name} → data/raw/")
            else:
                print(f"   ⚠️  {arquivo.name} já existe em data/raw/")
    else:
        print("   ℹ️  Pasta 'Dados Brutos' não encontrada")
    
    # 3. Migrar dados processados existentes
    print("\n🔄 Migrando dados processados...")
    data_processed = base_path / "data" / "processed"
    
    arquivos_csv = [
        "dados_processados.csv",
        "estatisticas_gerais.csv",
        "ranking_mais_vistas.csv", 
        "ranking_mais_eventos.csv",
        "ranking_mais_engajamento.csv",
        "analise_por_mes.csv",
        "analise_por_area.csv",
        "analise_por_reporter.csv"
    ]
    
    for arquivo in arquivos_csv:
        origem = base_path / arquivo
        destino = data_processed / arquivo
        
        if origem.exists() and not destino.exists():
            shutil.move(str(origem), str(destino))
            print(f"   📊 {arquivo} → data/processed/")
        elif origem.exists() and destino.exists():
            # Backup do arquivo existente
            backup_name = f"{arquivo}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.move(str(origem), str(base_path / backup_name))
            print(f"   🔒 {arquivo} → {backup_name} (backup)")
    
    # 4. Migrar relatórios gerados
    print("\n📄 Migrando relatórios...")
    output_dir = base_path / "output"
    
    arquivos_html = list(base_path.glob("*.html"))
    for arquivo in arquivos_html:
        destino = output_dir / arquivo.name
        if not destino.exists():
            shutil.move(str(arquivo), str(destino))
            print(f"   🌐 {arquivo.name} → output/")
        else:
            backup_name = f"{arquivo.stem}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            shutil.move(str(arquivo), str(base_path / backup_name))
            print(f"   🔒 {arquivo.name} → {backup_name} (backup)")
    
    # 5. Criar arquivo de compatibilidade (scripts antigos)
    print("\n🔗 Criando aliases de compatibilidade...")
    criar_aliases_compatibilidade(base_path)
    
    print("\n✅ Migração concluída com sucesso!")
    print("\n📋 Próximos passos:")
    print("   1. Execute: pip install -r requirements.txt")
    print("   2. Execute: python main.py")
    print("   3. Verifique os relatórios em: output/")
    print("\n💡 Para usar o novo sistema: python main.py --help")

def criar_aliases_compatibilidade(base_path):
    """Cria scripts de compatibilidade com versões antigas"""
    
    # Script de compatibilidade para orquestrar.py
    compatibilidade_script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Compatibilidade - SESA Analytics v2.0
Redireciona comandos antigos para o novo sistema
"""

import sys
import subprocess
from pathlib import Path

print("🔄 SESA Analytics v2.0 - Redirecionando para novo sistema...")
print("💡 Use 'python main.py' diretamente no futuro")
print()

# Mapeia argumentos antigos para novos
args = sys.argv[1:]
new_args = ["python", "main.py"]

# Conversão de argumentos
for i, arg in enumerate(args):
    if arg == "--ano":
        new_args.extend(["--year", args[i+1]])
    elif arg == "--etl-only":
        new_args.append("--etl-only") 
    elif arg == "--reports-only":
        new_args.append("--reports-only")
    elif arg in ["--help", "-h"]:
        new_args.append("--help")

# Executa novo sistema
try:
    result = subprocess.run(new_args, cwd=Path(__file__).parent)
    sys.exit(result.returncode)
except Exception as e:
    print(f"❌ Erro: {{e}}")
    print("💡 Execute diretamente: python main.py")
    sys.exit(1)
'''
    
    # Salva script de compatibilidade
    compat_file = base_path / "orquestrar.py"
    if compat_file.exists():
        # Backup do original
        backup_name = f"orquestrar_v1_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
        shutil.move(str(compat_file), str(base_path / backup_name))
        print(f"   🔒 orquestrar.py → {backup_name} (backup)")
    
    with open(compat_file, 'w', encoding='utf-8') as f:
        f.write(compatibilidade_script)
    
    print(f"   🔗 Criado: orquestrar.py (compatibilidade)")

if __name__ == "__main__":
    migrar_estrutura()