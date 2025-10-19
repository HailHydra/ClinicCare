import dash
from dash import html, dcc, Input, Output, State, callback
import dash_bootstrap_components as dbc
from datetime import datetime
import os
# --- UPDATED IMPORTS to match the new comprehensive config.py structure ---
from config import SERVER_CONFIG, APP_CONFIG, UI_CONFIG, DATABASE_CONFIG 
# Note: DATABASE_CONFIG replaces the old DB_CONFIG
# --------------------------------------------------------------------------

# --- Component Imports ---
from components.sidebar import create_sidebar, create_mobile_navbar
from components.navbar import create_navbar

# --- Database Utility Import (Required for sample data) ---
# NOTE: The database initialization logic has been removed from here. 
# Pages now handle their own specific utility imports (like db_inventory).

# --- Page Imports ---
# NOTE: Ensure all pages used in the display_page callback are imported here.
try:
    from pages import home, agendamento, pacientes, medicos, prontuarios, prescricoes, financeiro, convenios, comunicacao, relatorios, inventory_manager
    print("✅ All pages imported successfully!")
except ImportError as e:
    print(f"❌ Error importing pages: {e}")
    # Fallback structure for debugging missing pages (keeping existing structure for safety)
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
        
    try:
        from pages import pacientes
        print("✅ Patients imported")
    except Exception as e:
        print(f"❌ Error in patients: {e}")
        
    try:
        from pages import medicos
        print("✅ Doctors imported")
    except Exception as e:
        print(f"❌ Error in doctors: {e}")

    try:
        from pages import convenios
        print("✅ Insurances imported")
    except Exception as e:
        print(f"❌ Error in insurances: {e}")

    try:
        from pages import prescricoes
        print("✅ Prescriptions imported")
    except Exception as e:
        print(f"❌ Error in prescriptions: {e}")

    try:
        from pages import inventory_manager # Explicitly adding the import here for redundancy
        print("✅ Inventory Manager imported")
    except Exception as e:
        print(f"❌ Error in inventory_manager: {e}")


# --- Initialize Dash App ---
app = dash.Dash(
    __name__,
    use_pages=False,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"property": "og:title", "content": APP_CONFIG['name']},
        {"property": "og:description", "content": APP_CONFIG['description']},
    ],
    title=APP_CONFIG['name']
)

# Configuration for server
server = app.server
app.config.suppress_callback_exceptions = True # Important for manual routing

# --- Main Layout ---
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    
    # Navbar mobile
    create_mobile_navbar(), 
    
    dbc.Row([
        # Sidebar
        dbc.Col([
            create_sidebar()
        ], 
        width=12,
        md=UI_CONFIG['sidebar_width'], # Use UI_CONFIG for width
        xl=UI_CONFIG['sidebar_width'],
        className='p-0 m-0 sidebar-container d-none d-md-block',
        id='sidebar-col'), # Hidden on mobile by default
        
        # Main Content
        dbc.Col([
            dbc.Row(id='navbar-row', children=[create_navbar()], className="p-0 m-0"),
            html.Div(id='page-content', className="p-4")
        ], 
        width=12,
        md=UI_CONFIG['content_width'], # Use UI_CONFIG for width
        xl=UI_CONFIG['content_width'],
        className='p-0 m-0 content-container',
        id='content-col')
    ], className="g-0")
])


# --- Callbacks ---

# Toggle Sidebar on Mobile
@callback(
    Output('sidebar-col', 'className'),
    Input('sidebar-toggle', 'n_clicks'),
    State('sidebar-col', 'className'),
    prevent_initial_call=True
)
def toggle_sidebar(n_clicks, current_class):
    if 'd-none' in current_class:
        return current_class.replace('d-none d-md-block', 'd-md-block')
    return current_class.replace('d-md-block', 'd-none d-md-block')

# Router Callback
@callback(
    [Output('page-content', 'children'),
     Output('page-title', 'children')],
    [Input('url', 'pathname')]
)
def display_page(pathname):
    if pathname == '/':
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
    elif pathname == '/inventory_manager':
        return inventory_manager.create_layout(), "Inventory"
    else:
        # 404 Page Not Found
        return html.Div([
            html.H1("404: Not Found", className="text-danger"),
            html.P(f"The pathname {pathname} was not recognized..."),
            dbc.Button("Go Home", href="/", color="primary")
        ], className="text-center mt-5"), "Not Found"


# Executar aplicação
if __name__ == '__main__':
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    # Extract server configuration
    debug_mode = SERVER_CONFIG['debug']
    port = SERVER_CONFIG['port']
    host = SERVER_CONFIG['host']
    
    print(f"""
    🏥 {APP_CONFIG['name']}
    ========================================
    
     Server started successfully!
    
     URL: http://{host}:{port}
     Debug: {'Enabled' if debug_mode else 'Disabled'}
     Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
    
     System ready to use!
    """)
    
    app.run(
        debug=debug_mode,
        host=host,
        port=port
    )
