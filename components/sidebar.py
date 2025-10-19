import dash
from dash import html, dcc
import dash_bootstrap_components as dbc

def create_sidebar():
    """Creates the system's navigation sidebar"""
    
    sidebar = dbc.Nav(
        [
            # Sidebar header
            html.Div([
               html.Img(
                    src="assets/PT.png",
                    style={'height': '100px', 'width': 'auto', 'margin-right': '10px'}
                ),
                html.Hr(style={'border-color': 'rgba(255,255,255,0.2)'})
            ]),
            
            # Navigation links
            dbc.NavLink([
                html.I(className="fas fa-home me-2"),
                "Overview"
            ], href="/", active="exact", className="nav-link"),
            
            dbc.NavLink([
                html.I(className="fas fa-calendar-alt me-2"),
                "Scheduling"
            ], href="/agendamento", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-users me-2"),
                "Patients"
            ], href="/pacientes", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-user-md me-2"),
                "Doctors"
            ], href="/medicos", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-folder-open me-2"),
                "Medical Records"
            ], href="/prontuarios", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-prescription-bottle-alt me-2"),
                "Prescriptions"
            ], href="/prescricoes", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-dollar-sign me-2"),
                "Financial"
            ], href="/financeiro", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-handshake me-2"),
                "Insurance"
            ], href="/convenios", active="exact", className="nav-link"),
            
            dbc.NavLink([
                html.I(className="fas fa-handshake me-2"),
                "Inventory"
            ], href="/inventory_manager", active="exact", className="nav-link"),

            dbc.NavLink([
                html.I(className="fas fa-comments me-2"),
                "Communication"
            ], href="/comunicacao", active="exact", className="nav-link"),
            
            dbc.NavLink([
                html.I(className="fas fa-chart-bar me-2"),
                "Reports"
            ], href="/relatorios", active="exact", className="nav-link"),
            
            # Separator
            html.Hr(style={'border-color': 'rgba(255,255,255,0.2)', 'margin': '20px 10px'}),
            
            # Secondary links
            dbc.NavLink([
                html.I(className="fas fa-users me-2"),
                "Patients"
            ], href="/pacientes", active="exact", className="nav-link"),
            
            dbc.NavLink([
                html.I(className="fas fa-user-md me-2"),
                "Doctors"
            ], href="/medicos", active="exact", className="nav-link"),
            
            dbc.NavLink([
                html.I(className="fas fa-cog me-2"),
                "Settings"
            ], href="/configuracoes", active="exact", className="nav-link"),
        ],
        vertical=True,
        pills=True,
        className="sidebar"
    )
    
    return sidebar

def create_mobile_navbar():
    """Creates navbar for mobile devices"""
    
    navbar = dbc.Navbar(
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        html.I(className="fas fa-bars"),
                        id="sidebar-toggle",
                        color="primary",
                        outline=True,
                        size="sm"
                    )
                ], width="auto"),
                dbc.Col([
                    dbc.NavbarBrand("🏥 ClinicCare", className="ms-2")
                ], width=True),
            ], align="center", className="g-0"),
        ], fluid=True),
        color="light",
        className="d-md-none shadow-sm"
    )
    
    return navbar
