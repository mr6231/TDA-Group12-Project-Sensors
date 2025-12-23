import numpy as np
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State
import dash_bootstrap_components as dbc

class SensorSphere:
    def __init__(self, num_sensors=10, sphere_radius=1.0):
        self.sphere_radius = sphere_radius
        self.num_sensors = num_sensors
        self.sensors = self._generate_sensors()
    
    def _generate_sensors(self):
        """Generate random points on sphere surface."""
        sensors = []
        for _ in range(self.num_sensors):
            theta = np.random.uniform(0, 2 * np.pi)
            phi = np.arccos(np.random.uniform(-1, 1))
            x = self.sphere_radius * np.sin(phi) * np.cos(theta)
            y = self.sphere_radius * np.sin(phi) * np.sin(theta)
            z = self.sphere_radius * np.cos(phi)
            sensors.append({'pos': np.array([x, y, z])})
        return sensors
    
    def _angular_distance(self, sensor1, sensor2):
        """Calculate angular distance between two sensors."""
        p1 = sensor1['pos'] / np.linalg.norm(sensor1['pos'])
        p2 = sensor2['pos'] / np.linalg.norm(sensor2['pos'])
        return np.arccos(np.clip(np.dot(p1, p2), -1.0, 1.0))
    
    def _calculate_connections(self, connection_range):
        """Calculate connections based on connection range."""
        connections = []
        for i in range(len(self.sensors)):
            for j in range(i + 1, len(self.sensors)):
                if self._angular_distance(self.sensors[i], self.sensors[j]) <= connection_range:
                    connections.append((i, j))
        return connections
    
    def _create_sphere_surface(self):
        """Create sphere surface."""
        u = np.linspace(0, 2 * np.pi, 30)
        v = np.linspace(0, np.pi, 20)
        x = self.sphere_radius * np.outer(np.cos(u), np.sin(v))
        y = self.sphere_radius * np.outer(np.sin(u), np.sin(v))
        z = self.sphere_radius * np.outer(np.ones(np.size(u)), np.cos(v))
        return go.Surface(
            x=x, y=y, z=z,
            colorscale=[[0, 'blue'], [1, 'lightblue']],
            opacity=0.2,
            showscale=False,
            hoverinfo='skip',
            name='Sphere'
        )
    
    def _create_scanning_circle(self, sensor, scanning_range):
        """Create scanning circle on sphere surface."""
        center = sensor['pos']
        normal = center / np.linalg.norm(center)
        
        if abs(normal[2]) < 0.9:
            tangent1 = np.cross(normal, np.array([0, 0, 1]))
        else:
            tangent1 = np.cross(normal, np.array([1, 0, 0]))
        tangent1 = tangent1 / np.linalg.norm(tangent1)
        tangent2 = np.cross(normal, tangent1)
        
        angles = np.linspace(0, 2 * np.pi, 50)
        circle_points = []
        for angle in angles:
            offset = np.sin(scanning_range) * (np.cos(angle) * tangent1 + np.sin(angle) * tangent2)
            point = center * np.cos(scanning_range) + offset * self.sphere_radius
            point = point / np.linalg.norm(point) * self.sphere_radius
            circle_points.append(point)
        
        circle_points = np.array(circle_points)
        return go.Scatter3d(
            x=circle_points[:, 0],
            y=circle_points[:, 1],
            z=circle_points[:, 2],
            mode='lines',
            line=dict(color='yellow', width=4),
            showlegend=False,
            hoverinfo='skip'
        )
    
    def _create_connection_line(self, sensor1, sensor2):
        """Create geodesic connection line."""
        p1 = sensor1['pos']
        p2 = sensor2['pos']
        angle = np.arccos(np.clip(np.dot(p1, p2) / (self.sphere_radius ** 2), -1.0, 1.0))
        
        if angle < 0.001:
            return None
        
        t = np.linspace(0, 1, 30)
        points = np.array([
            np.sin((1 - ti) * angle) / np.sin(angle) * p1 + 
            np.sin(ti * angle) / np.sin(angle) * p2 
            for ti in t
        ])
        
        return go.Scatter3d(
            x=points[:, 0],
            y=points[:, 1],
            z=points[:, 2],
            mode='lines',
            line=dict(color='red', width=5),
            showlegend=False,
            hoverinfo='skip'
        )
    
    """def create_figure(self, scanning_range, connection_range):
        fig = go.Figure()
        
        # Add sphere
        fig.add_trace(self._create_sphere_surface())
        
        # Add connections
        connections = self._calculate_connections(connection_range)
        for i, j in connections:
            line = self._create_connection_line(self.sensors[i], self.sensors[j])
            if line:
                fig.add_trace(line)
        
        # Add scanning circles
        for sensor in self.sensors:
            fig.add_trace(self._create_scanning_circle(sensor, scanning_range))
        
        # Add sensors
        positions = np.array([s['pos'] for s in self.sensors])
        fig.add_trace(go.Scatter3d(
            x=positions[:, 0],
            y=positions[:, 1],
            z=positions[:, 2],
            mode='markers',
            marker=dict(size=8, color='blue', line=dict(color='black', width=2)),
            name='Sensors',
            hovertemplate='Sensor<br>x: %{x:.2f}<br>y: %{y:.2f}<br>z: %{z:.2f}<extra></extra>'
        ))
        
        # Layout
        max_range = self.sphere_radius * 1.2
        num_connections = len(connections)
        fig.update_layout(
            title=dict(
                text=f'Interactive Sensor Sphere | '
                     f'Sensors: {self.num_sensors} | '
                     f'Connections: {num_connections}',
                x=0.5,
                xanchor='center'
            ),
            scene=dict(
                xaxis=dict(range=[-max_range, max_range], title='X'),
                yaxis=dict(range=[-max_range, max_range], title='Y'),
                zaxis=dict(range=[-max_range, max_range], title='Z'),
                aspectmode='cube',
                camera=dict(eye=dict(x=1.5, y=1.5, z=1.5))
            ),
            showlegend=True,
            legend=dict(x=0.02, y=0.98),
            margin=dict(l=0, r=0, t=40, b=0),
            height=700
        )
        
        return fig, num_connections"""

    def create_figure(self, scanning_range, connection_range):
        """Create complete figure with current parameters, no axes visible."""
        fig = go.Figure()
        
        # Add sphere
        fig.add_trace(self._create_sphere_surface())
        
        # Add connections
        connections = self._calculate_connections(connection_range)
        for i, j in connections:
            line = self._create_connection_line(self.sensors[i], self.sensors[j])
            if line:
                fig.add_trace(line)
        
        # Add scanning circles
        for sensor in self.sensors:
            fig.add_trace(self._create_scanning_circle(sensor, scanning_range))
        
        # Add sensors
        positions = np.array([s['pos'] for s in self.sensors])
        fig.add_trace(go.Scatter3d(
            x=positions[:, 0],
            y=positions[:, 1],
            z=positions[:, 2],
            mode='markers',
            marker=dict(size=8, color='blue', line=dict(color='black', width=2)),
            name='Sensors',
            hovertemplate='Sensor<br>x: %{x:.2f}<br>y: %{y:.2f}<br>z: %{z:.2f}<extra></extra>'
        ))
        
        # Layout
        max_range = self.sphere_radius * 1.2
        num_connections = len(connections)
        fig.update_layout(
            title=dict(
                text=f'Interactive Sensor Sphere | '
                    f'Sensors: {self.num_sensors} | '
                    f'Connections: {num_connections}',
                x=0.5,
                xanchor='center'
            ),
            scene=dict(
                xaxis=dict(range=[-max_range, max_range], visible=False),
                yaxis=dict(range=[-max_range, max_range], visible=False),
                zaxis=dict(range=[-max_range, max_range], visible=False),
                aspectmode='cube',
                camera=dict(eye=dict(x=1.5, y=1.5, z=1.5)),
                bgcolor='rgba(0,0,0,0)'  # Transparent background
            ),
            showlegend=True,
            legend=dict(x=0.02, y=0.98),
            margin=dict(l=0, r=0, t=40, b=0),
            height=700
        )
        
        return fig, num_connections



# Create Dash app
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Initialize sphere
sphere = SensorSphere(num_sensors=15, sphere_radius=1.0)

# App layout
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("Interactive Sensor Sphere Visualization", className="text-center mb-4")
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='sphere-plot', style={'height': '700px'})
        ], width=12)
    ]),
    
    dbc.Row([
        dbc.Col([
            html.Label("Scanning Range (radians):", className="fw-bold"),
            dcc.Slider(
                id='scanning-range-slider',
                min=0.1,
                max=1.5,
                step=0.05,
                value=0.4,
                marks={i/10: f'{i/10:.1f}' for i in range(1, 16, 2)},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], width=12, className="mb-3")
    ]),
    
    dbc.Row([
        dbc.Col([
            html.Label("Connection Range (radians):", className="fw-bold"),
            dcc.Slider(
                id='connection-range-slider',
                min=0.1,
                max=2.0,
                step=0.05,
                value=0.8,
                marks={i/10: f'{i/10:.1f}' for i in range(2, 21, 4)},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], width=12, className="mb-3")
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Button(
                "Regenerate Sensors",
                id='regenerate-button',
                color="primary",
                size="lg",
                className="w-100"
            )
        ], width=12, className="mb-4")
    ]),
    
    dbc.Row([
        dbc.Col([
            html.Div(id='stats-output', className="text-center")
        ])
    ])
], fluid=True, className="p-4")


# Callbacks
@app.callback(
    [Output('sphere-plot', 'figure'),
     Output('stats-output', 'children')],
    [Input('scanning-range-slider', 'value'),
     Input('connection-range-slider', 'value'),
     Input('regenerate-button', 'n_clicks')]
)
def update_visualization(scanning_range, connection_range, n_clicks):
    # Regenerate sensors if button clicked
    if n_clicks:
        global sphere
        sphere = SensorSphere(num_sensors=15, sphere_radius=1.0)
    
    # Create figure
    fig, num_connections = sphere.create_figure(scanning_range, connection_range)
    
    # Stats
    stats = html.Div([
        html.H5("Statistics", className="mb-2"),
        html.P([
            html.Strong("Scanning Range: "), f"{scanning_range:.2f} radians", html.Br(),
            html.Strong("Connection Range: "), f"{connection_range:.2f} radians", html.Br(),
            html.Strong("Total Sensors: "), f"{sphere.num_sensors}", html.Br(),
            html.Strong("Active Connections: "), f"{num_connections}"
        ])
    ])
    
    return fig, stats


if __name__ == '__main__':
    print("Starting Interactive Sensor Sphere Visualization...")
    print("Open your browser and navigate to http://127.0.0.1:8050")
    print("\nControls:")
    print("- Use sliders to adjust scanning and connection ranges in real-time")
    print("- Click 'Regenerate Sensors' to create new random sensor positions")
    print("- Drag to rotate, scroll to zoom")
    app.run(debug=True)

