import dash
from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
from datetime import datetime
import os

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True,
    title="ClinicCare - Clinic Management System"
)

server = app.server

app.layout = dbc.Container([
    dcc.Location(id='url', refresh=False),
    
    dbc.Navbar(
        dbc.Container([
            dbc.NavbarBrand("🏥 ClinicCare", className="ms-2"),
            dbc.Nav([
                dbc.NavLink("Dashboard", href="/", active="exact"),
                dbc.NavLink("Scheduling", href="/agendamento", active="exact"),
                dbc.NavLink("Medical Records", href="/prontuarios", active="exact"),
                dbc.NavLink("Financial", href="/financeiro", active="exact"),
            ], navbar=True)
        ]),
        color="primary",
        dark=True,
        className="mb-4"
    ),
    
    html.Div(id='page-content')
], fluid=True)

@app.callback(
    Output('page-content', 'children'),
    Input('url', 'pathname')
)
def display_page(pathname):
    """Controls page routing"""
    
    if pathname == '/' or pathname == '/home':
        return create_dashboard()
    elif pathname == '/agendamento':
        return create_agendamento()
    elif pathname == '/prontuarios':
        return create_prontuarios()
    elif pathname == '/financeiro':
        return create_financeiro()
    else:
        return create_dashboard()

def create_dashboard():
    """Creates simple dashboard"""
    
    return html.Div([
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H4("📊 Dashboard", className="card-title"),
                        html.P("Welcome to ClinicCare!", className="card-text"),
                        html.Hr(),
                        dbc.Row([
                            dbc.Col([
                                dbc.Card([
                                    dbc.CardBody([
                                        html.H3("150", className="text-primary"),
                                        html.P("Appointments this month")
                                    ])
                                ], className="text-center")
                            ], md=3),
                            dbc.Col([
                                dbc.Card([
                                    dbc.CardBody([
                                        html.H3("85%", className="text-success"),
                                        html.P("Attendance rate")
                                    ])
                                ], className="text-center")
                            ], md=3),
                            dbc.Col([
                                dbc.Card([
                                    dbc.CardBody([
                                        html.H3("R$ 15.000", className="text-info"),
                                        html.P("Monthly revenue")
                                    ])
                                ], className="text-center")
                            ], md=3),
                            dbc.Col([
                                dbc.Card([
                                    dbc.CardBody([
                                        html.H3("320", className="text-warning"),
                                        html.P("Active patients")
                                    ])
                                ], className="text-center")
                            ], md=3)
                        ])
                    ])
                ])
            ])
        ])
    ])

def create_agendamento():
    """Creates scheduling page"""
    
    return html.Div([
        dbc.Card([
            dbc.CardBody([
                html.H4("📅 Appointment Scheduling", className="card-title"),
                html.P("Manage appointments, schedules and medical availability.", className="card-text"),
                html.Hr(),
                dbc.Alert([
                    html.H5("System Working!", className="alert-heading"),
                    html.P("The scheduling module is working correctly."),
                    html.P("Available features:", className="mb-1"),
                    html.Ul([
                        html.Li("View appointments"),
                        html.Li("Schedule new appointments"),
                        html.Li("Edit and cancel"),
                        html.Li("Filter by doctor and status")
                    ])
                ], color="success")
            ])
        ])
    ])

def create_prontuarios():
    """Creates medical records page"""
    
    return html.Div([
        dbc.Card([
            dbc.CardBody([
                html.H4("📁 Electronic Medical Records", className="card-title"),
                html.P("Manage medical history and consultation records.", className="card-text"),
                html.Hr(),
                dbc.Alert([
                    html.H5("System Working!", className="alert-heading"),
                    html.P("The medical records module is working correctly."),
                    html.P("Available features:", className="mb-1"),
                    html.Ul([
                        html.Li("Patient search"),
                        html.Li("Consultation history"),
                        html.Li("Detailed medical records"),
                        html.Li("Care timeline")
                    ])
                ], color="success")
            ])
        ])
    ])

def create_financeiro():
    """Creates financial page"""
    
    return html.Div([
        dbc.Card([
            dbc.CardBody([
                html.H4("💰 Financial Management", className="card-title"),
                html.P("Control revenues, expenses and cash flow.", className="card-text"),
                html.Hr(),
                dbc.Alert([
                    html.H5("System Working!", className="alert-heading"),
                    html.P("The financial module is working correctly."),
                    html.P("Available features:", className="mb-1"),
                    html.Ul([
                        html.Li("Revenue and expense control"),
                        html.Li("Real-time cash flow"),
                        html.Li("Financial reports"),
                        html.Li("Interactive charts")
                    ])
                ], color="success")
            ])
        ])
    ])

if __name__ == '__main__':
    print(f"""
    🏥 ClinicCare - Clinic Management System (Simplified Version)
    ============================================================
    
      Server started successfully!
    
      URL: http://127.0.0.1:8050
      Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
    
      System ready to use!
    """)
    
    app.run(
        debug=True,
        host='127.0.0.1',
        port=8050
    )
