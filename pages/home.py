import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd
from utils.db_manager import db_manager
from components.navbar import create_page_header, create_stats_cards

def create_layout():
    """Create the home page / dashboard layout"""
    
    return html.Div([
        # Page header
        create_page_header(
            title="Overview",
            subtitle="System overview - Welcome to ClinicCare"
        ),
        
        # Cards de KPIs
        html.Div(id="kpi-cards"),
        
        # Gráficos principais
        dbc.Row([
            # Gráfico de consultas por período
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📅 Appointments by Period", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="grafico-consultas-periodo")
                    ])
                ])
            ], md=8),
            
            # Distribuição por especialidade
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("👨‍⚕️ By Specialty", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="grafico-especialidades")
                    ])
                ])
            ], md=4)
        ], className="mb-4"),
        
        dbc.Row([
            # Status das consultas
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📊 Appointment Status", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="grafico-status-consultas")
                    ])
                ])
            ], md=6),
            
            # Receita mensal
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("💰 Monthly Revenue", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="grafico-receita-mensal")
                    ])
                ])
            ], md=6)
        ], className="mb-4"),
        
        # Tabela de próximas consultas
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("⏰ Upcoming Appointments", className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id="proximas-consultas")
                    ])
                ])
            ])
        ], className="mb-4"),

        # Gráficos Avançados
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("🔥 Scheduling Heatmap by Day/Time", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="heatmap-agendamentos")
                    ])
                ])
            ], md=8),

            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("⏱️ Peak Hours", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="grafico-horarios-pico")
                    ])
                ])
            ], md=4)
        ], className="mb-4"),

        # Timeline de Atendimentos
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📈 Appointments Timeline (Last 30 days)", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(id="timeline-atendimentos")
                    ])
                ])
            ])
        ]),
        
        # Interval para atualização automática
        dcc.Interval(
            id='interval-dashboard',
            interval=30*1000,  # Updates every 30 seconds
            n_intervals=0
        )
    ])

@callback(
    Output('kpi-cards', 'children'),
    Input('interval-dashboard', 'n_intervals')
)
def update_kpi_cards(n):
    """Update the KPI cards"""
    
    try:
        kpis = db_manager.get_kpis_dashboard()
        
        stats = [
            {
                'value': f"{kpis['consultas_mes']:,}",
                'label': 'Appointments this month',
                'icon': 'fa-calendar-check'
            },
            {
                'value': f"{kpis['taxa_comparecimento']:.1f}%",
                'label': 'Attendance rate',
                'icon': 'fa-user-check'
            },
            {
                'value': f"R$ {kpis['receita_mes']:,.2f}",
                'label': 'Revenue this month',
                'icon': 'fa-dollar-sign'
            },
            {
                'value': f"{kpis['pacientes_ativos']:,}",
                'label': 'Active patients',
                'icon': 'fa-users'
            }
        ]
        
        return create_stats_cards(stats)
        
    except Exception as e:
        return dbc.Alert(f"Error loading KPIs: {str(e)}", color="danger")

@callback(
    Output('grafico-consultas-periodo', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_grafico_consultas_periodo(n):
    """Update the appointments-by-period graph"""
    
    try:
        # Últimos 30 dias
        data_fim = datetime.now().date()
        data_inicio = data_fim - timedelta(days=30)
        
        consultas = db_manager.get_consultas_periodo(data_inicio, data_fim)
        
        if consultas.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No appointments found",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
        
        # Agrupar por data
        consultas['data'] = pd.to_datetime(consultas['data_consulta']).dt.date
        consultas_por_dia = consultas.groupby('data').size().reset_index(name='total')
        
        fig = px.line(
            consultas_por_dia,
            x='data',
            y='total',
            title='Appointments in the last 30 days',
            markers=True
        )
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Number of Appointments",
            showlegend=False,
            height=300
        )
        
        return fig
        
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('grafico-especialidades', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_grafico_especialidades(n):
    """Update the distribution-by-specialty graph"""
    
    try:
        data_fim = datetime.now().date()
        data_inicio = data_fim - timedelta(days=30)
        
        consultas = db_manager.get_consultas_periodo(data_inicio, data_fim)
        
        if consultas.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
        
        especialidades = consultas['especialidade'].value_counts()
        
        fig = px.pie(
            values=especialidades.values,
            names=especialidades.index,
            title='Appointments by Specialty'
        )
        
        fig.update_layout(height=300, showlegend=True)
        
        return fig
        
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('grafico-status-consultas', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_grafico_status(n):
    """Update appointment status graph"""
    
    try:
        data_fim = datetime.now().date()
        data_inicio = data_fim - timedelta(days=30)
        
        consultas = db_manager.get_consultas_periodo(data_inicio, data_fim)
        
        if consultas.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="Nenhum dado disponível",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
        
        status_counts = consultas['status'].value_counts()
        
        colors = {
            'agendado': '#17a2b8',
            'confirmado': '#28a745',
            'concluido': '#2c5aa0',
            'cancelado': '#dc3545'
        }
        
        fig = px.bar(
            x=status_counts.index,
            y=status_counts.values,
            color=status_counts.index,
            color_discrete_map=colors,
            title='Appointment Status'
        )
        
        fig.update_layout(
            xaxis_title="Status",
            yaxis_title="Count",
            showlegend=False,
            height=300
        )
        
        return fig
        
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('grafico-receita-mensal', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_grafico_receita(n):
    """Update monthly revenue graph"""
    
    try:
    # Last 6 months
        hoje = datetime.now().date()
        meses = []
        receitas = []
        
        for i in range(6):
            mes_atual = hoje.replace(day=1) - timedelta(days=30*i)
            mes_seguinte = (mes_atual.replace(day=28) + timedelta(days=4)).replace(day=1)
            
            consultas_mes = db_manager.execute_query('''
                SELECT COALESCE(SUM(valor), 0) as receita 
                FROM consultas 
                WHERE DATE(data_consulta) >= ? AND DATE(data_consulta) < ?
                AND status = 'concluido'
            ''', (mes_atual, mes_seguinte))
            
            meses.append(mes_atual.strftime('%m/%Y'))
            receitas.append(consultas_mes.iloc[0]['receita'] or 0)
        
    # Reverse for chronological order
        meses.reverse()
        receitas.reverse()
        
        fig = px.bar(
            x=meses,
            y=receitas,
            title='Revenue - Last 6 Months'
        )
        
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Revenue (R$)",
            showlegend=False,
            height=300
        )
        
        return fig
        
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('proximas-consultas', 'children'),
    Input('interval-dashboard', 'n_intervals')
)
def update_proximas_consultas(n):
    """Update upcoming appointments table"""
    
    try:
        hoje = datetime.now().date()
        amanha = hoje + timedelta(days=7)  # Next 7 days

        consultas = db_manager.get_consultas_periodo(hoje, amanha)
        
        if consultas.empty:
            return html.P("No appointments scheduled for the upcoming days.", 
                         className="text-muted text-center p-3")
        
        # Criar tabela
        table_rows = []
        for _, consulta in consultas.iterrows():
            data_consulta = pd.to_datetime(consulta['data_consulta'])
            
            status_color = {
                'agendado': 'info',
                'confirmado': 'success',
                'cancelado': 'danger',
                'concluido': 'primary'
            }.get(consulta['status'], 'secondary')
            
            row = html.Tr([
                html.Td(data_consulta.strftime('%d/%m/%Y %H:%M')),
                html.Td(consulta['paciente_nome']),
                html.Td(consulta['medico_nome']),
                html.Td(consulta['especialidade']),
                html.Td([
                    dbc.Badge(consulta['status'].title(), color=status_color, pill=True)
                ])
            ])
            table_rows.append(row)
        
        table = dbc.Table([
            html.Thead([
                html.Tr([
                    html.Th("Date/Time"),
                    html.Th("Patient"),
                    html.Th("Doctor"),
                    html.Th("Specialty"),
                    html.Th("Status")
                ])
            ]),
            html.Tbody(table_rows)
        ], striped=True, hover=True, responsive=True, size="sm")
        
        return table

    except Exception as e:
        return dbc.Alert(f"Error loading appointments: {str(e)}", color="danger")

@callback(
    Output('heatmap-agendamentos', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_heatmap_agendamentos(n):
    """Update scheduling heatmap by weekday and time"""

    try:
        import pandas as pd
        import numpy as np

        # Simulate scheduling data by weekday and hour
        dias_semana = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        horas = [f"{h:02d}:00" for h in range(8, 18)]  # 8:00 to 17:00

        # Create simulated data matrix
        np.random.seed(42)  # For consistent results
        data = np.random.poisson(3, (len(dias_semana), len(horas)))

        # Adicionar padrões realistas
        for i, dia in enumerate(dias_semana):
            for j, hora in enumerate(horas):
                h = j + 8
                # Mais agendamentos no meio da manhã e tarde
                if 9 <= h <= 11 or 14 <= h <= 16:
                    data[i][j] += np.random.poisson(2)
                # Menos agendamentos no sábado
                if i == 5:
                    data[i][j] = max(0, data[i][j] - 2)

        fig = go.Figure(data=go.Heatmap(
            z=data,
            x=horas,
            y=dias_semana,
            colorscale='Blues',
            hoverongaps=False,
            hovertemplate='<b>%{y}</b><br>%{x}<br>Appointments: %{z}<extra></extra>'
        ))

        fig.update_layout(
            title="Scheduling Density by Day and Time",
            xaxis_title="Time",
            yaxis_title="Day of Week",
            height=300,
            margin=dict(l=80, r=20, t=40, b=40)
        )

        return fig

    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('grafico-horarios-pico', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_grafico_horarios_pico(n):
    """Update peak hours graph"""

    try:
        import pandas as pd
        import numpy as np

        # Simulate peak-hour data
        horas = [f"{h:02d}:00" for h in range(8, 18)]
        np.random.seed(42)

    # Create a realistic pattern of appointments by hour
        agendamentos = []
        for i, hora in enumerate(horas):
            h = i + 8
            base = 5
            if 9 <= h <= 11:  # Pico manhã
                base += np.random.poisson(8)
            elif 14 <= h <= 16:  # Pico tarde
                base += np.random.poisson(6)
            elif h == 8 or h >= 17:  # Início e fim do dia
                base += np.random.poisson(2)
            else:
                base += np.random.poisson(4)

            agendamentos.append(base)

        # Identificar horários de pico (acima da média)
        media = np.mean(agendamentos)
        cores = ['#ef4444' if x > media else '#3b82f6' for x in agendamentos]

        fig = go.Figure(data=go.Bar(
            x=horas,
            y=agendamentos,
            marker_color=cores,
            hovertemplate='<b>%{x}</b><br>Appointments: %{y}<extra></extra>'
        ))

        # Add average line
        fig.add_hline(
            y=media,
            line_dash="dash",
            line_color="orange",
            annotation_text=f"Average: {media:.1f}"
        )

        fig.update_layout(
            title="Appointments by Time",
            xaxis_title="Time",
            yaxis_title="Number of Appointments",
            height=300,
            showlegend=False,
            margin=dict(l=40, r=20, t=40, b=40)
        )

        return fig

    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

@callback(
    Output('timeline-atendimentos', 'figure'),
    Input('interval-dashboard', 'n_intervals')
)
def update_timeline_atendimentos(n):
    """Update appointments timeline for the last 30 days"""

    try:
        import pandas as pd
        import numpy as np
        from datetime import datetime, timedelta

        # Generate data for the last 30 days
        hoje = datetime.now().date()
        datas = [hoje - timedelta(days=i) for i in range(29, -1, -1)]

        np.random.seed(42)

        # Simulate different types of visits
        consultas = []
        emergencias = []
        retornos = []

        for data in datas:
            # Fewer visits on weekends
            multiplicador = 0.3 if data.weekday() >= 5 else 1.0

            consultas.append(max(0, int(np.random.poisson(8) * multiplicador)))
            emergencias.append(max(0, int(np.random.poisson(2) * multiplicador)))
            retornos.append(max(0, int(np.random.poisson(4) * multiplicador)))

        fig = go.Figure()

        # Add traces for each type
        fig.add_trace(go.Scatter(
            x=datas,
            y=consultas,
            mode='lines+markers',
            name='Appointments',
            line=dict(color='#3b82f6', width=3),
            marker=dict(size=6)
        ))

        fig.add_trace(go.Scatter(
            x=datas,
            y=emergencias,
            mode='lines+markers',
            name='Emergencies',
            line=dict(color='#ef4444', width=3),
            marker=dict(size=6)
        ))

        fig.add_trace(go.Scatter(
            x=datas,
            y=retornos,
            mode='lines+markers',
            name='Follow-ups',
            line=dict(color='#10b981', width=3),
            marker=dict(size=6)
        ))

        fig.update_layout(
            title="Appointments Trend (Last 30 days)",
            xaxis_title="Date",
            yaxis_title="Number of Appointments",
            height=400,
            hovermode='x unified',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        return fig

    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
