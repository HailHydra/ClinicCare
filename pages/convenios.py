#!/usr/bin/env python3
"""
Insurance Management Page
System for health plan control and billing
"""

import dash
from dash import dcc, html, Input, Output, State, callback, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime, date
import plotly.graph_objects as go
import plotly.express as px

from utils.db_manager import db_manager

# Page layout
def create_layout():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("🏥 Insurance Management", className="mb-4"),
                
                # Insurance KPIs
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4("15", className="text-primary mb-0"),
                                html.P("Active Insurance", className="text-muted mb-0")
                            ])
                        ], className="text-center")
                    ], md=3),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4("R$ 45.680", className="text-success mb-0"),
                                html.P("Monthly Billing", className="text-muted mb-0")
                            ])
                        ], className="text-center")
                    ], md=3),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4("R$ 12.340", className="text-warning mb-0"),
                                html.P("Pending Payment", className="text-muted mb-0")
                            ])
                        ], className="text-center")
                    ], md=3),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4("92%", className="text-info mb-0"),
                                html.P("Approval Rate", className="text-muted mb-0")
                            ])
                        ], className="text-center")
                    ], md=3)
                ], className="mb-4"),
                
                # New Insurance Form
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("➕ Register New Insurance", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Insurance Name:"),
                                dbc.Input(
                                    id="nome-convenio",
                                    placeholder="Ex: Unimed, Bradesco Health...",
                                    className="mb-3"
                                )
                            ], md=4),
                            
                            dbc.Col([
                                dbc.Label("CNPJ:"),
                                dbc.Input(
                                    id="cnpj-convenio",
                                    placeholder="00.000.000/0000-00",
                                    className="mb-3"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label("Phone:"),
                                dbc.Input(
                                    id="telefone-convenio",
                                    placeholder="(11) 0000-0000",
                                    className="mb-3"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label("Status:"),
                                dcc.Dropdown(
                                    id="status-convenio",
                                    options=[
                                        {'label': '✅ Active', 'value': 'ativo'},
                                        {'label': '⏸️ Suspended', 'value': 'suspenso'},
                                        {'label': '❌ Inactive', 'value': 'inativo'}
                                    ],
                                    value='ativo',
                                    className="mb-3"
                                )
                            ], md=2)
                        ]),
                        
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Consultation Fee:"),
                                dbc.Input(
                                    id="valor-consulta-convenio",
                                    placeholder="R$ 0,00",
                                    type="number",
                                    step=0.01,
                                    className="mb-3"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label("Payment Term (days):"),
                                dbc.Input(
                                    id="prazo-pagamento-convenio",
                                    placeholder="30",
                                    type="number",
                                    className="mb-3"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label("Administration Fee (%):"),
                                dbc.Input(
                                    id="taxa-admin-convenio",
                                    placeholder="5.0",
                                    type="number",
                                    step=0.1,
                                    className="mb-3"
                                )
                            ], md=3),
                            
                            dbc.Col([
                                dbc.Label(" "),
                                dbc.Button(
                                    "💾 Save Insurance",
                                    id="btn-salvar-convenio",
                                    color="success",
                                    className="d-block"
                                )
                            ], md=3)
                        ])
                    ])
                ], className="mb-4"),
                
                # Insurance List
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📋 Registered Insurance", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="tabela-convenios")
                    ])
                ], className="mb-4"),
                
                # Analysis Charts
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader([
                                html.H5("📊 Billing by Insurance", className="mb-0")
                            ]),
                            dbc.CardBody([
                                dcc.Graph(id="grafico-faturamento-convenios")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader([
                                html.H5("📈 Consultation Evolution", className="mb-0")
                            ]),
                            dbc.CardBody([
                                dcc.Graph(id="grafico-evolucao-consultas")
                            ])
                        ])
                    ], md=6)
                ], className="mb-4"),
                
                # Pending Report
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("⏰ Payment Pending", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="tabela-pendencias")
                    ])
                ])
            ])
        ])
    ], fluid=True)

# Callbacks
@callback(
    Output('tabela-convenios', 'children'),
    Input('tabela-convenios', 'id')
)
def load_convenios_table(trigger):
    """Loads insurance table"""
    
    # Simulated insurance data
    convenios_data = [
        {
            'id': 1,
            'nome': 'Unimed São Paulo',
            'cnpj': '12.345.678/0001-90',
            'telefone': '(11) 3456-7890',
            'valor_consulta': 120.00,
            'prazo_pagamento': 30,
            'taxa_admin': 5.0,
            'status': 'ativo'
        },
        {
            'id': 2,
            'nome': 'Bradesco Health',
            'cnpj': '98.765.432/0001-10',
            'telefone': '(11) 2345-6789',
            'valor_consulta': 110.00,
            'prazo_pagamento': 45,
            'taxa_admin': 4.5,
            'status': 'ativo'
        },
        {
            'id': 3,
            'nome': 'SulAmerica Health',
            'cnpj': '11.222.333/0001-44',
            'telefone': '(11) 1234-5678',
            'valor_consulta': 115.00,
            'prazo_pagamento': 30,
            'taxa_admin': 5.5,
            'status': 'suspenso'
        }
    ]
    
    df = pd.DataFrame(convenios_data)
    
    # Create status badges
    def create_status_badge(status):
        if status == 'ativo':
            return html.Span("✅ Active", className="badge bg-success")
        elif status == 'suspenso':
            return html.Span("⏸️ Suspended", className="badge bg-warning")
        else:
            return html.Span("❌ Inactive", className="badge bg-danger")
    
    # Create table
    table_rows = []
    for _, row in df.iterrows():
        table_row = html.Tr([
            html.Td(row['nome']),
            html.Td(row['cnpj']),
            html.Td(row['telefone']),
            html.Td(f"R$ {row['valor_consulta']:.2f}"),
            html.Td(f"{row['prazo_pagamento']} dias"),
            html.Td(f"{row['taxa_admin']:.1f}%"),
            html.Td(create_status_badge(row['status'])),
            html.Td([
                dbc.ButtonGroup([
                    dbc.Button("✏️", color="primary", size="sm", outline=True),
                    dbc.Button("🗑️", color="danger", size="sm", outline=True)
                ])
            ])
        ])
        table_rows.append(table_row)
    
    table = dbc.Table([
        html.Thead([
            html.Tr([
                html.Th("Insurance"),
                html.Th("CNPJ"),
                html.Th("Phone"),
                html.Th("Consultation Value"),
                html.Th("Payment Term"),
                html.Th("Admin Fee"),
                html.Th("Status"),
                html.Th("Actions")
            ])
        ]),
        html.Tbody(table_rows)
    ], striped=True, bordered=True, hover=True, responsive=True)
    
    return table

@callback(
    Output('grafico-faturamento-convenios', 'figure'),
    Input('grafico-faturamento-convenios', 'id')
)
def update_faturamento_chart(trigger):
    """Updates billing chart by insurance"""
    
    # Simulated data
    convenios = ['Unimed', 'Bradesco', 'SulAmerica', 'Amil', 'Porto Seguro']
    faturamento = [15680, 12340, 8950, 6780, 4230]
    
    fig = go.Figure(data=[
        go.Bar(
            x=convenios,
            y=faturamento,
            marker_color=['#1e40af', '#059669', '#d97706', '#dc2626', '#7c3aed'],
            text=[f'R$ {v:,.0f}' for v in faturamento],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title="Monthly Billing by Insurance",
        xaxis_title="Insurance",
        yaxis_title="Billing (R$)",
        height=350,
        showlegend=False
    )
    
    return fig

@callback(
    Output('grafico-evolucao-consultas', 'figure'),
    Input('grafico-evolucao-consultas', 'id')
)
def update_evolucao_chart(trigger):
    """Updates consultation evolution chart"""
    
    import numpy as np
    
    # Simulated data from the last 6 months
    meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun']
    
    fig = go.Figure()
    
    # Unimed
    fig.add_trace(go.Scatter(
        x=meses,
        y=[45, 52, 48, 61, 58, 65],
        mode='lines+markers',
        name='Unimed',
        line=dict(color='#1e40af', width=3)
    ))
    
    # Bradesco
    fig.add_trace(go.Scatter(
        x=meses,
        y=[38, 42, 45, 48, 52, 55],
        mode='lines+markers',
        name='Bradesco',
        line=dict(color='#059669', width=3)
    ))
    
    # SulAmerica
    fig.add_trace(go.Scatter(
        x=meses,
        y=[25, 28, 32, 30, 35, 38],
        mode='lines+markers',
        name='SulAmerica',
        line=dict(color='#d97706', width=3)
    ))
    
    fig.update_layout(
        title="Consultation Evolution by Insurance",
        xaxis_title="Month",
        yaxis_title="Number of Consultations",
        height=350,
        hovermode='x unified'
    )
    
    return fig

@callback(
    Output('tabela-pendencias', 'children'),
    Input('tabela-pendencias', 'id')
)
def load_pendencias_table(trigger):
    """Loads pending items table"""
    
    # Simulated pending data
    pendencias_data = [
        {
            'convenio': 'Unimed São Paulo',
            'mes_referencia': 'Mai/2025',
            'consultas': 65,
            'valor_bruto': 7800.00,
            'taxa_admin': 390.00,
            'valor_liquido': 7410.00,
            'vencimento': '15/07/2025',
            'status': 'Vencido'
        },
        {
            'convenio': 'Bradesco Health',
            'mes_referencia': 'Jun/2025',
            'consultas': 55,
            'valor_bruto': 6050.00,
            'taxa_admin': 272.25,
            'valor_liquido': 5777.75,
            'vencimento': '30/07/2025',
            'status': 'Pendente'
        }
    ]
    
    df = pd.DataFrame(pendencias_data)
    
    # Create status badges
    def create_status_badge(status):
        if status == 'Vencido':
            return html.Span("🔴 Overdue", className="badge bg-danger")
        elif status == 'Pendente':
            return html.Span("🟡 Pending", className="badge bg-warning")
        else:
            return html.Span("🟢 Paid", className="badge bg-success")
    
    # Create table
    table_rows = []
    for _, row in df.iterrows():
        table_row = html.Tr([
            html.Td(row['convenio']),
            html.Td(row['mes_referencia']),
            html.Td(row['consultas']),
            html.Td(f"R$ {row['valor_bruto']:,.2f}"),
            html.Td(f"R$ {row['taxa_admin']:,.2f}"),
            html.Td(f"R$ {row['valor_liquido']:,.2f}"),
            html.Td(row['vencimento']),
            html.Td(create_status_badge(row['status'])),
            html.Td([
                dbc.Button("📧 Bill", color="warning", size="sm", outline=True)
            ])
        ])
        table_rows.append(table_row)
    
    table = dbc.Table([
        html.Thead([
            html.Tr([
                html.Th("Insurance"),
                html.Th("Ref. Month"),
                html.Th("Consultations"),
                html.Th("Gross Value"),
                html.Th("Admin Fee"),
                html.Th("Net Value"),
                html.Th("Due Date"),
                html.Th("Status"),
                html.Th("Action")
            ])
        ]),
        html.Tbody(table_rows)
    ], striped=True, bordered=True, hover=True, responsive=True)
    
    return table
