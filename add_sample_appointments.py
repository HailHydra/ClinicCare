#!/usr/bin/env python3
"""
Script to add sample appointments to test the schedule view
"""

from utils.db_manager import db_manager
from datetime import datetime, timedelta
import random

def add_sample_appointments():
    """Adds sample appointments for the next few days"""
    
    try:
        pacientes = db_manager.execute_query("SELECT id, nome FROM pacientes WHERE ativo = 1")
        medicos = db_manager.execute_query("SELECT id, nome FROM medicos WHERE ativo = 1")
        
        if pacientes.empty or medicos.empty:
            print("❌ No active patients or doctors in the system")
            return
        
        print(f"📋 Found {len(pacientes)} patients and {len(medicos)} doctors")
        
        consultas_exemplo = []
        
        hoje = datetime.now().date()
        consultas_exemplo.extend([
            {
                'data': hoje,
                'horario': '09:00',
                'status': 'confirmado',
                'valor': 150.00,
                'observacoes': 'Routine consultation'
            },
            {
                'data': hoje,
                'horario': '14:30',
                'status': 'agendado',
                'valor': 200.00,
                'observacoes': 'First consultation'
            }
        ])
        
        amanha = hoje + timedelta(days=1)
        consultas_exemplo.extend([
            {
                'data': amanha,
                'horario': '08:00',
                'status': 'agendado',
                'valor': 180.00,
                'observacoes': 'Follow-up'
            },
            {
                'data': amanha,
                'horario': '10:15',
                'status': 'confirmado',
                'valor': 220.00,
                'observacoes': 'Specialized consultation'
            },
            {
                'data': amanha,
                'horario': '16:00',
                'status': 'agendado',
                'valor': 150.00,
                'observacoes': 'Monitoring'
            }
        ])
        
        depois_amanha = hoje + timedelta(days=2)
        consultas_exemplo.extend([
            {
                'data': depois_amanha,
                'horario': '09:30',
                'status': 'agendado',
                'valor': 170.00,
                'observacoes': 'Preventive consultation'
            },
            {
                'data': depois_amanha,
                'horario': '15:45',
                'status': 'confirmado',
                'valor': 190.00,
                'observacoes': 'Routine examination'
            }
        ])
        
        proxima_semana = hoje + timedelta(days=5)
        consultas_exemplo.extend([
            {
                'data': proxima_semana,
                'horario': '11:00',
                'status': 'agendado',
                'valor': 160.00,
                'observacoes': 'Follow-up consultation'
            },
            {
                'data': proxima_semana,
                'horario': '14:00',
                'status': 'agendado',
                'valor': 200.00,
                'observacoes': 'Medical evaluation'
            }
        ])
        
        consultas_inseridas = 0
        
        for consulta in consultas_exemplo:
            paciente = pacientes.sample(1).iloc[0]
            medico = medicos.sample(1).iloc[0]
            
            data_consulta = f"{consulta['data']} {consulta['horario']}:00"
            
            existing = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM consultas 
                WHERE medico_id = ? AND data_consulta = ?
            ''', (medico['id'], data_consulta))
            
            if existing.iloc[0]['total'] == 0:
                db_manager.execute_insert('''
                    INSERT INTO consultas 
                    (paciente_id, medico_id, data_consulta, valor, observacoes, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    paciente['id'],
                    medico['id'],
                    data_consulta,
                    consulta['valor'],
                    consulta['observacoes'],
                    consulta['status']
                ))
                
                consultas_inseridas += 1
                print(f" Appointment added: {consulta['data']} {consulta['horario']} - {paciente['nome']} with Dr. {medico['nome']}")
            else:
                print(f" Appointment already exists: {consulta['data']} {consulta['horario']} - Dr. {medico['nome']}")
        
        print(f"\n {consultas_inseridas} sample appointments added successfully!")
        
        # Show total appointments
        total = db_manager.execute_query("SELECT COUNT(*) as total FROM consultas")
        print(f" Total appointments in system: {total.iloc[0]['total']}")
        
    except Exception as e:
        print(f" Error adding appointments: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🏥 ClinicCare - Adding Sample Appointments")
    print("=" * 60)
    add_sample_appointments()
