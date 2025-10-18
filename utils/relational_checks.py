#!/usr/bin/env python3
"""
Relational Integrity Validation Module
System to check links between doctors, patients and appointments
"""

import re
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db_manager import db_manager

class RelationalIntegrityChecker:
    """Class for referential integrity checking"""
    
    @staticmethod
    def validate_cpf(cpf):
        """
        Validate Brazilian CPF
        
        Args:
            cpf (str): CPF to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not cpf:
            return False
            
    # Remove non-numeric characters
        cpf = re.sub(r'[^0-9]', '', cpf)
        
    # Check if it has 11 digits
        if len(cpf) != 11:
            return False
            
    # Check that digits are not all the same
        if cpf == cpf[0] * 11:
            return False
            
    # Calculate first verification digit
        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto
        
    # Calculate second verification digit
        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto
        
    # Verify verification digits are correct
        return cpf[9] == str(digito1) and cpf[10] == str(digito2)
    
    @staticmethod
    def validate_crm(crm):
        """
        Validate CRM format
        
        Args:
            crm (str): CRM to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not crm:
            return False
            
    # Pattern: CRM/UF NNNNNN (e.g. CRM/SP 123456)
        pattern = r'^CRM/[A-Z]{2}\s+\d{4,6}$'
        return bool(re.match(pattern, crm.upper()))
    
    @staticmethod
    def format_cpf(cpf):
        """
        Format CPF for display
        
        Args:
            cpf (str): Unformatted CPF
            
        Returns:
            str: Formatted CPF (000.000.000-00)
        """
        if not cpf:
            return ""
            
        cpf = re.sub(r'[^0-9]', '', cpf)
        if len(cpf) == 11:
            return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        return cpf
    
    @staticmethod
    def clean_cpf(cpf):
        """
        Remove CPF formatting
        
        Args:
            cpf (str): Formatted CPF
            
        Returns:
            str: CPF with digits only
        """
        return re.sub(r'[^0-9]', '', cpf) if cpf else ""
    
    @staticmethod
    def check_patient_dependencies(patient_id):
        """
        Check if patient has dependencies that prevent deletion
        
        Args:
            patient_id (int): Patient ID
            
        Returns:
            dict: {
                'can_delete': bool,
                'dependencies': list,
                'message': str
            }
        """
        try:
            dependencies = []
            
            # Check appointments
            consultas = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM consultas 
                WHERE paciente_id = ?
            ''', (patient_id,))
            
            if consultas.iloc[0]['total'] > 0:
                dependencies.append(f"{consultas.iloc[0]['total']} appointment(s)")
            
            # Check medical records
            prontuarios = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM prontuarios 
                WHERE paciente_id = ?
            ''', (patient_id,))
            
            if prontuarios.iloc[0]['total'] > 0:
                dependencies.append(f"{prontuarios.iloc[0]['total']} medical record(s)")
            
            # Check communications
            comunicacoes = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM comunicacao 
                WHERE paciente_id = ?
            ''', (patient_id,))
            
            if comunicacoes.iloc[0]['total'] > 0:
                dependencies.append(f"{comunicacoes.iloc[0]['total']} communication(s)")
            
            can_delete = len(dependencies) == 0
            
            if can_delete:
                message = "Patient can be safely deleted."
            else:
                deps_text = ", ".join(dependencies)
                message = f"Patient cannot be deleted because it is linked to: {deps_text}."
            
            return {
                'can_delete': can_delete,
                'dependencies': dependencies,
                'message': message
            }
            
        except Exception as e:
            return {
                'can_delete': False,
                'dependencies': [],
                'message': f"Error checking dependencies: {str(e)}"
            }
    
    @staticmethod
    def check_doctor_dependencies(doctor_id):
        """
        Check if doctor has dependencies that prevent deletion
        
        Args:
            doctor_id (int): Doctor ID
            
        Returns:
            dict: {
                'can_delete': bool,
                'dependencies': list,
                'message': str
            }
        """
        try:
            dependencies = []
            
            # Check appointments
            consultas = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM consultas 
                WHERE medico_id = ?
            ''', (doctor_id,))
            
            if consultas.iloc[0]['total'] > 0:
                dependencies.append(f"{consultas.iloc[0]['total']} appointment(s)")
            
            # Check medical records
            prontuarios = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM prontuarios 
                WHERE medico_id = ?
            ''', (doctor_id,))
            
            if prontuarios.iloc[0]['total'] > 0:
                dependencies.append(f"{prontuarios.iloc[0]['total']} medical record(s)")
            
            can_delete = len(dependencies) == 0
            
            if can_delete:
                message = "Doctor can be safely deleted."
            else:
                deps_text = ", ".join(dependencies)
                message = f"Doctor cannot be deleted because it is linked to: {deps_text}."
            
            return {
                'can_delete': can_delete,
                'dependencies': dependencies,
                'message': message
            }
            
        except Exception as e:
            return {
                'can_delete': False,
                'dependencies': [],
                'message': f"Error checking dependencies: {str(e)}"
            }
    
    @staticmethod
    def check_cpf_uniqueness(cpf, exclude_id=None):
        """
        Check if CPF already exists in the database
        
        Args:
            cpf (str): CPF to check
            exclude_id (int): ID to exclude from check (for edit)
            
        Returns:
            bool: True if unique, False if duplicated
        """
        try:
            clean_cpf = RelationalIntegrityChecker.clean_cpf(cpf)
            
            if exclude_id:
                result = db_manager.execute_query('''
                    SELECT COUNT(*) as total FROM pacientes 
                    WHERE cpf = ? AND id != ?
                ''', (clean_cpf, exclude_id))
            else:
                result = db_manager.execute_query('''
                    SELECT COUNT(*) as total FROM pacientes 
                    WHERE cpf = ?
                ''', (clean_cpf,))
            
            return result.iloc[0]['total'] == 0
            
        except Exception:
            return False
    
    @staticmethod
    def check_crm_uniqueness(crm, exclude_id=None):
        """
        Check if CRM already exists in the database
        
        Args:
            crm (str): CRM to check
            exclude_id (int): ID to exclude from check (for edit)
            
        Returns:
            bool: True if unique, False if duplicated
        """
        try:
            if exclude_id:
                result = db_manager.execute_query('''
                    SELECT COUNT(*) as total FROM medicos 
                    WHERE crm = ? AND id != ?
                ''', (crm.upper(), exclude_id))
            else:
                result = db_manager.execute_query('''
                    SELECT COUNT(*) as total FROM medicos 
                    WHERE crm = ?
                ''', (crm.upper(),))
            
            return result.iloc[0]['total'] == 0
            
        except Exception:
            return False
    
    @staticmethod
    def validate_patient_data(data, exclude_id=None):
        """
        Validate complete patient data
        
        Args:
            data (dict): Patient data
            exclude_id (int): ID to exclude in uniqueness checks
            
        Returns:
            dict: {
                'valid': bool,
                'errors': list
            }
        """
        errors = []
        
    # Validate required fields
        required_fields = ['nome', 'cpf', 'data_nascimento', 'genero', 'telefone']
        for field in required_fields:
            if not data.get(field, '').strip():
                field_names = {
                    'nome': 'Full name',
                    'cpf': 'CPF',
                    'data_nascimento': 'Birth date',
                    'genero': 'Gender',
                    'telefone': 'Phone'
                }
                errors.append(f"{field_names[field]} is required.")
        
    # Validate CPF
        if data.get('cpf'):
            if not RelationalIntegrityChecker.validate_cpf(data['cpf']):
                errors.append("Invalid CPF.")
            elif not RelationalIntegrityChecker.check_cpf_uniqueness(data['cpf'], exclude_id):
                errors.append("CPF already registered in the system.")
        
    # Validate email if provided
        if data.get('email'):
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, data['email']):
                errors.append("Invalid email.")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    @staticmethod
    def validate_doctor_data(data, exclude_id=None):
        """
        Validate complete doctor data
        
        Args:
            data (dict): Doctor data
            exclude_id (int): ID to exclude in uniqueness checks
            
        Returns:
            dict: {
                'valid': bool,
                'errors': list
            }
        """
        errors = []
        
    # Validate required fields
        required_fields = ['nome', 'crm', 'especialidade', 'telefone']
        for field in required_fields:
            if not data.get(field, '').strip():
                field_names = {
                    'nome': 'Full name',
                    'crm': 'CRM',
                    'especialidade': 'Specialty',
                    'telefone': 'Phone'
                }
                errors.append(f"{field_names[field]} is required.")
        
    # Validate CRM
        if data.get('crm'):
            if not RelationalIntegrityChecker.validate_crm(data['crm']):
                errors.append("Invalid CRM. Use format: CRM/UF 123456")
            elif not RelationalIntegrityChecker.check_crm_uniqueness(data['crm'], exclude_id):
                errors.append("CRM already registered in the system.")
        
    # Validate email if provided
        if data.get('email'):
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, data['email']):
                errors.append("Invalid email.")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

# Instância global para uso direto
integrity_checker = RelationalIntegrityChecker()

# Utility functions for direct use
def can_delete_patient(patient_id):
    """Check if a patient can be deleted"""
    return integrity_checker.check_patient_dependencies(patient_id)

def can_delete_doctor(doctor_id):
    """Check if a doctor can be deleted"""
    return integrity_checker.check_doctor_dependencies(doctor_id)

def validate_patient(data, exclude_id=None):
    """Validate patient data"""
    return integrity_checker.validate_patient_data(data, exclude_id)

def validate_doctor(data, exclude_id=None):
    """Validate doctor data"""
    return integrity_checker.validate_doctor_data(data, exclude_id)

if __name__ == "__main__":
    # Module tests
    print("🧪 Running validations...")

    # CPF test
    test_cpfs = ["12345678901", "000.000.000-00", "123.456.789-09"]
    for cpf in test_cpfs:
        valid = integrity_checker.validate_cpf(cpf)
        print(f"CPF {cpf}: {'✅ Valid' if valid else '❌ Invalid'}")

    # CRM test
    test_crms = ["CRM/SP 123456", "crm/rj 98765", "CRM123456"]
    for crm in test_crms:
        valid = integrity_checker.validate_crm(crm)
        print(f"CRM {crm}: {'✅ Valid' if valid else '❌ Invalid'}")

    print("✅ Tests completed!")
