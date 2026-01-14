from flask import Flask, render_template, request, send_file
#EXTRA FROM VIDEO START
import io
import base64
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
import matplotlib.pyplot as plt
import csv
#EXTRA FROM VIDEO END
from weather import get_current_weather
from waitress import serve
import pandas as pd
#app = Flask(__name__)
from flask import Flask, render_template, request, session, redirect, url_for, send_from_directory
import os
import tempfile
import pandas as pd
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource, HoverTool, FactorRange
from bokeh.palettes import Category20
from math import pi, cos, sin

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Temporary upload folder
UPLOAD_FOLDER = tempfile.mkdtemp()
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

# ---- Routes ----

@app.route('/')
@app.route('/index')
def index():
    files = session.get('files', [])
    return render_template('index.html', files=files)

@app.route('/upload', methods=['POST'])
def upload_file():
    files = session.get('files', [])
    error = None

    if 'file' not in request.files or request.files['file'].filename == '':
        error = "Please select a CSV file to upload."
        return render_template('index.html', files=files, error=error)

    file = request.files['file']
    filename = file.filename
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    if filename not in files:
        files.append(filename)
    session['files'] = files

    return render_template('index.html', files=files, error=None)

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(file_path):
        return "File not found", 404
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)

@app.route('/view/<filename>', methods=['GET', 'POST'])
def view_file(filename):
    error = None
    table_html = None
    bar_script = None
    bar_div = None
    pie_script = None
    pie_div = None
    scatter_script = None
    scatter_div = None
    line_script = None
    line_div = None

    # CSV file path
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        error = "File not found."
        return render_template('view.html', filename=filename, error=error)

    # Read CSV
    try:
        df = pd.read_csv(file_path)
        table_html = df.head(10).to_html(classes="table table-sm table-striped", index=False)
    except Exception as e:
        error = f"Failed to read CSV: {str(e)}"
        df = None

    # Generate Bokeh charts
    if df is not None and request.method == 'POST':
        column = request.form.get('column', '').strip()
        x_column = request.form.get('x_column', '').strip()
        y_column = request.form.get('y_column', '').strip()
        line_x_column = request.form.get('line_x_column', '').strip()
        line_y_column = request.form.get('line_y_column', '').strip()
        
        # === BAR & PIE CHARTS ===
        if column:
            if column not in df.columns:
                error = f"Bar/Pie chart column '{column}' not found in CSV."
            else:
                counts = df[column].value_counts()
                categories = [str(x) for x in counts.index]  # ensure strings
                values = counts.values.tolist()
                num_categories = len(categories)
                
                # Generate colors dynamically
                if num_categories <= 20:
                    colors = Category20[20][:num_categories]
                else:
                    # Generate colors for more than 20 categories
                    colors = [f"#{i:06x}" for i in range(0, 0xffffff, 0xffffff // num_categories)][:num_categories]
                
                # Calculate percentages
                percentages = [f"{(val/sum(values)*100):.1f}%" for val in values]
                
                # === BAR CHART ===
                bar_source = ColumnDataSource(data=dict(
                    x=categories, 
                    top=values,
                    category=categories,
                    count=values,
                    percentage=percentages
                ))

                bar_fig = figure(x_range=FactorRange(factors=categories), height=400,
                       title=f"Bar Chart of '{column}'",
                               toolbar_location="above")
                
                # Create the bars
                bars = bar_fig.vbar(x='x', top='top', width=0.9, source=bar_source,
                                   fill_color="steelblue", line_color="navy", alpha=0.7)
                
                # Add hover tooltip for bar chart
                bar_hover = HoverTool(
                    renderers=[bars],
                    tooltips=[
                        ("Category", "@category"),
                        ("Count", "@count"),
                        ("Percentage", "@percentage"),
                    ],
                    mode='mouse'
                )
                bar_fig.add_tools(bar_hover)
                
                bar_fig.xgrid.grid_line_color = None
                bar_fig.y_range.start = 0
                bar_fig.xaxis.major_label_orientation = 45

                bar_script, bar_div = components(bar_fig)
                
                # === PIE CHART ===
                # Calculate angles for pie chart
                start_angles = []
                end_angles = []
                cumsum = 0
                for val in values:
                    start_angles.append(cumsum)
                    cumsum += val/sum(values) * 2 * pi
                    end_angles.append(cumsum)
                
                pie_source = ColumnDataSource(data=dict(
                    categories=categories,
                    values=values,
                    percentages=percentages,
                    start_angle=start_angles,
                    end_angle=end_angles,
                    colors=colors
                ))

                pie_fig = figure(height=400, width=600, title=f"Pie Chart of '{column}'",
                               toolbar_location="above", tools="hover,save,pan,box_zoom,wheel_zoom,reset",
                               x_range=(-1.2, 1.2), y_range=(-1.2, 1.2))
                
                # Create pie wedges with much smaller radius
                wedges = pie_fig.wedge(x=0, y=0, radius=0.3,
                                     start_angle='start_angle', end_angle='end_angle',
                                     line_color="white", line_width=2,
                                     fill_color='colors', source=pie_source)
                
                # Calculate label positions (outside the pie)
                label_angles = []
                label_x = []
                label_y = []
                for i, val in enumerate(values):
                    # Calculate middle angle of each slice
                    mid_angle = (start_angles[i] + end_angles[i]) / 2
                    label_angles.append(mid_angle)
                    # Position labels outside the pie (radius + offset)
                    label_x.append(0.5 * cos(mid_angle))
                    label_y.append(0.5 * sin(mid_angle))
                
                # Add labels to the data source
                pie_source.data['label_x'] = label_x
                pie_source.data['label_y'] = label_y
                pie_source.data['label_text'] = [f"{cat}\n({val}, {percent})" for cat, val, percent in zip(categories, values, percentages)]
                
                # Create text labels
                labels = pie_fig.text(x='label_x', y='label_y', text='label_text',
                                    text_align='center', text_baseline='middle',
                                    text_font_size='10px', text_color='black',
                                    source=pie_source)
                
                # Add hover tooltip for pie chart
                pie_hover = HoverTool(
                    renderers=[wedges],
                    tooltips=[
                        ("Category", "@categories"),
                        ("Count", "@values"),
                        ("Percentage", "@percentages"),
                    ],
                    mode='mouse'
                )
                pie_fig.add_tools(pie_hover)
                
                # Style pie chart
                pie_fig.axis.visible = False
                pie_fig.grid.visible = False

                pie_script, pie_div = components(pie_fig)
        
        # === SCATTER PLOT ===
        # Check if user provided both X and Y column names
        if x_column and y_column:
            # Validate that both columns exist
            if x_column not in df.columns:
                error = f"X-axis column '{x_column}' not found in CSV."
            elif y_column not in df.columns:
                error = f"Y-axis column '{y_column}' not found in CSV."
            else:
                # Check if columns are numerical
                if not pd.api.types.is_numeric_dtype(df[x_column]):
                    error = f"X-axis column '{x_column}' is not numerical."
                elif not pd.api.types.is_numeric_dtype(df[y_column]):
                    error = f"Y-axis column '{y_column}' is not numerical."
                else:
                    x_col = x_column
                    y_col = y_column
                    
                    # Create scatter plot data source
                    scatter_source = ColumnDataSource(data=dict(
                        x=df[x_col].tolist(),
                        y=df[y_col].tolist(),
                        x_label=[str(x) for x in df[x_col].tolist()],
                        y_label=[str(y) for y in df[y_col].tolist()]
                    ))
                    
                    scatter_fig = figure(height=400, width=600, 
                                       title=f"Scatter Plot: {x_col} vs {y_col}",
                                       toolbar_location="above", 
                                       tools="save,pan,box_zoom,wheel_zoom,reset")
                    
                    # Create scatter points
                    scatter_points = scatter_fig.scatter(x='x', y='y', size=8, 
                                                       color="steelblue", 
                                                       alpha=0.6,
                                                       source=scatter_source)
                    
                    # Add custom hover tooltip for scatter plot
                    scatter_hover = HoverTool(
                        renderers=[scatter_points],
                        tooltips=[
                            (f"{x_col}", "@x_label"),
                            (f"{y_col}", "@y_label"),
                        ]
                    )
                    scatter_fig.add_tools(scatter_hover)
                    
                    # Style the scatter plot
                    scatter_fig.xaxis.axis_label = x_col
                    scatter_fig.yaxis.axis_label = y_col
                    scatter_fig.grid.visible = True
                    scatter_fig.grid.grid_line_alpha = 0.3
                    
                    scatter_script, scatter_div = components(scatter_fig)
        
        # === TIME SERIES GRAPH ===
        # Check if user provided both date and Y column names for time series
        if line_x_column and line_y_column:
            # Validate that both columns exist
            if line_x_column not in df.columns:
                error = f"Time series date column '{line_x_column}' not found in CSV."
            elif line_y_column not in df.columns:
                error = f"Time series Y-axis column '{line_y_column}' not found in CSV."
            else:
                # Check if Y column is numerical
                if not pd.api.types.is_numeric_dtype(df[line_y_column]):
                    error = f"Time series Y-axis column '{line_y_column}' is not numerical."
                else:
                    line_x_col = line_x_column
                    line_y_col = line_y_column
                    
                    try:
                        # Parse dates and sort by date
                        df[line_x_col] = pd.to_datetime(df[line_x_col])
                        sorted_df = df.sort_values(line_x_col)
                        
                        # Create time series data source
                        line_source = ColumnDataSource(data=dict(
                            x=sorted_df[line_x_col].tolist(),
                            y=sorted_df[line_y_col].tolist(),
                            x_label=[x.strftime('%Y-%m-%d') for x in sorted_df[line_x_col].tolist()],
                            y_label=[str(y) for y in sorted_df[line_y_col].tolist()]
                        ))
                        
                        line_fig = figure(height=400, width=700, 
                                        title=f"Time Series: {line_x_col} vs {line_y_col}",
                                        toolbar_location="above", 
                                        tools="save,pan,box_zoom,wheel_zoom,reset",
                                        x_axis_type='datetime')
                        
                        # Create time series line plot
                        line_plot = line_fig.line(x='x', y='y', 
                                                line_width=3, 
                                                line_color="steelblue",
                                                source=line_source)
                        
                        # Add circle markers on the line
                        line_points = line_fig.scatter(x='x', y='y', size=6, 
                                                     color="steelblue", 
                                                     alpha=0.8,
                                                     source=line_source)
                        
                        # Add custom hover tooltip for time series (only on data points)
                        line_hover = HoverTool(
                            renderers=[line_points],
                            tooltips=[
                                (f"{line_x_col}", "@x_label"),
                                (f"{line_y_col}", "@y_label"),
                            ]
                        )
                        line_fig.add_tools(line_hover)
                        
                        # Style the time series graph
                        line_fig.xaxis.axis_label = line_x_col
                        line_fig.yaxis.axis_label = line_y_col
                        line_fig.grid.visible = True
                        line_fig.grid.grid_line_alpha = 0.3
                        
                        # Format x-axis for better date display
                        from bokeh.models import DatetimeTickFormatter
                        line_fig.xaxis.formatter = DatetimeTickFormatter(days="%Y-%m-%d")
                        line_fig.xaxis.major_label_orientation = 45
                        
                        line_script, line_div = components(line_fig)
                        
                    except Exception as e:
                        error = f"Error parsing date column '{line_x_col}': {str(e)}. Please ensure the column contains valid dates in MM/DD/YYYY format (e.g., 01/15/2024)."

    return render_template('view.html',
                           filename=filename,
                           table_html=table_html,
                           error=error,
                           bar_script=bar_script,
                           bar_div=bar_div,
                           pie_script=pie_script,
                           pie_div=pie_div,
                           scatter_script=scatter_script,
                           scatter_div=scatter_div,
                           line_script=line_script,
                           line_div=line_div)



#OLD

@app.route('/home')
def home():
    return render_template("home.html")

@app.route('/stats')
def stats():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    return render_template('stats.html', rows=rows)



@app.route('/learnhome')
def learnhome():
    return render_template("learnhome.html")

@app.route('/central_basket')
def central_basket():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    return render_template('central_basket.html', rows=rows[-7:-2])

@app.route('/central_health')
def central_health():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    return render_template('central_health.html', rows=rows[-7:-2])

@app.route("/weather")
def get_weather():
    city=request.args.get("city")
    if not bool(city.strip()):
        city='Mysore'
    weather_data=get_current_weather(city)
    if not weather_data['cod']==200:
        return render_template("city-not-found.html")
    return render_template(
        "weather.html",
        title=weather_data["name"],
        status=weather_data["weather"][0]["description"].capitalize(),
        temp=f"{weather_data['main']['temp']:.1f}",
        feels_like=f"{weather_data['main']['feels_like']:.1f}"                                     
    )


@app.route("/scatter_data")
def scatter_data():
    return render_template("scatter_data.html")


@app.route('/scatterplot')
def scatterplot():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    print(x1)
    X=[int(x1), int(x2), int(x3), int(x4), int(x5)]
    Y=[int(y1), int(y2), int(y3), int(y4), int(y5)]
    plt.scatter(X, Y)
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('scatter.html', plot_data=img_base64)

@app.route('/barchart')
def barchart():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    print(x1)
    X=[str(x1), str(x2), str(x3), str(x4), str(x5)]
    Y=[int(y1), int(y2), int(y3), int(y4), int(y5)]
    plt.bar(X, Y)
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('bar.html', plot_data=img_base64)

@app.route("/bar_data")
def bar_data():
    return render_template("bar_data.html")

@app.route("/pie_data")
def pie_data():
    return render_template("pie_data.html")

@app.route('/piechart')
def piechart():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    print(x1)
    X=[str(x1), str(x2), str(x3), str(x4), str(x5)]
    Y=[int(y1), int(y2), int(y3), int(y4), int(y5)]
    plt.pie(Y, labels=X, autopct='%1.1f%%')
    plt.axis('equal')
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('pie.html', plot_data=img_base64)

@app.route("/line_data")
def line_data():
    return render_template("line_data.html")

@app.route('/linegraph')
def linegraph():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    print(x1)
    X=[str(x1), str(x2), str(x3), str(x4), str(x5)]
    Y=[int(y1), int(y2), int(y3), int(y4), int(y5)]
    plt.plot(X, Y, 'r-')
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('line.html', plot_data=img_base64)

@app.route("/regression_data")
def regression_data():
    return render_template("regression_data.html")

@app.route('/regressiongraph')
def regressiongraph():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    x6=request.args.get("x6")
    x7=request.args.get("x7")
    x8=request.args.get("x8")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    y6=request.args.get("y6")
    y7=request.args.get("y7")
    y8=request.args.get("y8")
    print(x1)
    import numpy as np
    X=[int(x1), int(x2), int(x3), int(x4), int(x5), int(x6), int(x7)]
    Y=[int(y1), int(y2), int(y3), int(y4), int(y5), int(y6), int(y7)]
    X=np.array(X).reshape(7, 1)
    Y=np.array(Y).reshape((7,))
    print(X)
    print(Y)
    from sklearn.linear_model import LinearRegression
    linreg=LinearRegression().fit(X, Y)
    plt.scatter(X, Y, marker='o', s=50, alpha=0.8)
    #print(int(linreg.coef_))
    #print(linreg.intercept_)
    plt.plot(X, linreg.coef_*X + linreg.intercept_, 'r-')
    plt.title("Least Squares Linear Regression")
    plt.scatter(float(x8), float(linreg.coef_)*float(x8) + linreg.intercept_, c="red", label="Your Point Predicted")
    plt.xlabel("Feature value (x)")
    plt.ylabel("Target value (y)")
    plt.legend()
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('regression.html', plot_data=img_base64)

@app.route("/classification_data")
def classification_data():
    return render_template("classification_data.html")

@app.route('/classificationgraph')
def classificationgraph():
    x1=request.args.get("x1")
    x2=request.args.get("x2")
    x3=request.args.get("x3")
    x4=request.args.get("x4")
    x5=request.args.get("x5")
    x6=request.args.get("x6")
    x7=request.args.get("x7")
    x8=request.args.get("x8")
    x9=request.args.get("x9")
    x10=request.args.get("x10")
    x11=request.args.get("x11")
    y1=request.args.get("y1")
    y2=request.args.get("y2")
    y3=request.args.get("y3")
    y4=request.args.get("y4")
    y5=request.args.get("y5")
    y6=request.args.get("y6")
    y7=request.args.get("y7")
    y8=request.args.get("y8")
    y9=request.args.get("y9")
    y10=request.args.get("y10")
    y11=request.args.get("y11")
    print(x1)
    X1=[int(x1), int(x2), int(x3), int(x4), int(x5)]
    Y1=[int(y1), int(y2), int(y3), int(y4), int(y5)]
    X2=[int(x6), int(x7), int(x8), int(x9), int(x10)]
    Y2=[int(y6), int(y7), int(y8), int(y9), int(y10)]
    X3=[[int(x11)]]
    Y3=[[int(y11)]]
    plt.scatter(X1, Y1, marker='o', c="red", alpha=0.7, label="Class 1")
    plt.scatter(X2, Y2, marker='o', c="green", alpha=0.7, label="Class 2")
    plt.scatter(X3, Y3, marker='x', c="blue", alpha=0.7, label="Your Point")
    import numpy as np
    X=np.array([[int(x1), int(y1)],[int(x2), int(y2)],[int(x3), int(y3)],[int(x4), int(y4)],[int(x5), int(y5)],
                [int(x6), int(y6)],[int(x7), int(y7)],[int(x8), int(y8)],[int(x9), int(y9)],[int(x10), int(y10)]])
    Y=[1,1,1,1,1,2,2,2,2,2]
    from sklearn.neighbors import KNeighborsClassifier
    classifier = KNeighborsClassifier(n_neighbors=3)
    classifier.fit(X, Y)
    pred=int(classifier.predict(np.array([int(x11), int(y11)]).reshape(1, -1))[0])
    plt.title("Classification")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    fig=plt.gcf()
    canvas=FigureCanvas(fig)
    img_bytes = io.BytesIO()
    fig.savefig(img_bytes, format='png')
    img_bytes.seek(0) 
    img_base64 = base64.b64encode(img_bytes.getvalue()).decode('utf-8')
    plt.close(fig)
    return render_template('classification.html', plot_data=img_base64, prediction=pred)

if __name__=="__main__":
    serve(app, host="0.0.0.0", port=8000)