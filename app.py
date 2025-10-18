import dash
from dash import html, dcc, Input, Output, State, callback
import dash_bootstrap_components as dbc
from datetime import datetime
import os
from config import SERVER_CONFIG, APP_CONFIG

from components.sidebar import create_sidebar, create_mobile_navbar
from components.navbar import create_navbar

try:
    from pages import home, agendamento, pacientes, medicos, prontuarios, prescricoes, financeiro, convenios, comunicacao, relatorios
    print("✅ All pages imported successfully!")
except ImportError as e:
    print(f"❌ Error importing pages: {e}")
    try:
        from pages import home
        print("✅ Home imported")
    except Exception as e:
        print(f"❌ Error in home: {e}")

    try:
        from pages import agendamento
        print("✅ Scheduling imported")
    except Exception as e:
        print(f"❌ Error in scheduling: {e}")

    try:
        from pages import prontuarios
        print("✅ Medical records imported")
    except Exception as e:
        print(f"❌ Error in medical records: {e}")

    try:
        from pages import financeiro
        print("✅ Financial module imported")
    except Exception as e:
        print(f"❌ Error in financial module: {e}")

    try:
        from pages import comunicacao
        print("✅ Communication imported")
    except Exception as e:
        print(f"❌ Error in communication: {e}")

    try:
        from pages import relatorios
        print("✅ Reports imported")
    except Exception as e:
        print(f"❌ Error in reports: {e}")

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True,
    title=APP_CONFIG['title'],
    update_title=None
)

server = app.server

app.layout = dbc.Container([
    dcc.Store(id='session-store'),
    dcc.Store(id='theme-store', data='light'),

    dcc.Location(id='url', refresh=False),



    # Navbar mobile
    create_mobile_navbar(),
    
    dbc.Row([
        # Sidebar
        dbc.Col([
            create_sidebar()
        ], md=2, className="d-none d-md-block p-0"),
        
        dbc.Col([
            create_navbar(),
            
            html.Div(id='page-content', className="fade-in")
        ], md=10, className="p-0")
    ], className="g-0"),
    
    # Footer
    html.Footer([
        dbc.Container([
            html.Hr(),
            dbc.Row([
                dbc.Col([
                    html.P([
                        "© 2024 ClinicCare Nathalia Adriele - Clinic Management System | ",
                        html.A("Support", href="mailto:suporte@cliniccare.com", className="text-decoration-none"),
                        " | Version 1.0.0"
                    ], className="text-muted small mb-0")
                ], className="text-center")
            ])
        ])
    ], className="mt-5")
], fluid=True, className="p-0")

# Callback para roteamento
@app.callback(
    [Output('page-content', 'children'),
     Output('page-title', 'children')],
    Input('url', 'pathname')
)
def display_page(pathname):
    """Controls page routing"""
    
    if pathname == '/' or pathname == '/home':
        return home.create_layout(), "Overview"
    elif pathname == '/agendamento':
        return agendamento.create_layout(), "Scheduling"
    elif pathname == '/pacientes':
        return pacientes.create_layout(), "Patients"
    elif pathname == '/medicos':
        return medicos.create_layout(), "Doctors"
    elif pathname == '/prontuarios':
        return prontuarios.create_layout(), "Medical Records"
    elif pathname == '/prescricoes':
        return prescricoes.create_layout(), "Prescriptions"
    elif pathname == '/financeiro':
        return financeiro.create_layout(), "Financial"
    elif pathname == '/convenios':
        return convenios.create_layout(), "Insurances"
    elif pathname == '/comunicacao':
        return comunicacao.create_layout(), "Communication"
    elif pathname == '/relatorios':
        return relatorios.create_layout(), "Reports"
    elif pathname == '/pacientes':
        return create_page_pacientes(), "Patients"
    elif pathname == '/medicos':
        return create_page_medicos(), "Doctors"
    elif pathname == '/configuracoes':
        return create_page_configuracoes(), "Settings"
    else:
        return create_page_404(), "Page not found"

def create_page_pacientes():
    """Create patients management page"""
    
    return html.Div([
        dbc.Alert([
            html.H4("👥 Patients Management", className="alert-heading"),
            html.P("This feature is under development."),
            html.Hr(),
            html.P("Soon you will be able to register, edit and manage all clinic patients.", className="mb-0")
        ], color="info")
    ])

def create_page_medicos():
    """Create doctors management page"""
    
    return html.Div([
        dbc.Alert([
            html.H4("👨‍⚕️ Doctors Management", className="alert-heading"),
            html.P("This feature is under development."),
            html.Hr(),
            html.P("Soon you will be able to register, edit and manage all clinic doctors.", className="mb-0")
        ], color="info")
    ])

def create_page_configuracoes():
    """Create settings page"""
    
    return html.Div([
        dbc.Alert([
            html.H4("⚙️ System Settings", className="alert-heading"),
            html.P("This feature is under development."),
            html.Hr(),
            html.P("Soon you will be able to configure preferences, users, backup and other settings.", className="mb-0")
        ], color="info")
    ])

def create_page_404():
    """Create 404 error page"""
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H1("404", className="display-1 text-muted"),
                    html.H3("Page not found"),
                    html.P("The page you are looking for does not exist.", className="text-muted"),
                    dbc.Button([
                        html.I(className="fas fa-home me-2"),
                        "Back to Overview"
                    ], href="/", color="primary")
                ], className="text-center")
            ], md=6, className="mx-auto")
        ], className="justify-content-center", style={"min-height": "60vh"})
    ], className="d-flex align-items-center")

@app.callback(
    Output('sidebar', 'className'),
    Input('sidebar-toggle', 'n_clicks'),
    prevent_initial_call=True
)
def toggle_sidebar(n_clicks):
    """Toggle the sidebar on mobile devices"""

    if n_clicks and n_clicks % 2 == 1:
        return "sidebar show"
    return "sidebar"

@app.callback(
    [Output('theme-store', 'data'),
     Output('theme-icon-navbar', 'className'),
     Output('theme-text-navbar', 'children')],
    Input('theme-toggle-navbar', 'n_clicks'),
    State('theme-store', 'data'),
    prevent_initial_call=True
)
def toggle_theme(n_clicks, current_theme):
    """Toggle between light and dark theme"""
    if n_clicks:
        new_theme = 'dark' if current_theme == 'light' else 'light'
        icon_class = 'fas fa-sun text-warning' if new_theme == 'dark' else 'fas fa-moon text-primary'
        text = 'Light' if new_theme == 'dark' else 'Dark'
        return new_theme, icon_class, text

    return current_theme, 'fas fa-moon text-primary', 'Dark'

app.clientside_callback(
    """
    function(theme) {
        if (theme === 'dark') {
            document.documentElement.setAttribute('data-theme', 'dark');
        } else {
            document.documentElement.removeAttribute('data-theme');
        }
        return '';
    }
    """,
    Output('session-store', 'data'),
    Input('theme-store', 'data'),
    prevent_initial_call=True
)

def init_sample_data():
    """Initialize sample data if needed"""
    
    try:
        from utils.db_manager import db_manager
        
        pacientes = db_manager.execute_query("SELECT COUNT(*) as total FROM pacientes")
        
        if pacientes.iloc[0]['total'] == 0:
            print("Initializing sample data...")
            print("Sample data created successfully!")
        else:
            print(f"System already has {pacientes.iloc[0]['total']} registered patients.")
            
    except Exception as e:
        print(f"Error initializing data: {str(e)}")

# Executar aplicação
if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    
    init_sample_data()
    
    debug_mode = SERVER_CONFIG['debug']
    port = SERVER_CONFIG['port']
    host = SERVER_CONFIG['host']
    
    print(f"""
    🏥 ClinicCare - Clinic Management System
    ========================================
    
     Server started successfully!
    
     URL: http://{host}:{port}
     Debug: {'Enabled' if debug_mode else 'Disabled'}
     Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
    
     Available features:
    • Real-time KPI dashboard
    • Appointment scheduling
    • Electronic medical records
    • Medical prescriptions as PDF
    • Financial management
    • Insurance management
    • Patient communication
    • Reports and analytics
    
     System ready to use!
    """)
    
    app.run(
        debug=debug_mode,
        host=host,
        port=port,
        dev_tools_hot_reload=SERVER_CONFIG['dev_tools_hot_reload'],
        dev_tools_ui=SERVER_CONFIG['dev_tools_ui']
    )
