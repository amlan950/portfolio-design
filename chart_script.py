import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# Define the tables with better positioning and detailed fields
tables = [
    {
        "table": "Users", 
        "color": "#1FB8CD", 
        "fields": ["id (PK)", "username", "email", "hashed_pwd", "role", "created_date", "is_active"], 
        "x": 1, "y": 6,
        "type": "Main"
    },
    {
        "table": "Categories", 
        "color": "#1FB8CD", 
        "fields": ["id (PK)", "name", "description", "color_theme"], 
        "x": 1, "y": 4,
        "type": "Main"
    },
    {
        "table": "Projects", 
        "color": "#1FB8CD", 
        "fields": ["id (PK)", "title", "description", "category_id (FK)", "privacy_level", "created_date", "updated_date", "status", "featured_image", "github_url", "live_url"], 
        "x": 3, "y": 4,
        "type": "Main"
    },
    {
        "table": "Technologies", 
        "color": "#1FB8CD", 
        "fields": ["id (PK)", "name", "icon_url", "category"], 
        "x": 5, "y": 4,
        "type": "Main"
    },
    {
        "table": "ProjectTech", 
        "color": "#2E8B57", 
        "fields": ["project_id (FK)", "technology_id (FK)"], 
        "x": 4, "y": 4,
        "type": "Junction"
    },
    {
        "table": "Media", 
        "color": "#D2BA4C", 
        "fields": ["id (PK)", "project_id (FK)", "filename", "file_type", "file_size", "upload_date", "media_type"], 
        "x": 2, "y": 2,
        "type": "Media/Track"
    },
    {
        "table": "ProjectViews", 
        "color": "#D2BA4C", 
        "fields": ["id (PK)", "project_id (FK)", "viewer_ip", "view_date", "user_agent"], 
        "x": 4, "y": 2,
        "type": "Media/Track"
    }
]

# Define relationships with cardinality
relationships = [
    {"from": 1, "to": 2, "from_card": "1", "to_card": "N"},  # Categories -> Projects
    {"from": 2, "to": 4, "from_card": "1", "to_card": "N"},  # Projects -> ProjectTech
    {"from": 3, "to": 4, "from_card": "1", "to_card": "N"},  # Technologies -> ProjectTech
    {"from": 2, "to": 5, "from_card": "1", "to_card": "N"},  # Projects -> Media
    {"from": 2, "to": 6, "from_card": "1", "to_card": "N"}   # Projects -> ProjectViews
]

# Create the figure
fig = go.Figure()

# Add relationship lines with cardinality
for rel in relationships:
    from_table = tables[rel["from"]]
    to_table = tables[rel["to"]]
    
    # Add relationship line
    fig.add_trace(go.Scatter(
        x=[from_table["x"], to_table["x"]],
        y=[from_table["y"], to_table["y"]],
        mode='lines',
        line=dict(color='#5D878F', width=2),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Add cardinality labels at quarter points from each end
    quarter_x_from = from_table["x"] + 0.25 * (to_table["x"] - from_table["x"])
    quarter_y_from = from_table["y"] + 0.25 * (to_table["y"] - from_table["y"])
    quarter_x_to = to_table["x"] + 0.25 * (from_table["x"] - to_table["x"])
    quarter_y_to = to_table["y"] + 0.25 * (from_table["y"] - to_table["y"])
    
    # From cardinality
    fig.add_trace(go.Scatter(
        x=[quarter_x_from],
        y=[quarter_y_from],
        mode='text',
        text=rel["from_card"],
        textfont=dict(size=12, color='#5D878F', family='Arial Black'),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # To cardinality
    fig.add_trace(go.Scatter(
        x=[quarter_x_to],
        y=[quarter_y_to],
        mode='text',
        text=rel["to_card"],
        textfont=dict(size=12, color='#5D878F', family='Arial Black'),
        showlegend=False,
        hoverinfo='skip'
    ))

# Add table rectangles with field details
for i, table in enumerate(tables):
    # Create detailed hover text with all fields
    hover_text = f"<b>{table['table']} Table</b><br><br>"
    for field in table['fields']:
        hover_text += f"• {field}<br>"
    
    # Determine symbol for different table types
    if table['type'] == 'Main':
        symbol = 'square'
        legend_name = 'Main Tables'
    elif table['type'] == 'Junction':
        symbol = 'diamond'
        legend_name = 'Junction Tables'
    else:
        symbol = 'circle'
        legend_name = 'Media/Track Tables'
    
    # Show legend only for first occurrence of each type
    show_legend = False
    if table['type'] == 'Main' and i == 1:  # Categories is first main table
        show_legend = True
    elif table['type'] == 'Junction' and i == 4:  # ProjectTech is first junction table
        show_legend = True
    elif table['type'] == 'Media/Track' and i == 5:  # Media is first media/track table
        show_legend = True
    
    # Add table node with larger size and better text
    fig.add_trace(go.Scatter(
        x=[table["x"]],
        y=[table["y"]],
        mode='markers+text',
        marker=dict(
            color=table["color"],
            size=70,
            symbol=symbol,
            line=dict(width=3, color='white')
        ),
        text=table["table"],
        textposition='middle center',
        textfont=dict(size=12, color='white', family='Arial Black'),
        name=legend_name,
        legendgroup=table['type'],
        showlegend=show_legend,
        hovertext=hover_text,
        hoverinfo='text'
    ))

# Add field details below each table
for table in tables:
    # Show first 3 key fields below table name
    key_fields = [f for f in table['fields'][:3]]
    field_text = "<br>".join(key_fields)
    
    fig.add_trace(go.Scatter(
        x=[table["x"]],
        y=[table["y"] - 0.3],
        mode='text',
        text=field_text,
        textfont=dict(size=8, color='#333333'),
        showlegend=False,
        hoverinfo='skip'
    ))

# Add explanatory note for Users table
fig.add_trace(go.Scatter(
    x=[1],
    y=[5.5],
    mode='text',
    text='(Admin/Auth)',
    textfont=dict(size=9, color='#666666'),
    showlegend=False,
    hoverinfo='skip'
))

# Update layout
fig.update_layout(
    title='Portfolio DB Schema',
    xaxis=dict(
        showgrid=False,
        showticklabels=False,
        zeroline=False,
        range=[0, 6]
    ),
    yaxis=dict(
        showgrid=False,
        showticklabels=False,
        zeroline=False,
        range=[1, 7]
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    showlegend=True,
    legend=dict(
        orientation='h',
        yanchor='bottom',
        y=1.05,
        xanchor='center',
        x=0.5
    )
)

# Remove axes (without cliponaxis parameter)
fig.update_xaxes(visible=False)
fig.update_yaxes(visible=False)

# Save the chart
fig.write_image("database_schema.png", width=900, height=700)