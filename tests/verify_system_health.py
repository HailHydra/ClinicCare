#!/usr/bin/env python3
"""
Script to verify overall system health and identify potential issues
"""

import os
import re
from utils.db_manager import db_manager

def check_database_consistency():
    """Check database consistency"""
    print("🗄️ Checking database consistency...")
    
    issues = []
    
    try:
        # Check if all expected tables exist
        expected_tables = ['medicos', 'pacientes', 'consultas', 'prontuarios', 'comunicacao']

        for table in expected_tables:
            try:
                result = db_manager.execute_query(f"SELECT COUNT(*) as count FROM {table}")
                count = result.iloc[0]['count']
                print(f"   ✅ Table {table}: {count} records")
            except Exception as e:
                issues.append(f"Table {table}: {e}")
                print(f"   ❌ Table {table}: ERROR - {e}")
        
        # Verificar integridade referencial básica
        try:
            # Appointments with missing doctors
            orphan_consultas_medicos = db_manager.execute_query('''
                SELECT COUNT(*) as count FROM consultas c
                LEFT JOIN medicos m ON c.medico_id = m.id
                WHERE m.id IS NULL
            ''')
            
            if orphan_consultas_medicos.iloc[0]['count'] > 0:
                issues.append(f"Appointments with missing doctors: {orphan_consultas_medicos.iloc[0]['count']}")
            else:
                print("   ✅ Referential integrity appointments-doctors: OK")
            
            # Appointments with missing patients
            orphan_consultas_pacientes = db_manager.execute_query('''
                SELECT COUNT(*) as count FROM consultas c
                LEFT JOIN pacientes p ON c.paciente_id = p.id
                WHERE p.id IS NULL
            ''')
            
            if orphan_consultas_pacientes.iloc[0]['count'] > 0:
                issues.append(f"Appointments with missing patients: {orphan_consultas_pacientes.iloc[0]['count']}")
            else:
                print("   ✅ Referential integrity appointments-patients: OK")
                
        except Exception as e:
            issues.append(f"Error checking referential integrity: {e}")
    
    except Exception as e:
        issues.append(f"General error checking database: {e}")
    
    return issues

def check_code_patterns():
    """Check problematic code patterns"""
    print("\n🔍 Checking code patterns...")
    
    issues = []
    
    # Directories to check
    directories = ['pages', 'utils', 'components']
    
    for directory in directories:
        if not os.path.exists(directory):
            continue
            
        for filename in os.listdir(directory):
            if filename.endswith('.py'):
                filepath = os.path.join(directory, filename)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Verificar uso incorreto de execute_query para INSERT/UPDATE/DELETE
                    incorrect_patterns = [
                        (r'execute_query.*INSERT', 'execute_query used for INSERT'),
                        (r'execute_query.*UPDATE', 'execute_query used for UPDATE'),
                        (r'execute_query.*DELETE', 'execute_query used for DELETE')
                    ]
                    
                    for pattern, description in incorrect_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        if matches:
                            issues.append(f"{filepath}: {description} - {len(matches)} occurrence(s)")
                    
                    # Verificar imports problemáticos
                    if 'from utils.db_manager import db_manager' in content:
                        print(f"   ✅ {filepath}: Correct db_manager import")
                    elif 'db_manager' in content and 'import' in content:
                        issues.append(f"{filepath}: Possible incorrect db_manager import")
                
                except Exception as e:
                    issues.append(f"Error reading {filepath}: {e}")
    
    return issues

def check_table_structures():
    """Verifica se as estruturas das tabelas estão corretas"""
    print("\n📋 Checking table structures...")
    
    issues = []
    
    # Estruturas esperadas
    expected_structures = {
        'medicos': [
            'id', 'nome', 'crm', 'especialidade', 'telefone', 'email',
            'valor_consulta', 'duracao_consulta', 'horario_atendimento',
            'convenios_aceitos', 'observacoes', 'data_cadastro', 'ativo'
        ],
        'pacientes': [
            'id', 'nome', 'cpf', 'data_nascimento', 'genero', 'telefone',
            'email', 'endereco', 'estado_civil', 'convenio', 'numero_convenio',
            'observacoes', 'data_cadastro', 'ativo'
        ],
        'consultas': [
            'id', 'paciente_id', 'medico_id', 'data_consulta', 'status',
            'valor', 'observacoes', 'data_criacao'
        ]
    }
    
    for table_name, expected_columns in expected_structures.items():
        try:
            # Get current table structure
            result = db_manager.execute_query(f"PRAGMA table_info({table_name})")
            actual_columns = result['name'].tolist()
            
            # Verificar colunas faltando
            missing_columns = [col for col in expected_columns if col not in actual_columns]
            if missing_columns:
                issues.append(f"Table {table_name}: Missing columns - {missing_columns}")
            else:
                print(f"   ✅ Table {table_name}: Complete structure ({len(actual_columns)} columns)")
            
            # Verificar colunas extras (não é necessariamente um problema)
            extra_columns = [col for col in actual_columns if col not in expected_columns]
            if extra_columns:
                print(f"   ℹ️ Table {table_name}: Extra columns - {extra_columns}")
        
        except Exception as e:
            issues.append(f"Error checking structure of table {table_name}: {e}")
    
    return issues

def check_file_permissions():
    """Verifica permissões de arquivos importantes"""
    print("\n🔐 Checking permissions of important files...")
    
    issues = []
    
    important_files = [
        'data/clinic_system.db',
        'app.py',
        'utils/db_manager.py'
    ]
    
    for filepath in important_files:
        try:
            if os.path.exists(filepath):
                if os.access(filepath, os.R_OK):
                    print(f"   ✅ {filepath}: Read OK")
                else:
                    issues.append(f"{filepath}: No read permission")
                
                if filepath.endswith('.db'):
                    if os.access(filepath, os.W_OK):
                        print(f"   ✅ {filepath}: Write OK")
                    else:
                        issues.append(f"{filepath}: No write permission")
            else:
                issues.append(f"{filepath}: File not found")
        
        except Exception as e:
            issues.append(f"Erro ao verificar {filepath}: {e}")
    
    return issues

def main():
    """Função principal"""
    print("🏥 ClinicCare - System Health Check")
    print("=" * 60)
    
    all_issues = []
    
    # Executar todas as verificações
    checks = [
        ("Database Consistency", check_database_consistency),
        ("Code Patterns", check_code_patterns),
        ("Table Structures", check_table_structures),
        ("File Permissions", check_file_permissions)
    ]
    
    for check_name, check_func in checks:
        try:
            issues = check_func()
            all_issues.extend(issues)
        except Exception as e:
            all_issues.append(f"Erro na verificação {check_name}: {e}")
    
    # Relatório final
    print("\n" + "=" * 60)
    print("📊 Relatório Final:")
    
    if not all_issues:
        print("🎉 SISTEMA SAUDÁVEL! Nenhum problema encontrado.")
        print("✅ Todas as verificações passaram com sucesso.")
    else:
        print(f"⚠️ {len(all_issues)} problema(s) encontrado(s):")
        for i, issue in enumerate(all_issues, 1):
            print(f"   {i}. {issue}")
    
    print("\n💡 Recommendations:")
    print("   • Test core features regularly")
    print("   • Keep regular backups of the database")
    print("   • Monitor error logs during usage")
    print("   • Run this script periodically")

if __name__ == "__main__":
    main()
