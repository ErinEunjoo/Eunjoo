import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import numpy as np
from datetime import datetime
import os
from pathlib import Path
import time
import csv
import urllib.request
from zhinst.toolkit import Session
import zhinst.utils as utils
import threading
import json

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "ASOPS TDTR Measurement System"

# Global variables
class AppState:
    def __init__(self):
        self.session = None
        self.device = None
        self.daq = None
        self.dev = None
        self.is_measuring = False
        self.is_monitoring = False
        self.folder_path = None
        self.log_messages = []

state = AppState()

# Measurement Parameters Tab Content
def measurement_tab_content():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                dbc.Label("Sample Name:"),
                dbc.Input(id="sample-name", type="text", value="Test", className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Modulation Frequency (MHz):"),
                dbc.Input(id="mod-freq", type="number", value=8, className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Sample Number:"),
                dbc.Input(id="sample-num", type="number", value=1, className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Try Number:"),
                dbc.Input(id="try-num", type="number", value=1, className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Scan Time (seconds):"),
                dbc.RadioItems(
                    id="scan-time",
                    options=[
                        {"label": "3s", "value": 3},
                        {"label": "5s", "value": 5},
                        {"label": "10s", "value": 10},
                        {"label": "20s", "value": 20}
                    ],
                    value=20,
                    inline=True,
                    className="mb-3"
                )
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Button("Initialize Device", id="btn-init", color="primary", className="me-2"),
                dbc.Button("Start Measurement", id="btn-start-measure", color="success", className="me-2"),
                dbc.Button("Stop", id="btn-stop-measure", color="danger", disabled=True)
            ])
        ])
    ])

# Monitoring Tab Content
def monitoring_tab_content():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H5("Real-time monitoring mode (no data saving)", className="mb-3")
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Update Interval:"),
                dbc.RadioItems(
                    id="monitor-mode",
                    options=[
                        {"label": "1.5 seconds", "value": "1.5"},
                        {"label": "3 seconds", "value": "3"}
                    ],
                    value="1.5",
                    inline=True,
                    className="mb-3"
                )
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Demod 1 Sample Values")),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Strong("R (Amplitude): ", style={'fontSize': '14px'}),
                                    html.Span(id="r-value", children="—",
                                        style={'fontSize': '16px', 'fontWeight': 'bold', 'color': 'blue'}),
                                    html.Span(" V_RMS", style={'fontSize': '12px', 'marginLeft': '5px'})
                                ])
                            ])
                        ], className="mb-2"),
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Strong("Phase (Theta): ", style={'fontSize': '14px'}),
                                    html.Span(id="phase-value", children="—",
                                        style={'fontSize': '16px', 'fontWeight': 'bold', 'color': 'green'}),
                                    html.Span(" degrees", style={'fontSize': '12px', 'marginLeft': '5px'})
                                ])
                            ])
                        ])
                    ])
                ], className="mb-3")
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Button("Start Monitoring", id="btn-start-monitor", color="success", className="me-2"),
                dbc.Button("Stop Monitoring", id="btn-stop-monitor", color="danger", disabled=True)
            ])
        ])
    ])

# Folder Generation Tab Content
def folder_tab_content():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.P("Create multiple folders for batch measurements. Enter comma-separated values for each parameter.",
                    className="mb-3")
            ])
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Sample Name:"),
                dbc.Input(id="folder-sample-name", type="text", value="Test", className="mb-3")
            ], width=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Preview"),
                    dbc.CardBody([
                        html.Div(id="folder-preview", children="Enter values to see preview",
                            style={'color': 'gray'})
                    ])
                ])
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Sample Numbers (e.g., 1,2,3):"),
                dbc.Input(id="sample-numbers", type="text", value="1,2", className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Mod. Frequencies MHz (e.g., 1,2,8):"),
                dbc.Input(id="mod-freqs", type="text", value="1,2,3,4,5,6,7,8", className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Label("Try Numbers (e.g., 1,2):"),
                dbc.Input(id="try-numbers", type="text", value="1,2", className="mb-3")
            ], width=6)
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Button("Create Folders", id="btn-create-folders", color="primary", size="lg")
            ], width=6)
        ])
    ])

# Layout
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("ASOPS TDTR Measurement System", className="text-center mb-4 mt-3")
        ])
    ]),

    # Tabs
    dbc.Row([
        dbc.Col([
            dbc.Tabs([
                dbc.Tab(label="Measurement Parameters", tab_id="measurement"),
                dbc.Tab(label="Real-time Monitoring", tab_id="monitoring"),
                dbc.Tab(label="Batch Folder Generation", tab_id="folders")
            ], id="tabs", active_tab="measurement")
        ])
    ]),

    # Tab content - all tabs rendered initially, visibility controlled by CSS
    dbc.Row([
        dbc.Col([
            html.Div(id="measurement-content", children=measurement_tab_content(), className="mt-3"),
            html.Div(id="monitoring-content", children=monitoring_tab_content(), className="mt-3", style={'display': 'none'}),
            html.Div(id="folders-content", children=folder_tab_content(), className="mt-3", style={'display': 'none'})
        ])
    ]),

    # Data Visualization
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H4("Data Visualization")),
                dbc.CardBody([
                    dcc.Graph(id="plot-in-phase", style={'height': '350px'}),
                    dcc.Graph(id="plot-out-phase", style={'height': '350px'})
                ])
            ], className="mt-3")
        ])
    ]),

    # Status Log
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Status")),
                dbc.CardBody([
                    html.Div(id="status-log",
                        style={'height': '150px', 'overflowY': 'scroll',
                               'backgroundColor': '#f8f9fa', 'padding': '10px',
                               'fontFamily': 'monospace', 'fontSize': '12px'})
                ])
            ], className="mt-3 mb-4")
        ])
    ]),

    # Interval components for real-time updates
    dcc.Interval(id='interval-monitoring', interval=1500, disabled=True),
    dcc.Interval(id='interval-status', interval=1000, n_intervals=0),

    # Store components for state management
    dcc.Store(id='measurement-status', data={'is_measuring': False}),
    dcc.Store(id='monitoring-status', data={'is_monitoring': False, 'mode': '1.5'}),
    dcc.Store(id='demod-values', data={'R': None, 'Theta': None}),
    dcc.Store(id='plot-data', data={'delay_time': [], 'V_in': [], 'V_out': []})

], fluid=True)

# Tab switching callback
@app.callback(
    [Output("measurement-content", "style"),
     Output("monitoring-content", "style"),
     Output("folders-content", "style")],
    Input("tabs", "active_tab")
)
def switch_tab(active_tab):
    if active_tab == "measurement":
        return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}
    elif active_tab == "monitoring":
        return {'display': 'none'}, {'display': 'block'}, {'display': 'none'}
    elif active_tab == "folders":
        return {'display': 'none'}, {'display': 'none'}, {'display': 'block'}
    return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}

# Initialize device callback
@app.callback(
    Output("status-log", "children", allow_duplicate=True),
    Input("btn-init", "n_clicks"),
    prevent_initial_call=True
)
def initialize_device(n_clicks):
    if n_clicks is None:
        return dash.no_update

    try:
        log_message("Initializing device...")

        state.session = Session("localhost")
        state.device = state.session.connect_device("dev20068")

        state.daq = utils.autoconnect()
        state.dev = utils.autoDetect(state.daq)

        path = utils.get_default_settings_path(state.daq)
        setting_file = "TDTR Dual Comb.xml"

        log_message(f"Loading configuration: {setting_file}")
        utils.load_settings(state.daq, state.dev, path + os.sep + setting_file)

        state.session.devices['dev20068'].inputpwas[0].inputselect(5)
        state.session.devices['dev20068'].inputpwas[1].inputselect(6)
        state.session.devices['dev20068'].inputpwas[0].oscselect(1)
        state.session.devices['dev20068'].inputpwas[1].oscselect(1)

        log_message("Device initialized successfully!")

    except Exception as e:
        log_message(f"Error initializing device: {str(e)}")

    return format_log_messages()

# Start measurement callback
@app.callback(
    [Output("btn-start-measure", "disabled"),
     Output("btn-stop-measure", "disabled"),
     Output("measurement-status", "data")],
    Input("btn-start-measure", "n_clicks"),
    [State("sample-name", "value"),
     State("mod-freq", "value"),
     State("sample-num", "value"),
     State("try-num", "value"),
     State("scan-time", "value")],
    prevent_initial_call=True
)
def start_measurement(n_clicks, sample, mod_freq, sample_num, try_num, scan_time):
    if n_clicks is None or state.session is None:
        return dash.no_update

    state.is_measuring = True

    thread = threading.Thread(
        target=run_measurement,
        args=(sample, mod_freq, sample_num, try_num, scan_time),
        daemon=True
    )
    thread.start()

    return True, False, {'is_measuring': True}

# Stop measurement callback
@app.callback(
    [Output("btn-start-measure", "disabled", allow_duplicate=True),
     Output("btn-stop-measure", "disabled", allow_duplicate=True),
     Output("measurement-status", "data", allow_duplicate=True)],
    Input("btn-stop-measure", "n_clicks"),
    prevent_initial_call=True
)
def stop_measurement(n_clicks):
    if n_clicks is None:
        return dash.no_update

    state.is_measuring = False

    if state.session:
        try:
            state.session.devices['dev20068'].inputpwas[0].enable(0)
            state.session.devices['dev20068'].inputpwas[1].enable(0)
        except:
            pass

    log_message("Measurement stopped by user.")

    return False, True, {'is_measuring': False}

# Start monitoring callback
@app.callback(
    [Output("btn-start-monitor", "disabled"),
     Output("btn-stop-monitor", "disabled"),
     Output("interval-monitoring", "disabled"),
     Output("interval-monitoring", "interval"),
     Output("monitoring-status", "data")],
    Input("btn-start-monitor", "n_clicks"),
    State("monitor-mode", "value"),
    prevent_initial_call=True
)
def start_monitoring(n_clicks, mode):
    if n_clicks is None or state.session is None:
        return dash.no_update

    state.is_monitoring = True
    interval = 1500 if mode == "1.5" else 3000

    try:
        samplecount = 536870912 if mode == "1.5" else 1073741824

        state.session.devices['dev20068'].inputpwas[0].samplecount(samplecount)
        state.session.devices['dev20068'].inputpwas[1].samplecount(samplecount)
        state.session.devices['dev20068'].inputpwas[0].single(0)
        state.session.devices['dev20068'].inputpwas[1].single(0)
        state.session.devices['dev20068'].inputpwas[0].enable(1)
        state.session.devices['dev20068'].inputpwas[1].enable(1)

        log_message(f"Monitoring started with {mode}s update interval")

    except Exception as e:
        log_message(f"Error starting monitoring: {str(e)}")
        return dash.no_update

    return True, False, False, interval, {'is_monitoring': True, 'mode': mode}

# Stop monitoring callback
@app.callback(
    [Output("btn-start-monitor", "disabled", allow_duplicate=True),
     Output("btn-stop-monitor", "disabled", allow_duplicate=True),
     Output("interval-monitoring", "disabled", allow_duplicate=True),
     Output("monitoring-status", "data", allow_duplicate=True),
     Output("r-value", "children", allow_duplicate=True),
     Output("phase-value", "children", allow_duplicate=True)],
    Input("btn-stop-monitor", "n_clicks"),
    prevent_initial_call=True
)
def stop_monitoring(n_clicks):
    if n_clicks is None:
        return dash.no_update

    state.is_monitoring = False

    if state.session:
        try:
            state.session.devices['dev20068'].inputpwas[0].enable(0)
            state.session.devices['dev20068'].inputpwas[1].enable(0)
        except:
            pass

    log_message("Monitoring stopped.")

    return False, True, True, {'is_monitoring': False, 'mode': '1.5'}, "---", "---"

# Monitoring interval callback
@app.callback(
    [Output("demod-values", "data"),
     Output("plot-data", "data")],
    Input("interval-monitoring", "n_intervals"),
    State("monitoring-status", "data"),
    prevent_initial_call=True
)
def update_monitoring(n_intervals, monitoring_status):
    if not monitoring_status.get('is_monitoring', False) or state.session is None:
        return dash.no_update

    try:
        sample = state.session.devices['dev20068'].demods[1].sample()
        R = np.abs(sample['x'] + 1j * sample['y'])
        Theta = np.angle(sample['x'] + 1j * sample['y'])
        Theta_deg = np.degrees(Theta)

        V_in, delay_time = read_boxcar_data(
            "http://127.0.0.1:8006/netlink?id=c0p1t6p1cfm0p0&ziSessionId=0"
        )

        V_out, _ = read_boxcar_data(
            "http://127.0.0.1:8006/netlink?id=c0p1t6p2cfm0p0&ziSessionId=0"
        )

        demod_data = {'R': float(R), 'Theta': float(Theta_deg)}
        plot_data = {
            'delay_time': (delay_time * 1e3).tolist(),
            'V_in': V_in.tolist(),
            'V_out': V_out.tolist()
        }

        return demod_data, plot_data

    except Exception as e:
        log_message(f"Monitoring error: {str(e)}")
        return dash.no_update

# Update demod display
@app.callback(
    [Output("r-value", "children"),
     Output("phase-value", "children")],
    Input("demod-values", "data"),
    prevent_initial_call=True
)
def update_demod_display(demod_data):
    if demod_data is None or demod_data.get('R') is None:
        return dash.no_update

    r_text = f"{demod_data['R']:.6e}"
    theta_text = f"{demod_data['Theta']:.2f}"

    return r_text, theta_text

# Update plots
@app.callback(
    [Output("plot-in-phase", "figure"),
     Output("plot-out-phase", "figure")],
    Input("plot-data", "data"),
    prevent_initial_call=True
)
def update_plots(plot_data):
    if not plot_data or not plot_data.get('delay_time'):
        empty_fig = go.Figure()
        empty_fig.update_layout(
            xaxis_title="Delay Time (ms)",
            yaxis_title="Voltage (V)",
            template="plotly_white",
            margin=dict(l=50, r=20, t=40, b=40)
        )
        return empty_fig, empty_fig

    fig_in = go.Figure()
    fig_in.add_trace(go.Scatter(
        x=plot_data['delay_time'],
        y=plot_data['V_in'],
        mode='lines',
        line=dict(color='blue', width=1.5),
        name='V_in-phase'
    ))
    fig_in.update_layout(
        title="In-Phase Voltage",
        xaxis_title="Delay Time (ms)",
        yaxis_title="V_in-phase (V)",
        template="plotly_white",
        margin=dict(l=50, r=20, t=40, b=40),
        showlegend=False
    )
    fig_in.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig_in.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    fig_out = go.Figure()
    fig_out.add_trace(go.Scatter(
        x=plot_data['delay_time'],
        y=plot_data['V_out'],
        mode='lines',
        line=dict(color='red', width=1.5),
        name='V_out-of-phase'
    ))
    fig_out.update_layout(
        title="Out-of-Phase Voltage",
        xaxis_title="Delay Time (ms)",
        yaxis_title="V_out-of-phase (V)",
        template="plotly_white",
        margin=dict(l=50, r=20, t=40, b=40),
        showlegend=False
    )
    fig_out.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig_out.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    return fig_in, fig_out

# Folder preview callback
@app.callback(
    [Output("folder-preview", "children"),
     Output("folder-preview", "style")],
    [Input("folder-sample-name", "value"),
     Input("sample-numbers", "value"),
     Input("mod-freqs", "value"),
     Input("try-numbers", "value")]
)
def update_folder_preview(sample, i_range_str, j_range_str, k_range_str):
    try:
        i_range = [int(x.strip()) for x in i_range_str.split(',') if x.strip()]
        j_range = [int(x.strip()) for x in j_range_str.split(',') if x.strip()]
        k_range = [int(x.strip()) for x in k_range_str.split(',') if x.strip()]

        total = len(i_range) * len(j_range) * len(k_range)

        if total > 0:
            examples = []
            count = 0
            for i in i_range[:2]:
                for j in j_range[:2]:
                    for k in k_range[:1]:
                        examples.append(f"{sample}{i}_{j} MHz_{k}")
                        count += 1
                        if count >= 3:
                            break
                    if count >= 3:
                        break
                if count >= 3:
                    break

            preview_lines = [f"Total folders to create: {total}", "", "Examples:"] + [f"• {ex}" for ex in examples]
            if total > 3:
                preview_lines.append("• ...")

            return html.Div([html.Div(line) for line in preview_lines]), {'color': 'black'}
        else:
            return "Enter values to see preview", {'color': 'gray'}
    except:
        return "Invalid input format", {'color': 'red'}

# Create folders callback
@app.callback(
    Output("status-log", "children", allow_duplicate=True),
    Input("btn-create-folders", "n_clicks"),
    [State("folder-sample-name", "value"),
     State("sample-numbers", "value"),
     State("mod-freqs", "value"),
     State("try-numbers", "value")],
    prevent_initial_call=True
)
def create_folders(n_clicks, sample, i_range_str, j_range_str, k_range_str):
    if n_clicks is None:
        return dash.no_update

    try:
        i_range = [int(x.strip()) for x in i_range_str.split(',')]
        j_range = [int(x.strip()) for x in j_range_str.split(',')]
        k_range = [int(x.strip()) for x in k_range_str.split(',')]

        today = datetime.today().strftime("%Y%m%d")
        base_path = Path(f"C:/Users/InVision/Desktop/TDTR Setup/Data/{today}")

        folder_count = 0

        log_message("=" * 50)
        log_message("Starting batch folder creation...")
        log_message(f"Sample: {sample}")

        for i in i_range:
            for j in j_range:
                for k in k_range:
                    folder_name = f"{sample}{i}_{j} MHz_{k}"
                    folder_path = os.path.join(base_path, folder_name)
                    os.makedirs(folder_path, exist_ok=True)
                    folder_count += 1
                    log_message(f"Created: {folder_name}")

        log_message(f"Total folders created: {folder_count}")
        log_message("=" * 50)

    except Exception as e:
        log_message(f"Error creating folders: {str(e)}")

    return format_log_messages()

# Status log update callback
@app.callback(
    Output("status-log", "children"),
    Input("interval-status", "n_intervals")
)
def update_status_log(n_intervals):
    return format_log_messages()

# Helper functions
def log_message(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    state.log_messages.append(f"[{timestamp}] {message}")
    if len(state.log_messages) > 50:
        state.log_messages = state.log_messages[-50:]

def format_log_messages():
    return html.Div([html.Div(msg) for msg in state.log_messages[-20:]])

def set_modulation_frequency(mod_freq):
    try:
        log_message(f"Setting modulation frequency to {mod_freq/1e6} MHz...")
        state.session.devices['dev20068'].oscs[0].freq(mod_freq)
        log_message(f"Modulation frequency set to {mod_freq/1e6} MHz")
    except Exception as e:
        log_message(f"Error setting modulation frequency: {str(e)}")
        raise

def read_boxcar_data(url):
    webpage = urllib.request.urlopen(url)
    text_data = webpage.read().decode('utf-8')
    datareader = csv.reader(text_data.splitlines())

    rawdata = []
    for i, row in enumerate(datareader):
        if i < 5:
            continue

        split_row = row[0].split(';')
        float_row = [float(item) for item in split_row]
        rawdata.append(float_row)

    rawdata = np.array(rawdata)
    delay_time = rawdata[:, 0]
    voltage = rawdata[:, 1]

    return voltage, delay_time

def run_measurement(sample, mod_freq, sample_num, try_num, scan_duration):
    try:
        set_modulation_frequency(int(mod_freq * 1e6))

        today = datetime.today().strftime("%Y%m%d")
        savepath = f"C:/Users/InVision/Desktop/TDTR Setup/Data/"
        folder_name = f"{sample}{sample_num}_{int(mod_freq)} MHz_{try_num}"
        folder_path = os.path.join(savepath, today, folder_name)
        os.makedirs(folder_path, exist_ok=True)

        log_message(f"Folder created: {folder_name}")
        log_message(f"Starting {scan_duration}-second scan...")

        state.session.devices['dev20068'].inputpwas[0].single(1)
        state.session.devices['dev20068'].inputpwas[1].single(1)
        state.session.devices['dev20068'].inputpwas[0].enable(1)
        state.session.devices['dev20068'].inputpwas[1].enable(1)

        for i in range(scan_duration):
            if not state.is_measuring:
                raise Exception("Measurement cancelled")
            time.sleep(1)
            log_message(f"Scanning... {i+1}/{scan_duration} seconds")

        state.session.devices['dev20068'].inputpwas[0].single(0)
        state.session.devices['dev20068'].inputpwas[0].enable(0)
        state.session.devices['dev20068'].inputpwas[1].single(0)
        state.session.devices['dev20068'].inputpwas[1].enable(0)

        log_message("Scan completed. Reading data...")

        V_in, delay_time = read_boxcar_data(
            "http://127.0.0.1:8006/netlink?id=c0p1t6p1cfm0p0&ziSessionId=0"
        )

        V_out, _ = read_boxcar_data(
            "http://127.0.0.1:8006/netlink?id=c0p1t6p2cfm0p0&ziSessionId=0"
        )

        np.savetxt(os.path.join(folder_path, "Vin.txt"),
                   np.column_stack((delay_time, V_in)), delimiter=';')
        np.savetxt(os.path.join(folder_path, "Vout.txt"),
                   np.column_stack((delay_time, V_out)), delimiter=';')

        log_message("Measurement completed successfully!")
        log_message(f"Data saved to: {folder_path}")

    except Exception as e:
        log_message(f"Error during measurement: {str(e)}")

    finally:
        state.is_measuring = False

if __name__ == "__main__":
    log_message("System ready. Please initialize device.")
    app.run(debug=True, host='localhost', port=8050)
