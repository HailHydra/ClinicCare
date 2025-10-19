# ClinicCare System Settings

import os

# Server settings
SERVER_CONFIG = {
    'host': os.getenv('HOST', '127.0.0.1'),
    'port': int(os.getenv('PORT', 8050)),
    'debug': os.getenv('DASH_DEBUG', 'False').lower() == 'true',
    'dev_tools_hot_reload': False,  # Disabled to avoid callback issues
    'dev_tools_ui': os.getenv('DASH_DEBUG', 'False').lower() == 'true'
}

# Database settings
DATABASE_CONFIG = {
    'path': 'data/clinic_system.db',
    'backup_enabled': True,
    'backup_interval_hours': 24
}

# Application settings
APP_CONFIG = {
    'name': 'ClinicCare - Clinic Management System',
    'version': '1.0.0',
    'description': 'ClinicCare Solutions',
    'support_email': 'suporte@cliniccare.com'
}

# Interface settings
UI_CONFIG = {
    'theme': 'bootstrap',
    'sidebar_width': 2,
    'content_width': 10,
    'enable_mobile_navbar': True,
    'auto_refresh_interval': 30  # seconds
}

# Security settings
SECURITY_CONFIG = {
    'enable_auth': False,  # For development
    'session_timeout': 3600,  # seconds
    'max_login_attempts': 3
}

# Communication settings
COMMUNICATION_CONFIG = {
    'enable_email': False,  # For development
    'enable_sms': False,    # For development
    'reminder_advance_days': 1,
    'reminder_time': '09:00'
}

# Reports settings
REPORTS_CONFIG = {
    'default_period_days': 30,
    'enable_pdf_export': True,
    'enable_excel_export': True,
    'max_records_per_report': 10000
}

# Logging settings
LOGGING_CONFIG = {
    'level': 'INFO',
    'file': 'logs/cliniccare.log',
    'max_size_mb': 10,
    'backup_count': 5
}
