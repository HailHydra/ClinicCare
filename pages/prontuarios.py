import dash
from dash import html, dcc, callback, Input, Output, State, ALL
import dash_bootstrap_components as dbc
from datetime import datetime
import pandas as pd
from utils.db_manager import db_manager
from components.navbar import create_page_header, create_alert

def create_layout():
    """Creates the electronic medical records page layout"""
    
    return html.Div([
        # Page header
        create_page_header(
            title="Electronic Medical Records",
            subtitle="Manage medical history and consultation records",
            actions=[
                dbc.Button([
                    html.I(className="fas fa-plus me-1"),
                    "New Medical Record"
                ], color="primary", id="btn-novo-prontuario"),
                dbc.Button([
                    html.I(className="fas fa-search me-1"),
                    "Search Patient"
                ], color="outline-primary", id="btn-buscar-paciente")
            ]
        ),
        
        # Alerts
        html.Div(id="prontuarios-alerts"),
        
        # Search bar and filters
        dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        dbc.InputGroup([
                            dbc.Input(
                                id="input-busca-paciente",
                                placeholder="Type patient name or CPF...",
                                type="text"
                            ),
                            dbc.Button([
                                html.I(className="fas fa-search")
                            ], color="outline-primary", id="btn-executar-busca")
                        ])
                    ], md=8),
                    dbc.Col([
                        dcc.Dropdown(
                            id="dropdown-filtro-medico",
                            placeholder="Filter by doctor",
                            clearable=True
                        )
                    ], md=4)
                ])
            ])
        ], className="mb-4"),
        
        # Main content
        dbc.Row([
            # Patients list
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("👥 Patients", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="lista-pacientes")
                    ])
                ])
            ], md=4),
            
            # Medical record details
            dbc.Col([
                html.Div(id="detalhes-prontuario")
            ], md=8)
        ]),
        
        # Modal for new medical record
        dbc.Modal([
            dbc.ModalHeader([
                dbc.ModalTitle("New Medical Record Entry")
            ]),
            dbc.ModalBody([
                html.Div(id="modal-novo-prontuario-content")
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancel", color="secondary", id="btn-cancelar-prontuario"),
                dbc.Button("Save", color="primary", id="btn-salvar-prontuario")
            ])
        ], id="modal-novo-prontuario", size="xl"),
        
        # Store for data
        dcc.Store(id='store-paciente-selecionado'),
        dcc.Store(id='store-consulta-selecionada')
    ])

@callback(
    Output('dropdown-filtro-medico', 'options'),
    Input('btn-buscar-paciente', 'n_clicks')
)
def update_medicos_options(n_clicks):
    """Updates doctor options for filter"""
    
    try:
        medicos = db_manager.get_medicos()
        options = [{'label': medico['nome'], 'value': medico['id']} 
                  for _, medico in medicos.iterrows()]
        return options
    except:
        return []

@callback(
    Output('lista-pacientes', 'children'),
    [Input('btn-executar-busca', 'n_clicks'),
     Input('input-busca-paciente', 'n_submit')],
    [State('input-busca-paciente', 'value'),
     State('dropdown-filtro-medico', 'value')]
)
def update_lista_pacientes(n_clicks, n_submit, busca, medico_id):
    """Updates patients list"""
    
    try:
        # Search patients
        if busca:
            query = '''
                SELECT DISTINCT p.* FROM pacientes p
                WHERE p.ativo = 1 AND (
                    p.nome LIKE ? OR p.cpf LIKE ?
                )
                ORDER BY p.nome
            '''
            pacientes = db_manager.execute_query(query, (f'%{busca}%', f'%{busca}%'))
        else:
            pacientes = db_manager.get_pacientes()
        
        if pacientes.empty:
            return create_empty_state_pacientes()
        
        # Create patients list
        items = []
        for _, paciente in pacientes.iterrows():
            # Count patient consultations
            consultas_count = db_manager.execute_query('''
                SELECT COUNT(*) as total FROM consultas WHERE paciente_id = ?
            ''', (paciente['id'],))
            
            total_consultas = consultas_count.iloc[0]['total']
            
            item = dbc.ListGroupItem([
                dbc.Row([
                    dbc.Col([
                        html.H6(paciente['nome'], className="mb-1"),
                        html.P([
                            html.Small([
                                html.I(className="fas fa-id-card me-1"),
                                paciente['cpf']
                            ], className="text-muted")
                        ], className="mb-1"),
                        html.P([
                            html.Small([
                                html.I(className="fas fa-calendar me-1"),
                                f"{total_consultas} consultation(s)"
                            ], className="text-muted")
                        ], className="mb-0")
                    ], width=True),
                    dbc.Col([
                        dbc.Button([
                            html.I(className="fas fa-eye")
                        ], color="outline-primary", size="sm",
                        id={'type': 'btn-ver-prontuario', 'index': paciente['id']})
                    ], width="auto")
                ])
            ], action=True, id={'type': 'item-paciente', 'index': paciente['id']})
            
            items.append(item)
        
        return dbc.ListGroup(items)
        
    except Exception as e:
        return dbc.Alert(f"Error loading patients: {str(e)}", color="danger")

def create_empty_state_pacientes():
    """Creates empty state for patients list"""
    
    return html.Div([
        html.I(className="fas fa-users fa-2x text-muted mb-2"),
        html.P("No patients found", className="text-muted"),
        html.P("Use search to find patients", className="text-muted small")
    ], className="text-center p-4")

@callback(
    [Output('detalhes-prontuario', 'children'),
     Output('store-paciente-selecionado', 'data')],
    Input({'type': 'btn-ver-prontuario', 'index': ALL}, 'n_clicks'),
    prevent_initial_call=True
)
def show_detalhes_prontuario(n_clicks_list):
    """Shows patient medical record details"""
    
    ctx = dash.callback_context
    if not ctx.triggered or not any(n_clicks_list):
        return "", None
    
    # Identify which button was clicked
    button_id = ctx.triggered[0]['prop_id']
    paciente_id = eval(button_id.split('.')[0])['index']
    
    try:
        # Search patient data
        paciente = db_manager.execute_query(
            'SELECT * FROM pacientes WHERE id = ?', (paciente_id,)
        ).iloc[0]
        
        # Search patient consultations
        consultas = db_manager.execute_query('''
            SELECT c.*, m.nome as medico_nome, m.especialidade,
                   pr.anamnese, pr.exame_fisico, pr.diagnostico, pr.prescricao
            FROM consultas c
            JOIN medicos m ON c.medico_id = m.id
            LEFT JOIN prontuarios pr ON c.id = pr.consulta_id
            WHERE c.paciente_id = ?
            ORDER BY c.data_consulta DESC
        ''', (paciente_id,))
        
        # Create details layout
        content = [
            # Patient information
            dbc.Card([
                dbc.CardHeader([
                    html.H5([
                        html.I(className="fas fa-user me-2"),
                        "Patient Information"
                    ], className="mb-0")
                ]),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.P([html.Strong("Nome: "), paciente['nome']]),
                            html.P([html.Strong("CPF: "), paciente['cpf']]),
                            html.P([html.Strong("Birth Date: "), 
                                   paciente['data_nascimento'] or "Not informed"])
                        ], md=6),
                        dbc.Col([
                            html.P([html.Strong("Phone: "), 
                                   paciente['telefone'] or "Not informed"]),
                            html.P([html.Strong("Email: "), 
                                   paciente['email'] or "Not informed"]),
                            html.P([html.Strong("Insurance: "), 
                                   paciente['convenio'] or "Private"])
                        ], md=6)
                    ])
                ])
            ], className="mb-4"),
            
            # Consultation history
            dbc.Card([
                dbc.CardHeader([
                    dbc.Row([
                        dbc.Col([
                            html.H5([
                                html.I(className="fas fa-history me-2"),
                                "Consultation History"
                            ], className="mb-0")
                        ], width=True),
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-plus me-1"),
                                "New Entry"
                            ], color="primary", size="sm", 
                            id="btn-novo-registro-prontuario")
                        ], width="auto")
                    ])
                ]),
                dbc.CardBody([
                    create_historico_consultas(consultas)
                ])
            ])
        ]
        
        return content, paciente_id
        
    except Exception as e:
        return dbc.Alert(f"Error loading medical record: {str(e)}", color="danger"), None

def create_historico_consultas(consultas):
    """Creates patient consultation history"""
    
    if consultas.empty:
        return html.Div([
            html.I(className="fas fa-calendar-times fa-2x text-muted mb-2"),
            html.P("No consultations recorded", className="text-muted"),
            html.P("Click 'New Entry' to add", className="text-muted small")
        ], className="text-center p-4")
    
    # Create consultation timeline
    timeline_items = []
    
    for _, consulta in consultas.iterrows():
        data_consulta = pd.to_datetime(consulta['data_consulta'])
        
        # Consultation status
        status_colors = {
            'agendado': 'info',
            'confirmado': 'warning',
            'concluido': 'success',
            'cancelado': 'danger'
        }
        
        status_color = status_colors.get(consulta['status'], 'secondary')
        
        # Medical record content
        prontuario_content = []
        if consulta['anamnese']:
            prontuario_content.append(
                html.Div([
                    html.Strong("Anamnesis: "),
                    html.P(consulta['anamnese'], className="mt-1")
                ])
            )
        
        if consulta['exame_fisico']:
            prontuario_content.append(
                html.Div([
                    html.Strong("Physical Exam: "),
                    html.P(consulta['exame_fisico'], className="mt-1")
                ])
            )
        
        if consulta['diagnostico']:
            prontuario_content.append(
                html.Div([
                    html.Strong("Diagnosis: "),
                    html.P(consulta['diagnostico'], className="mt-1")
                ])
            )
        
        if consulta['prescricao']:
            prontuario_content.append(
                html.Div([
                    html.Strong("Prescription: "),
                    html.P(consulta['prescricao'], className="mt-1")
                ])
            )
        
        # Timeline item
        timeline_item = dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.H6([
                            data_consulta.strftime('%d/%m/%Y %H:%M'),
                            dbc.Badge(consulta['status'].title(), 
                                    color=status_color, pill=True, className="ms-2")
                        ]),
                        html.P([
                            html.I(className="fas fa-user-md me-1"),
                            f"{consulta['medico_nome']} - {consulta['especialidade']}"
                        ], className="text-muted mb-2"),
                        
                        # Consultation notes
                        html.Div([
                            html.Strong("Notes: "),
                            html.P(consulta['observacoes'] or "No notes recorded")
                        ]) if consulta['observacoes'] else None,
                        
                        # Medical record content
                        html.Div(prontuario_content) if prontuario_content else html.Div([
                            html.P("Medical record not filled", className="text-muted fst-italic")
                        ])
                    ], width=True),
                    dbc.Col([
                        dbc.ButtonGroup([
                            dbc.Button([
                                html.I(className="fas fa-edit")
                            ], color="outline-primary", size="sm",
                            id={'type': 'btn-editar-prontuario', 'index': consulta['id']}),
                            dbc.Button([
                                html.I(className="fas fa-print")
                            ], color="outline-secondary", size="sm",
                            id={'type': 'btn-imprimir-prontuario', 'index': consulta['id']})
                        ], size="sm")
                    ], width="auto")
                ])
            ])
        ], className="mb-3 border-start border-primary border-3")
        
        timeline_items.append(timeline_item)
    
    return html.Div(timeline_items)

@callback(
    [Output('modal-novo-prontuario', 'is_open'),
     Output('modal-novo-prontuario-content', 'children')],
    [Input('btn-novo-registro-prontuario', 'n_clicks'),
     Input('btn-cancelar-prontuario', 'n_clicks')],
    [State('modal-novo-prontuario', 'is_open'),
     State('store-paciente-selecionado', 'data')]
)
def toggle_modal_novo_prontuario(n1, n2, is_open, paciente_id):
    """Controls new medical record modal"""
    
    ctx = dash.callback_context
    if not ctx.triggered:
        return False, ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'btn-novo-registro-prontuario' and paciente_id:
        return True, create_form_novo_prontuario(paciente_id)
    elif button_id == 'btn-cancelar-prontuario':
        return False, ""
    
    return is_open, ""

def create_form_novo_prontuario(paciente_id):
    """Creates form for new medical record entry"""
    
    try:
        # Search patient consultations without medical record
        consultas = db_manager.execute_query('''
            SELECT c.id, c.data_consulta, m.nome as medico_nome, m.especialidade
            FROM consultas c
            JOIN medicos m ON c.medico_id = m.id
            LEFT JOIN prontuarios pr ON c.id = pr.consulta_id
            WHERE c.paciente_id = ? AND pr.id IS NULL AND c.status = 'concluido'
            ORDER BY c.data_consulta DESC
        ''', (paciente_id,))
        
        if consultas.empty:
            return dbc.Alert(
                "No completed consultations without medical record for this patient.",
                color="info"
            )
        
        consultas_options = []
        for _, consulta in consultas.iterrows():
            data_consulta = pd.to_datetime(consulta['data_consulta'])
            label = f"{data_consulta.strftime('%d/%m/%Y %H:%M')} - {consulta['medico_nome']}"
            consultas_options.append({'label': label, 'value': consulta['id']})
        
        return dbc.Form([
            dbc.Row([
                dbc.Col([
                    dbc.Label("Consultation:"),
                    dcc.Dropdown(
                        id='dropdown-consulta-prontuario',
                        options=consultas_options,
                        placeholder="Select consultation"
                    )
                ])
            ], className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Anamnesis:"),
                    dbc.Textarea(
                        id='textarea-anamnese',
                        placeholder="Current illness history, symptoms, complaints...",
                        rows=4
                    )
                ])
            ], className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Physical Exam:"),
                    dbc.Textarea(
                        id='textarea-exame-fisico',
                        placeholder="Physical exam findings...",
                        rows=4
                    )
                ])
            ], className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Diagnosis:"),
                    dbc.Textarea(
                        id='textarea-diagnostico',
                        placeholder="Clinical diagnosis...",
                        rows=3
                    )
                ])
            ], className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Prescription:"),
                    dbc.Textarea(
                        id='textarea-prescricao',
                        placeholder="Medications, instructions, follow-up...",
                        rows=4
                    )
                ])
            ])
        ])
        
    except Exception as e:
        return dbc.Alert(f"Error loading form: {str(e)}", color="danger")

@callback(
    Output('prontuarios-alerts', 'children'),
    Input('btn-salvar-prontuario', 'n_clicks'),
    [State('dropdown-consulta-prontuario', 'value'),
     State('textarea-anamnese', 'value'),
     State('textarea-exame-fisico', 'value'),
     State('textarea-diagnostico', 'value'),
     State('textarea-prescricao', 'value'),
     State('store-paciente-selecionado', 'data')]
)
def salvar_prontuario(n_clicks, consulta_id, anamnese, exame_fisico, diagnostico, prescricao, paciente_id):
    """Saves new medical record entry"""
    
    if not n_clicks or not consulta_id:
        return ""
    
    try:
        # Insert medical record
        query = '''
            INSERT INTO prontuarios (paciente_id, consulta_id, anamnese, exame_fisico, diagnostico, prescricao)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        
        db_manager.execute_insert(query, (
            paciente_id, consulta_id, anamnese or "", 
            exame_fisico or "", diagnostico or "", prescricao or ""
        ))
        
        return create_alert("Medical record saved successfully!", "success")
        
    except Exception as e:
        return create_alert(f"Error saving medical record: {str(e)}", "danger")
