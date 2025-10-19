#!/usr/bin/env python3
"""
Medical Prescriptions Page
System for generating medical prescriptions in PDF
"""

import dash
from dash import dcc, html, Input, Output, State, callback, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime, date
import os

from utils.db_manager import db_manager
from utils.prescription_generator import create_prescription_pdf

# Page layout
def create_layout():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("💊 Medical Prescriptions", className="mb-4"),
                
                # New Prescription Form
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📝 New Prescription", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dbc.Row([
                            # Patient Data
                            dbc.Col([
                                html.H6("👤 Patient Data", className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Patient:"),
                                        dcc.Dropdown(
                                            id="select-patient-prescription",
                                            placeholder="Select a patient...",
                                            className="mb-3"
                                        )
                                    ], md=8),
                                    
                                    dbc.Col([
                                        dbc.Label("Consultation Date:"),
                                        dcc.DatePickerSingle(
                                            id="date-prescription",
                                            date=date.today(),
                                            display_format='DD/MM/YYYY',
                                            className="mb-3"
                                        )
                                    ], md=4)
                                ]),
                                
                                # Selected patient information
                                html.Div(id="info-patient-prescription", className="mb-3")
                                
                            ], md=6),
                            
                            # Doctor Data
                            dbc.Col([
                                html.H6("👨‍⚕️ Doctor Data", className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Doctor:"),
                                        dbc.Input(
                                            id="doctor-name",
                                            placeholder="Doctor's name",
                                            value="Dr. John Silva",
                                            className="mb-3"
                                        )
                                    ], md=12)
                                ]),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("CRM/License Number:"),
                                        dbc.Input(
                                            id="doctor-crm",
                                            placeholder="CRM/UF 123456",
                                            value="CRM/SP 123456",
                                            className="mb-3"
                                        )
                                    ], md=6),
                                    
                                    dbc.Col([
                                        dbc.Label("Specialty:"),
                                        dbc.Input(
                                            id="doctor-specialty",
                                            placeholder="Specialty",
                                            value="General Medicine",
                                            className="mb-3"
                                        )
                                    ], md=6)
                                ])
                                
                            ], md=6)
                        ]),
                        
                        html.Hr(),
                        
                        # Medications
                        html.H6("💊 Medications", className="mb-3"),
                        
                        # Form to add medication
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Medication Name:"),
                                dbc.Input(
                                    id="medication-name",
                                    placeholder="Ex: Paracetamol 500mg"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label("Dosage:"),
                                dbc.Input(
                                    id="medication-dosage",
                                    placeholder="Ex: 1 tablet"
                                )
                            ], md=2),
                            
                            dbc.Col([
                                dbc.Label("Frequency:"),
                                dbc.Input(
                                    id="medication-frequency",
                                    placeholder="Ex: Every 8 hours"
                                )
                            ], md=2),
                            
                            dbc.Col([
                                dbc.Label("Duration:"),
                                dbc.Input(
                                    id="medication-duration",
                                    placeholder="Ex: 7 days"
                                )
                            ], md=2),
                            
                            dbc.Col([
                                dbc.Label("Instructions:"),
                                dbc.Input(
                                    id="medication-instructions",
                                    placeholder="Ex: Take with water"
                                )
                            ], md=2),
                            
                            dbc.Col([
                                dbc.Label(" "),
                                dbc.Button(
                                    "➕ Add",
                                    id="btn-add-medication",
                                    color="success",
                                    size="sm",
                                    className="d-block"
                                )
                            ], md=1)
                        ], className="mb-3"),
                        
                        # List of added medications
                        html.Div(id="medications-list", className="mb-3"),
                        
                        html.Hr(),
                        
                        # Notes
                        html.H6("📋 Observations", className="mb-3"),
                        dbc.Textarea(
                            id="prescription-observations",
                            placeholder="Medical notes, special instructions, follow-up...",
                            rows=3,
                            className="mb-3"
                        ),
                        
                        # Action buttons
                        dbc.Row([
                            dbc.Col([
                                dbc.Button(
                                    "📄 Generate Prescription PDF",
                                    id="btn-generate-prescription",
                                    color="primary",
                                    size="lg",
                                    className="me-2"
                                ),
                                dbc.Button(
                                    "🔄 Clear Form",
                                    id="btn-clear-prescription",
                                    color="secondary",
                                    outline=True,
                                    size="lg"
                                )
                            ])
                        ])
                    ])
                ], className="mb-4"),
                
                # Prescription History
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📚 Prescription History", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="prescription-history")
                    ])
                ])
            ])
        ]),
        
        # Stores for data
        dcc.Store(id='medications-store', data=[]),
        dcc.Store(id='prescription-generated-store'),
        
        # Confirmation modal
        dbc.Modal([
            dbc.ModalHeader("✅ Prescription Generated Successfully!"),
            dbc.ModalBody([
                html.P("The prescription was generated and saved successfully."),
                html.Div(id="modal-prescription-info")
            ]),
            dbc.ModalFooter([
                dbc.Button("📥 Download PDF", id="btn-download-pdf", color="primary", className="me-2"),
                dbc.Button("Close", id="btn-close-modal", color="secondary")
            ])
        ], id="modal-prescription-success", is_open=False)
        
    ], fluid=True)

# Callbacks
@callback(
    Output('select-patient-prescription', 'options'),
    Input('select-patient-prescription', 'id')
)
def load_patients_options(trigger):
    """Loads patient options"""
    try:
        patients = db_manager.execute_query('''
            SELECT id, name, cpf FROM patients 
            WHERE active = 1 
            ORDER BY name
        ''')
        
        options = [
            {
                'label': f"{row['name']} - CPF: {row['cpf']}", 
                'value': row['id']
            }
            for _, row in patients.iterrows()
        ]
        
        return options
        
    except Exception as e:
        return []

@callback(
    Output('info-patient-prescription', 'children'),
    Input('select-patient-prescription', 'value')
)
def show_patient_info(patient_id):
    """Shows selected patient information"""
    if not patient_id:
        return ""
    
    try:
        patient = db_manager.execute_query('''
            SELECT name, cpf, birth_date, phone, address 
            FROM patients WHERE id = ?
        ''', (patient_id,))
        
        if not patient.empty:
            p = patient.iloc[0]
            
            return dbc.Alert([
                html.Strong(f"👤 {p['name']}"), html.Br(),
                f"📄 CPF: {p['cpf']}", html.Br(),
                f"🎂 Birth Date: {p['birth_date']}", html.Br(),
                f"📞 Phone: {p['phone']}", html.Br(),
                f"🏠 Address: {p['address']}"
            ], color="info", className="mb-0")
        
        return ""
        
    except Exception as e:
        return dbc.Alert(f"Error loading data: {str(e)}", color="danger")

@callback(
    [Output('medications-store', 'data'),
     Output('medication-name', 'value'),
     Output('medication-dosage', 'value'),
     Output('medication-frequency', 'value'),
     Output('medication-duration', 'value'),
     Output('medication-instructions', 'value')],
    Input('btn-add-medication', 'n_clicks'),
    [State('medications-store', 'data'),
     State('medication-name', 'value'),
     State('medication-dosage', 'value'),
     State('medication-frequency', 'value'),
     State('medication-duration', 'value'),
     State('medication-instructions', 'value')],
    prevent_initial_call=True
)
def add_medication(n_clicks, current_medications, name, dosage, frequency, duration, instructions):
    """Adds medication to list"""
    if not n_clicks or not name:
        return current_medications, "", "", "", "", ""
    
    new_medication = {
        'name': name,
        'dosage': dosage or "",
        'frequency': frequency or "",
        'duration': duration or "",
        'instructions': instructions or ""
    }
    
    current_medications.append(new_medication)
    
    # Clear fields
    return current_medications, "", "", "", "", ""

@callback(
    Output('medications-list', 'children'),
    Input('medications-store', 'data')
)
def update_medications_list(medications):
    """Updates medications list"""
    if not medications:
        return dbc.Alert("No medications added.", color="light", className="text-center")
    
    items = []
    for i, med in enumerate(medications):
        card = dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.H6(f"💊 {med['name']}", className="mb-1"),
                        html.Small([
                            f"Dosage: {med['dosage']}" if med['dosage'] else "",
                            f" | Frequency: {med['frequency']}" if med['frequency'] else "",
                            f" | Duration: {med['duration']}" if med['duration'] else "",
                            html.Br() if med['instructions'] else "",
                            f"Instructions: {med['instructions']}" if med['instructions'] else ""
                        ], className="text-muted")
                    ], md=10),
                    dbc.Col([
                        dbc.Button(
                            "🗑️",
                            id={'type': 'btn-remove-med', 'index': i},
                            color="danger",
                            size="sm",
                            outline=True
                        )
                    ], md=2, className="text-end")
                ])
            ])
        ], className="mb-2")
        
        items.append(card)
    
    return items

# Callback to generate prescription
@callback(
    [Output('modal-prescription-success', 'is_open'),
     Output('prescription-generated-store', 'data'),
     Output('modal-prescription-info', 'children')],
    Input('btn-generate-prescription', 'n_clicks'),
    [State('select-patient-prescription', 'value'),
     State('date-prescription', 'date'),
     State('doctor-name', 'value'),
     State('doctor-crm', 'value'),
     State('doctor-specialty', 'value'),
     State('medications-store', 'data'),
     State('prescription-observations', 'value')],
    prevent_initial_call=True
)
def generate_prescription(n_clicks, patient_id, consultation_date, doctor_name, doctor_crm, 
                         doctor_specialty, medications, observations):
    """Generates prescription PDF"""
    if not n_clicks or not patient_id:
        return False, None, ""
    
    try:
        # Search patient data
        patient = db_manager.execute_query('''
            SELECT name, cpf, birth_date, address 
            FROM patients WHERE id = ?
        ''', (patient_id,)).iloc[0]
        
        # Prepare data for PDF
        prescription_data = {
            'clinic': {
                'name': 'ClinicCare - Medical Center',
                'address': 'Av. Paulista, 1000 - Bela Vista - São Paulo/SP - CEP: 01310-100',
                'phone': '(11) 3456-7890',
                'email': 'contact@cliniccare.com.br'
            },
            'patient': {
                'name': patient['name'],
                'cpf': patient['cpf'],
                'birth_date': patient['birth_date'],
                'address': patient['address']
            },
            'doctor': {
                'name': doctor_name,
                'crm': doctor_crm,
                'specialty': doctor_specialty
            },
            'medications': medications,
            'observations': observations or "",
            'date': datetime.strptime(consultation_date, '%Y-%m-%d').strftime('%d/%m/%Y')
        }
        
        # Generate PDF
        pdf_path = create_prescription_pdf(prescription_data)
        
        # Save to history (optional - implement prescriptions table)
        
        modal_info = html.Div([
            html.P(f"📄 File: {os.path.basename(pdf_path)}"),
            html.P(f"👤 Patient: {patient['name']}"),
            html.P(f"📅 Date: {prescription_data['date']}")
        ])
        
        return True, {'pdf_path': pdf_path}, modal_info
        
    except Exception as e:
        modal_info = dbc.Alert(f"Error generating prescription: {str(e)}", color="danger")
        return True, None, modal_info

@callback(
    Output('modal-prescription-success', 'is_open', allow_duplicate=True),
    Input('btn-close-modal', 'n_clicks'),
    prevent_initial_call=True
)
def close_modal(n_clicks):
    """Closes modal"""
    if n_clicks:
        return False
    return dash.no_update