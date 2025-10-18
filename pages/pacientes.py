#!/usr/bin/env python3
"""
Patient Management Page - Complete CRUD
System for registering, editing, listing, and deleting patients
"""

import dash
from dash import dcc, html, Input, Output, State, callback, dash_table, ALL
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime, date
import json

from utils.db_manager import db_manager
from utils.relational_checks import integrity_checker, validate_patient, can_delete_patient

def create_layout():
    return dbc.Container([
        # Page title
        dbc.Row([
            dbc.Col([
                html.H2("👥 Patient Management", className="mb-4"),
                
                # Button for new patient
                dbc.Button(
                    "➕ New Patient",
                    id="btn-novo-paciente",
                    color="success",
                    className="mb-3"
                )
            ])
        ]),
        
        # Filters and search
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("🔍 Search Patient:"),
                                dbc.Input(
                                    id="search-paciente",
                                    placeholder="Name, CPF or phone...",
                                    debounce=True
                                )
                            ], md=6),
                            
                            dbc.Col([
                                dbc.Label("📊 Status:"),
                                dcc.Dropdown(
                                    id="filter-status-paciente",
                                    options=[
                                        {'label': 'All', 'value': 'todos'},
                                        {'label': '✅ Active', 'value': 'ativo'},
                                        {'label': '❌ Inactive', 'value': 'inativo'}
                                    ],
                                    value='todos'
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label(" "),
                                dbc.Button(
                                    "🔄 Refresh",
                                    id="btn-refresh-pacientes",
                                    color="primary",
                                    outline=True,
                                    className="d-block"
                                )
                            ], md=3)
                        ])
                    ])
                ])
            ])
        ], className="mb-4"),
        
        # Patients table
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📋 Patients List", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="tabela-pacientes")
                    ])
                ])
            ])
        ]),
        
        # Modal for registration/editing
        dbc.Modal([
            dbc.ModalHeader([
                html.H4(id="modal-paciente-title")
            ]),
            dbc.ModalBody([
                # Alerts
                html.Div(id="alert-paciente"),
                
                # Form
                dbc.Form([
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Full Name *:"),
                            dbc.Input(
                                id="input-nome-paciente",
                                placeholder="Patient's full name",
                                required=True
                            )
                        ], md=8),
                        
                        dbc.Col([
                            dbc.Label("CPF *:"),
                            dbc.Input(
                                id="input-cpf-paciente",
                                placeholder="000.000.000-00",
                                required=True
                            )
                        ], md=4)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Birth Date *:"),
                            dcc.DatePickerSingle(
                                id="input-nascimento-paciente",
                                display_format='DD/MM/YYYY',
                                placeholder="Select date"
                            )
                        ], md=4),
                        
                        dbc.Col([
                            dbc.Label("Gender *:"),
                            dcc.Dropdown(
                                id="input-genero-paciente",
                                options=[
                                    {'label': 'Male', 'value': 'M'},
                                    {'label': 'Female', 'value': 'F'},
                                    {'label': 'Other', 'value': 'O'}
                                ],
                                placeholder="Select gender"
                            )
                        ], md=4),
                        
                        dbc.Col([
                            dbc.Label("Marital Status:"),
                            dcc.Dropdown(
                                id="input-estado-civil-paciente",
                                options=[
                                    {'label': 'Single', 'value': 'solteiro'},
                                    {'label': 'Married', 'value': 'casado'},
                                    {'label': 'Divorced', 'value': 'divorciado'},
                                    {'label': 'Widowed', 'value': 'viuvo'}
                                ],
                                placeholder="Marital status"
                            )
                        ], md=4)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Phone *:"),
                            dbc.Input(
                                id="input-telefone-paciente",
                                placeholder="(11) 99999-9999",
                                required=True
                            )
                        ], md=6),
                        
                        dbc.Col([
                            dbc.Label("Email:"),
                            dbc.Input(
                                id="input-email-paciente",
                                type="email",
                                placeholder="email@example.com"
                            )
                        ], md=6)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Address:"),
                            dbc.Textarea(
                                id="input-endereco-paciente",
                                placeholder="Complete address",
                                rows=2
                            )
                        ], md=8),
                        
                        dbc.Col([
                            dbc.Label("Status:"),
                            dcc.Dropdown(
                                id="input-status-paciente",
                                options=[
                                    {'label': '✅ Active', 'value': 1},
                                    {'label': '❌ Inactive', 'value': 0}
                                ],
                                value=1
                            )
                        ], md=4)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Notes:"),
                            dbc.Textarea(
                                id="input-observacoes-paciente",
                                placeholder="Medical notes, allergies, etc.",
                                rows=3
                            )
                        ])
                    ])
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button(
                    "💾 Save",
                    id="btn-salvar-paciente",
                    color="success",
                    className="me-2"
                ),
                dbc.Button(
                    "🧹 Clear",
                    id="btn-limpar-paciente",
                    color="secondary",
                    outline=True,
                    className="me-2"
                ),
                dbc.Button(
                    "❌ Cancel",
                    id="btn-cancelar-paciente",
                    color="danger",
                    outline=True
                )
            ])
        ], id="modal-paciente", size="lg", is_open=False),
        
        # Confirmation modal for deletion
        dbc.Modal([
            dbc.ModalHeader("⚠️ Confirmar Exclusão"),
            dbc.ModalBody([
                html.Div(id="confirm-delete-message-paciente")
            ]),
            dbc.ModalFooter([
                dbc.Button(
                    "🗑️ Confirmar Exclusão",
                    id="btn-confirm-delete-paciente",
                    color="danger",
                    className="me-2"
                ),
                dbc.Button(
                    "❌ Cancel",
                    id="btn-cancel-delete-paciente",
                    color="secondary"
                )
            ])
        ], id="modal-confirm-delete-paciente", is_open=False),
        
        # Stores for data
        dcc.Store(id='paciente-edit-id', data=None),
        dcc.Store(id='paciente-delete-id', data=None),
        dcc.Store(id='pacientes-data', data=[]),
        
        # Toast for notifications
        html.Div(id="toast-container-pacientes")
        
    ], fluid=True)

# Callback to load patient data
@callback(
    Output('pacientes-data', 'data'),
    [Input('btn-refresh-pacientes', 'n_clicks'),
     Input('search-paciente', 'value'),
     Input('filter-status-paciente', 'value')],
    prevent_initial_call=False
)
def load_pacientes_data(refresh_clicks, search_term, status_filter):
    """Loads patient data with filters"""
    try:
        # Base query
        query = '''
            SELECT 
                id, nome, cpf, data_nascimento, genero, telefone, 
                email, endereco, estado_civil, observacoes, ativo,
                data_cadastro
            FROM pacientes
            WHERE 1=1
        '''
        params = []
        
        # Filter by status
        if status_filter != 'todos':
            query += ' AND ativo = ?'
            params.append(1 if status_filter == 'ativo' else 0)
        
        # Search filter
        if search_term:
            query += ' AND (nome LIKE ? OR cpf LIKE ? OR telefone LIKE ?)'
            search_param = f'%{search_term}%'
            params.extend([search_param, search_param, search_param])
        
        query += ' ORDER BY nome'
        
        df = db_manager.execute_query(query, params)
        
        if df.empty:
            return []
        
        # Format data for display
        pacientes = []
        for _, row in df.iterrows():
            paciente = {
                'id': row['id'],
                'nome': row['nome'],
                'cpf': integrity_checker.format_cpf(row['cpf']),
                'cpf_raw': row['cpf'],
                'data_nascimento': row['data_nascimento'],
                'genero': row['genero'],
                'telefone': row['telefone'],
                'email': row['email'] or '',
                'endereco': row['endereco'] or '',
                'estado_civil': row['estado_civil'] or '',
                'observacoes': row['observacoes'] or '',
                'ativo': row['ativo'],
                'data_cadastro': row['data_cadastro']
            }
            pacientes.append(paciente)
        
        return pacientes
        
    except Exception as e:
        print(f"Error loading patients: {e}")
        return []

# Callback to render table
@callback(
    Output('tabela-pacientes', 'children'),
    Input('pacientes-data', 'data')
)
def render_pacientes_table(pacientes_data):
    """Renders patients table"""
    if not pacientes_data:
        return dbc.Alert("No patients found.", color="info", className="text-center")
    
    # Create table rows
    table_rows = []
    for index, paciente in enumerate(pacientes_data, 1):  # Começar numeração em 1
        # Status badge
        status_badge = html.Span(
            "✅ Active" if paciente['ativo'] else "❌ Inactive",
            className=f"badge bg-{'success' if paciente['ativo'] else 'danger'}"
        )

        # Gender
        genero_map = {'M': 'Male', 'F': 'Female', 'O': 'Other'}
        genero_display = genero_map.get(paciente['genero'], paciente['genero'])

        # Action buttons
        action_buttons = dbc.ButtonGroup([
            dbc.Button(
                "✏️",
                id={'type': 'btn-edit-paciente', 'index': paciente['id']},
                color="primary",
                size="sm",
                title="Edit patient"
            ),
            dbc.Button(
                "🗑️",
                id={'type': 'btn-delete-paciente', 'index': paciente['id']},
                color="danger",
                size="sm",
                title="Delete patient"
            )
        ])

        row = html.Tr([
            html.Td(index),  # Sequential ID in interface
            html.Td(paciente['nome']),
            html.Td(paciente['cpf']),
            html.Td(genero_display),
            html.Td(paciente['telefone']),
            html.Td(paciente['email']),
            html.Td(status_badge),
            html.Td(paciente['data_cadastro'][:10] if paciente['data_cadastro'] else ''),
            html.Td(action_buttons)
        ])
        table_rows.append(row)
    
    # Complete table
    table = dbc.Table([
        html.Thead([
            html.Tr([
                html.Th("ID"),
                html.Th("Full Name"),
                html.Th("CPF"),
                html.Th("Gender"),
                html.Th("Phone"),
                html.Th("Email"),
                html.Th("Status"),
                html.Th("Registration"),
                html.Th("Actions")
            ])
        ]),
        html.Tbody(table_rows)
    ], striped=True, bordered=True, hover=True, responsive=True)
    
    return table

# Callback to open new patient modal
@callback(
    [Output('modal-paciente', 'is_open'),
     Output('modal-paciente-title', 'children'),
     Output('paciente-edit-id', 'data')],
    [Input('btn-novo-paciente', 'n_clicks'),
     Input('btn-cancelar-paciente', 'n_clicks')],
    [State('modal-paciente', 'is_open')],
    prevent_initial_call=True
)
def toggle_modal_novo_paciente(novo_clicks, cancelar_clicks, is_open):
    """Controls opening/closing modal for new patient"""
    ctx = dash.callback_context

    if ctx.triggered:
        button_id = ctx.triggered[0]['prop_id'].split('.')[0]

        if button_id == 'btn-novo-paciente':
            return True, "➕ New Patient", None
        elif button_id == 'btn-cancelar-paciente':
            return False, "", None

    return is_open, "", None

# Callback to edit patient
@callback(
    [Output('modal-paciente', 'is_open', allow_duplicate=True),
     Output('modal-paciente-title', 'children', allow_duplicate=True),
     Output('paciente-edit-id', 'data', allow_duplicate=True),
     Output('input-nome-paciente', 'value'),
     Output('input-cpf-paciente', 'value'),
     Output('input-nascimento-paciente', 'date'),
     Output('input-genero-paciente', 'value'),
     Output('input-telefone-paciente', 'value'),
     Output('input-email-paciente', 'value'),
     Output('input-endereco-paciente', 'value'),
     Output('input-estado-civil-paciente', 'value'),
     Output('input-status-paciente', 'value'),
     Output('input-observacoes-paciente', 'value')],
    Input({'type': 'btn-edit-paciente', 'index': ALL}, 'n_clicks'),
    [State('pacientes-data', 'data')],
    prevent_initial_call=True
)
def edit_paciente(edit_clicks, pacientes_data):
    """Opens modal for patient editing"""
    ctx = dash.callback_context

    if not ctx.triggered or not any(edit_clicks):
        return dash.no_update

    # Identify which button was clicked
    button_id = ctx.triggered[0]['prop_id']
    paciente_id = eval(button_id.split('.')[0])['index']

    # Find patient data
    paciente = next((p for p in pacientes_data if p['id'] == paciente_id), None)

    if not paciente:
        return dash.no_update

    return (
        True,  # modal open
        f"✏️ Edit Patient: {paciente['nome']}",
        paciente_id,
        paciente['nome'],
        paciente['cpf'],
        paciente['data_nascimento'],
        paciente['genero'],
        paciente['telefone'],
        paciente['email'],
        paciente['endereco'],
        paciente['estado_civil'],
        paciente['ativo'],
        paciente['observacoes']
    )

# Callback to clear form
@callback(
    [Output('input-nome-paciente', 'value', allow_duplicate=True),
     Output('input-cpf-paciente', 'value', allow_duplicate=True),
     Output('input-nascimento-paciente', 'date', allow_duplicate=True),
     Output('input-genero-paciente', 'value', allow_duplicate=True),
     Output('input-telefone-paciente', 'value', allow_duplicate=True),
     Output('input-email-paciente', 'value', allow_duplicate=True),
     Output('input-endereco-paciente', 'value', allow_duplicate=True),
     Output('input-estado-civil-paciente', 'value', allow_duplicate=True),
     Output('input-status-paciente', 'value', allow_duplicate=True),
     Output('input-observacoes-paciente', 'value', allow_duplicate=True)],
    Input('btn-limpar-paciente', 'n_clicks'),
    prevent_initial_call=True
)
def limpar_formulario_paciente(limpar_clicks):
    """Clears all form fields"""
    if limpar_clicks:
        return "", "", None, None, "", "", "", None, 1, ""
    return dash.no_update

# Callback to save patient
@callback(
    [Output('alert-paciente', 'children'),
     Output('modal-paciente', 'is_open', allow_duplicate=True),
     Output('btn-refresh-pacientes', 'n_clicks', allow_duplicate=True),
     Output('toast-container-pacientes', 'children', allow_duplicate=True)],
    Input('btn-salvar-paciente', 'n_clicks'),
    [State('paciente-edit-id', 'data'),
     State('input-nome-paciente', 'value'),
     State('input-cpf-paciente', 'value'),
     State('input-nascimento-paciente', 'date'),
     State('input-genero-paciente', 'value'),
     State('input-telefone-paciente', 'value'),
     State('input-email-paciente', 'value'),
     State('input-endereco-paciente', 'value'),
     State('input-estado-civil-paciente', 'value'),
     State('input-status-paciente', 'value'),
     State('input-observacoes-paciente', 'value')],
    prevent_initial_call=True
)
def salvar_paciente(salvar_clicks, edit_id, nome, cpf, nascimento, genero,
                   telefone, email, endereco, estado_civil, status, observacoes):
    """Salva ou atualiza paciente"""
    if not salvar_clicks:
        return "", dash.no_update, dash.no_update, dash.no_update

    try:
        # Debug: Log received values
        print(f"DEBUG - Valores recebidos:")
        print(f"  edit_id: {edit_id} (tipo: {type(edit_id)})")
        print(f"  nome: {nome} (tipo: {type(nome)})")
        print(f"  cpf: {cpf} (tipo: {type(cpf)})")
        print(f"  nascimento: {nascimento} (tipo: {type(nascimento)})")
        print(f"  genero: {genero} (tipo: {type(genero)})")
        print(f"  status: {status} (tipo: {type(status)})")

        # Prepare data with robust None handling
        data = {
            'nome': str(nome) if nome is not None else '',
            'cpf': str(cpf) if cpf is not None else '',
            'data_nascimento': str(nascimento) if nascimento is not None else '',
            'genero': str(genero) if genero is not None else '',
            'telefone': str(telefone) if telefone is not None else '',
            'email': str(email) if email is not None else '',
            'endereco': str(endereco) if endereco is not None else '',
            'estado_civil': str(estado_civil) if estado_civil is not None else '',
            'observacoes': str(observacoes) if observacoes is not None else ''
        }

        print(f"DEBUG - Dados preparados: {data}")

        # Validate data with error handling
        validation = validate_patient(data, edit_id)
        print(f"DEBUG - Validation result: {validation}")

        if validation is None:
            raise Exception("Validation function returned None")

        if not validation.get('valid', False):
            errors = validation.get('errors', ['Unknown validation error'])
            errors_html = [html.Li(error) for error in errors]
            alert = dbc.Alert([
                html.H6("❌ Validation Errors:", className="mb-2"),
                html.Ul(errors_html)
            ], color="danger")
            return alert, dash.no_update, dash.no_update, dash.no_update

        # Clean CPF
        cpf_clean = integrity_checker.clean_cpf(data['cpf'])
        print(f"DEBUG - CPF limpo: {cpf_clean}")

        if edit_id:
            # Update existing patient
            print(f"DEBUG - Atualizando paciente ID: {edit_id}")
            result = db_manager.execute_insert('''
                UPDATE pacientes SET
                    nome = ?, cpf = ?, data_nascimento = ?, genero = ?,
                    telefone = ?, email = ?, endereco = ?, estado_civil = ?,
                    observacoes = ?, ativo = ?
                WHERE id = ?
            ''', (data['nome'], cpf_clean, data['data_nascimento'], data['genero'],
                  data['telefone'], data['email'], data['endereco'], data['estado_civil'],
                  data['observacoes'], status, edit_id))

            print(f"DEBUG - UPDATE result: {result}")
            success_msg = f"Patient {data['nome']} updated successfully!"
            action_type = "updated"
        else:
            # Create new patient
            print(f"DEBUG - Creating new patient")
            result = db_manager.execute_insert('''
                INSERT INTO pacientes
                (nome, cpf, data_nascimento, genero, telefone, email,
                 endereco, estado_civil, observacoes, ativo, data_cadastro)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data['nome'], cpf_clean, data['data_nascimento'], data['genero'],
                  data['telefone'], data['email'], data['endereco'], data['estado_civil'],
                  data['observacoes'], status, datetime.now().isoformat()))

            print(f"DEBUG - INSERT result: {result}")
            success_msg = f"Patient {data['nome']} registered successfully!"
            action_type = "registered"

        # Create success toast
        toast = dbc.Toast(
            success_msg,
            header="✅ Operation Completed",
            is_open=True,
            dismissable=True,
            duration=4000,
            icon="success",
            style={
                "position": "fixed",
                "top": 66,
                "right": 10,
                "width": 350,
                "z-index": 9999
            }
        )

        # Close modal and update list
        return "", False, 1, toast

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"COMPLETE ERROR: {error_details}")

        alert = dbc.Alert([
            html.H6("❌ Error saving patient:", className="mb-2"),
            html.P(str(e)),
            html.Details([
                html.Summary("Technical details"),
                html.Pre(error_details, style={'font-size': '12px', 'max-height': '200px', 'overflow': 'auto'})
            ])
        ], color="danger")
        return alert, dash.no_update, dash.no_update, dash.no_update

# Callback to confirm deletion
@callback(
    [Output('modal-confirm-delete-paciente', 'is_open'),
     Output('confirm-delete-message-paciente', 'children'),
     Output('paciente-delete-id', 'data')],
    [Input({'type': 'btn-delete-paciente', 'index': ALL}, 'n_clicks'),
     Input('btn-cancel-delete-paciente', 'n_clicks')],
    [State('pacientes-data', 'data'),
     State('modal-confirm-delete-paciente', 'is_open')],
    prevent_initial_call=True
)
def confirm_delete_paciente(delete_clicks, cancel_clicks, pacientes_data, is_open):
    """Opens deletion confirmation modal"""
    ctx = dash.callback_context

    if not ctx.triggered:
        return dash.no_update

    button_id = ctx.triggered[0]['prop_id']

    if 'btn-cancel-delete-paciente' in button_id:
        return False, "", None

    if 'btn-delete-paciente' in button_id and any(delete_clicks):
        # Identify patient
        paciente_id = eval(button_id.split('.')[0])['index']
        paciente = next((p for p in pacientes_data if p['id'] == paciente_id), None)

        if not paciente:
            return dash.no_update

        # Check dependencies
        check_result = can_delete_patient(paciente_id)

        if check_result['can_delete']:
            message = html.Div([
                html.P(f"Are you sure you want to delete the patient:"),
                html.H5(f"👤 {paciente['nome']}", className="text-primary"),
                html.P(f"📄 CPF: {paciente['cpf']}"),
                html.Hr(),
                html.P("⚠️ This action cannot be undone!", className="text-warning")
            ])
        else:
            message = html.Div([
                html.P(f"❌ Cannot delete patient:"),
                html.H5(f"👤 {paciente['nome']}", className="text-danger"),
                html.Hr(),
                html.P(check_result['message'], className="text-warning")
            ])

        return True, message, paciente_id if check_result['can_delete'] else None

    return dash.no_update

# Callback to execute deletion
@callback(
    [Output('modal-confirm-delete-paciente', 'is_open', allow_duplicate=True),
     Output('btn-refresh-pacientes', 'n_clicks', allow_duplicate=True),
     Output('toast-container-pacientes', 'children')],
    Input('btn-confirm-delete-paciente', 'n_clicks'),
    [State('paciente-delete-id', 'data'),
     State('pacientes-data', 'data')],
    prevent_initial_call=True
)
def execute_delete_paciente(confirm_clicks, delete_id, pacientes_data):
    """Executes patient deletion"""
    if not confirm_clicks or not delete_id:
        return dash.no_update

    try:
        # Find patient name
        paciente = next((p for p in pacientes_data if p['id'] == delete_id), None)
        nome_paciente = paciente['nome'] if paciente else 'Paciente'

        # Execute deletion
        db_manager.execute_insert('DELETE FROM pacientes WHERE id = ?', (delete_id,))

        # Success toast
        toast = dbc.Toast(
            f"✅ Patient {nome_paciente} deleted successfully!",
            header="Deletion Completed",
            is_open=True,
            dismissable=True,
            duration=4000,
            icon="success",
            style={"position": "fixed", "top": 66, "right": 10, "width": 350, "z-index": 9999}
        )

        return False, 1, toast

    except Exception as e:
        # Error toast
        toast = dbc.Toast(
            f"❌ Error deleting patient: {str(e)}",
            header="Deletion Error",
            is_open=True,
            dismissable=True,
            duration=4000,
            icon="danger",
            style={"position": "fixed", "top": 66, "right": 10, "width": 350, "z-index": 9999}
        )

        return False, dash.no_update, toast
