import dash
from dash import dcc, html, dash_table, callback
from dash.dependencies import Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime

# Import the new data utility module (This is crucial for the page to load)
try:
    from utils import db_inventory 
except ImportError:
    print("❌ Error: Could not import db_inventory utility.")
    db_inventory = None

# --- CONSTANTS & DATA RETRIEVAL ---

def get_inventory_data():
    """Fetches all inventory data safely."""
    if db_inventory:
        return db_inventory.get_all_inventory()
    else:
        # Return an empty DataFrame structure in case of utility failure
        return pd.DataFrame(columns=['ID', 'Product Name', 'Category', 'Quantity', 'Unit Cost (R$)', 'Expiration Date'])

# ===================================================================
# UI COMPONENTS
# ===================================================================

def create_stat_card(id_suffix, title, initial_value, color, icon_class):
    """
    Creates a stylized Dash Bootstrap Card for inventory statistics.
    The value is placed inside a specific Div with a unique ID for callbacks.
    """
    return dbc.Card(
        dbc.CardBody([
            html.Div(className=f"text-{color} {icon_class} me-2", style={'fontSize': '2rem'}),
            html.Div([
                html.H6(title, className="card-subtitle text-muted"),
                html.H4(initial_value, className="card-title fw-bold", id=f'{id_suffix}-value')
            ], className="d-flex flex-column justify-content-center")
        ], className="d-flex align-items-center p-3 border-start border-5", style={'borderColor': color})
    )

def generate_inventory_table(df):
    """Generates the interactive DataTable component."""
    
    # Define columns based on the DataFrame structure
    columns = [
        {"name": i, "id": i, "hideable": i == 'ID'} 
        for i in df.columns
    ]
    
    # Conditional styling for low stock and expired items
    style_data_conditional = [
        # Low Stock (Quantity < 30)
        {
            'if': {
                'filter_query': '{Quantity} < 30',
                'column_id': 'Quantity'
            },
            'backgroundColor': 'rgba(255, 193, 7, 0.2)', # Yellow warning
            'color': '#856404'
        }
    ]
    
    # Add expiration alert logic
    today = datetime.now().strftime('%Y-%m-%d')
    style_data_conditional.append({
        'if': {
            'filter_query': '{Expiration Date} ne "N/A" && {Expiration Date} < "' + today + '"',
            'column_id': 'Expiration Date' 
        },
        'backgroundColor': 'rgba(220, 53, 69, 0.2)', # Red alert
        'color': '#721c24'
    })

    # CRITICAL FIX: className MUST NOT be inside dash_table.DataTable
    return dash_table.DataTable(
        id='inventory-table',
        columns=columns,
        data=df.to_dict('records'),
        
        # Table properties
        sort_action="native",
        filter_action="native",
        page_action="native",
        page_current=0,
        page_size=10,
        row_selectable="single", # Allows for editing/deleting a single row
        
        # Styling
        style_table={'overflowX': 'auto', 'minHeight': '300px'}, # Style the container div
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold',
            'textAlign': 'left'
        },
        style_cell={
            'textAlign': 'left',
            'minWidth': '80px', 'width': '120px', 'maxWidth': '180px',
            'whiteSpace': 'normal'
        },
        style_data_conditional=style_data_conditional
    )

# NEW FUNCTION: Creates the reusable form content for Add/Edit modals
def create_inventory_form_content(item=None):
    """
    Generates the form content, optionally pre-filled with item data.
    If item is None, it creates a blank form for adding a new item.
    """
    
    # Default values for a new item
    item_data = {
        'ID': None,
        'Product Name': None,
        'Category': 'Consumables',
        'Quantity': None,
        'Unit Cost (R$)': None,
        'Expiration Date': None
    }
    
    # Overwrite defaults if an item object is provided (for editing)
    if item:
        item_data['ID'] = item.get('ID')
        item_data['Product Name'] = item.get('Product Name')
        item_data['Category'] = item.get('Category')
        item_data['Quantity'] = item.get('Quantity')
        item_data['Unit Cost (R$)'] = item.get('Unit Cost (R$)')
        # Handle 'N/A' expiration date for date input
        exp_date_value = item.get('Expiration Date')
        item_data['Expiration Date'] = exp_date_value if exp_date_value != 'N/A' else None

    return html.Div([
        dbc.FormFloating([
            dbc.Input(id="form-product-name", type="text", placeholder="Product Name", value=item_data['Product Name']),
            dbc.Label("Product Name"),
        ], className="mb-3"),
        dbc.FormFloating([
            dbc.Select(
                id="form-category",
                options=[
                    {"label": "Medication", "value": "Medication"},
                    {"label": "Vaccines", "value": "Vaccines"},
                    {"label": "Consumables", "value": "Consumables"},
                    {"label": "Equipment", "value": "Equipment"},
                ],
                value=item_data['Category'],
            ),
            dbc.Label("Category"),
        ], className="mb-3"),
        dbc.Row([
            dbc.Col(dbc.FormFloating([
                dbc.Input(id="form-quantity", type="number", placeholder="Quantity", min=0, value=item_data['Quantity']),
                dbc.Label("Quantity"),
            ])),
            dbc.Col(dbc.FormFloating([
                dbc.Input(id="form-unit-cost", type="number", placeholder="Unit Cost (R$)", min=0, step=0.01, value=item_data['Unit Cost (R$)']),
                dbc.Label("Unit Cost (R$)"),
            ])),
        ], className="mb-3"),
        dbc.FormFloating([
            dbc.Input(id="form-expiration-date", type="date", placeholder="Expiration Date", value=item_data['Expiration Date']),
            dbc.Label("Expiration Date (Leave blank for N/A)"),
        ], className="mb-3"),
        # Hidden field for ID (Crucial for Edit/Add logic)
        dcc.Input(id='current-item-id', type='hidden', value=item_data['ID']), 
        html.Div(id='form-output', className='mt-3') # For status messages
    ])


def create_modal(id_suffix, title, body_content, submit_text, submit_id):
    """Generic modal structure for Add/Edit/Delete operations."""
    return dbc.Modal(
        [
            dbc.ModalHeader(dbc.ModalTitle(title)),
            # Use id='modal-body-...' to place the dynamic form content
            dbc.ModalBody(body_content, id=f'modal-body-{id_suffix}'), 
            dbc.ModalFooter([
                dbc.Button("Cancel", id=f"cancel-btn-{id_suffix}", className="ms-auto", n_clicks=0, color="secondary"),
                dbc.Button(submit_text, id=submit_id, n_clicks=0, color="primary", className="ms-2"),
            ]),
        ],
        id=f"modal-{id_suffix}",
        is_open=False,
    )


def create_layout():
    """Main layout for the Inventory Management page."""
    
    # Fetch initial data
    df = get_inventory_data()
    
    # Calculate initial statistics
    total_items = int(df['Quantity'].sum()) if not df.empty else 0
    unique_products = df.shape[0]
    low_stock = df[df['Quantity'] < 30].shape[0]
    
    # Main Page Layout
    layout = dbc.Container([
        html.H1("Inventory Management", className="my-4 display-6"),
        html.P("Monitor and manage medical supplies, medications, and consumables.", className="text-muted"),
        
        # --- Stats Cards ---
        dbc.Row([
            dbc.Col(create_stat_card("total-items", "Total Stock Quantity", total_items, "primary", "fas fa-boxes"), md=4, className="mb-3"),
            dbc.Col(create_stat_card("unique-products", "Unique Products", unique_products, "info", "fas fa-pills"), md=4, className="mb-3"),
            dbc.Col(create_stat_card("low-stock", "Low Stock Alerts", low_stock, "warning", "fas fa-exclamation-triangle"), md=4, className="mb-3"),
        ], className="g-4", id='stat-cards-container'),
        
        # --- Actions Bar ---
        dbc.Card(dbc.CardBody([
            dbc.Stack([
                html.H5("Current Stock List", className="card-title mb-0"),
                dbc.Button("Add New Item", id="open-add-modal", color="success", className="me-2", n_clicks=0),
                dbc.Button("Edit Selected", id="open-edit-modal", color="warning", className="me-2", n_clicks=0, disabled=True),
                dbc.Button("Delete Selected", id="open-delete-modal", color="danger", n_clicks=0, disabled=True),
            ], direction="horizontal", gap=2, className="d-flex justify-content-between align-items-center")
        ])),
        
        # --- Inventory Table (wrapped in a div for styling and callbacks) ---
        html.Div(
            id='inventory-table-container', 
            children=[generate_inventory_table(df)], 
            className="mt-4" 
        ),
        
        # --- Invisible trigger for table reload ---
        dcc.Store(id='inventory-trigger', data=0),
        
        # --- Modals ---
        
        # 1. Add/Edit Modal 
        # The initial body is an empty form created by the new helper function
        create_modal(
            id_suffix='form-inv',
            title="Item Details",
            body_content=create_inventory_form_content(), # Uses the reusable function
            submit_text="Save Item",
            submit_id="submit-form-btn-inv"
        ),
        
        # 2. Delete Confirmation Modal
        create_modal(
            id_suffix='delete-inv',
            title="Confirm Deletion",
            body_content=html.P(id='delete-item-name', children="Are you sure you want to delete this item?"),
            submit_text="Delete",
            submit_id="confirm-delete-btn-inv"
        ),
        
    ], fluid=True)
    
    return layout

# ===================================================================
# CALLBACKS
# ===================================================================

# 1. Enable/Disable Edit/Delete buttons based on row selection (No change)
@callback(
    [Output('open-edit-modal', 'disabled'),
     Output('open-delete-modal', 'disabled')],
    [Input('inventory-table', 'selected_rows')]
)
def enable_action_buttons(selected_rows):
    is_disabled = not selected_rows or len(selected_rows) != 1
    return is_disabled, is_disabled


# 2. Open Add/Edit Modal (FIXED)
@callback(
    [Output('modal-form-inv', 'is_open'),
     Output('submit-form-btn-inv', 'children'),
     Output('modal-body-form-inv', 'children'), # To dynamically reset/populate form
     Output('current-item-id', 'value')],
    [Input('open-add-modal', 'n_clicks'),
     Input('open-edit-modal', 'n_clicks'),
     Input('cancel-btn-form-inv', 'n_clicks'),
     Input('submit-form-btn-inv', 'n_clicks')],
    [State('modal-form-inv', 'is_open'),
     State('inventory-table', 'selected_rows'),
     State('inventory-table', 'data')],
    prevent_initial_call=True
)
def open_close_and_populate_form(n_add, n_edit, n_cancel, n_submit, is_open, selected_rows, table_data):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate

    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Close if Cancel or Submit are clicked
    if trigger_id in ['cancel-btn-form-inv', 'submit-form-btn-inv']:
        return False, dash.no_update, dash.no_update, None

    # Open Add Modal (Reset form)
    if trigger_id == 'open-add-modal':
        # FIX: Use the dedicated form creation function
        form_content = create_inventory_form_content() 
        return True, "Add Item", form_content, None 

    # Open Edit Modal (Populate form with selected row data)
    if trigger_id == 'open-edit-modal' and selected_rows:
        selected_index = selected_rows[0]
        item = table_data[selected_index]
        
        # FIX: Use the dedicated form creation function with item data
        form_content = create_inventory_form_content(item)

        return True, "Update Item", form_content, item['ID']
        
    return dash.no_update, dash.no_update, dash.no_update, dash.no_update


# 3. Handle Form Submission (Add/Edit) (No change)
@callback(
    [Output('inventory-trigger', 'data'),
     Output('form-output', 'children')],
    [Input('submit-form-btn-inv', 'n_clicks')],
    [State('current-item-id', 'value'), # ID for update or None for add
     State('form-product-name', 'value'),
     State('form-category', 'value'),
     State('form-quantity', 'value'),
     State('form-unit-cost', 'value'),
     State('form-expiration-date', 'value'),
     State('inventory-trigger', 'data')],
    prevent_initial_call=True
)
def handle_form_submission(n_clicks, item_id, name, category, quantity, cost, exp_date, trigger_data):
    if not n_clicks or not db_inventory:
        raise dash.exceptions.PreventUpdate

    # Basic validation
    if not all([name, category, quantity, cost is not None]):
        return dash.no_update, dbc.Alert("Please fill in all required fields.", color="danger")

    # Format data for database utility
    formatted_exp_date = exp_date if exp_date else 'N/A'
    
    item_data = {
        'Product Name': name,
        'Category': category,
        'Quantity': int(quantity),
        'Unit Cost (R$)': float(cost),
        'Expiration Date': formatted_exp_date
    }

    try:
        if item_id is None:
            # ADD operation
            db_inventory.add_inventory_item(item_data)
            message = "Item added successfully!"
        else:
            # EDIT operation
            db_inventory.update_inventory_item(item_id, item_data)
            message = "Item updated successfully!"
            
        # Trigger data reload and show success message
        return trigger_data + 1, dbc.Alert(message, color="success")

    except Exception as e:
        print(f"Database error on submission: {e}")
        return dash.no_update, dbc.Alert(f"An error occurred: {e}", color="danger")


# 4. Open Delete Modal (No change)
@callback(
    [Output('modal-delete-inv', 'is_open'),
     Output('delete-item-name', 'children')],
    [Input('open-delete-modal', 'n_clicks'),
     Input('cancel-btn-delete-inv', 'n_clicks'),
     Input('confirm-delete-btn-inv', 'n_clicks')],
    [State('inventory-table', 'selected_rows'),
     State('inventory-table', 'data')],
    prevent_initial_call=True
)
def handle_delete_process(n_open, n_cancel, n_confirm, selected_rows, table_data):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Close or Cancel
    if button_id in ['cancel-btn-delete-inv', 'confirm-delete-btn-inv']:
        return False, dash.no_update

    # Open Modal
    if button_id == 'open-delete-modal' and selected_rows:
        selected_index = selected_rows[0]
        item_name = table_data[selected_index]['Product Name']
        return True, html.P([
            "Do you want to permanently delete: ",
            html.Strong(item_name),
            "?"
        ])

    return dash.no_update, dash.no_update

# 5. Confirm Deletion (No change)
@callback(
    Output('inventory-trigger', 'data', allow_duplicate=True),
    [Input('confirm-delete-btn-inv', 'n_clicks')],
    [State('inventory-table', 'selected_rows'),
     State('inventory-table', 'data'),
     State('inventory-trigger', 'data')],
    prevent_initial_call=True
)
def confirm_delete(n_confirm, selected_rows, table_data, trigger_data):
    if not n_confirm or not selected_rows or not db_inventory:
        raise dash.exceptions.PreventUpdate
    
    try:
        selected_index = selected_rows[0]
        item_id = table_data[selected_index]['ID']
        
        db_inventory.delete_inventory_item(item_id)
        
        # Trigger data reload
        return trigger_data + 1
        
    except Exception as e:
        print(f"Error deleting item: {e}")
        # In a real app, you'd show an error modal here.
        return dash.no_update


# 6. Reload Table and Stats (No change)
@callback(
    [Output('inventory-table-container', 'children'),
     Output('total-items-value', 'children'),
     Output('unique-products-value', 'children'),
     Output('low-stock-value', 'children'),
     Output('modal-form-inv', 'is_open', allow_duplicate=True),
     Output('modal-delete-inv', 'is_open', allow_duplicate=True)],
    [Input('inventory-trigger', 'data')],
    prevent_initial_call=True
)
def reload_inventory_data(n_trigger):
    if n_trigger > 0:
        df = get_inventory_data()
        
        # 1. Recalculate and format statistics
        total_items = int(df['Quantity'].sum()) if not df.empty else 0
        unique_products = df.shape[0]
        low_stock = df[df['Quantity'] < 30].shape[0]
        
        # 2. Re-render the DataTable component
        new_table = generate_inventory_table(df)
        
        # 3. Return all outputs
        return (
            new_table, 
            total_items, 
            unique_products, 
            low_stock,
            False, # Close form modal
            False  # Close delete modal
        )
    
    raise dash.exceptions.PreventUpdate

