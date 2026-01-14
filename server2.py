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
import numpy as np
from scipy.stats import linregress
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from bokeh.models import ColumnDataSource, HoverTool
from bokeh.palettes import Category20
from scipy import stats
from sklearn.metrics import r2_score, accuracy_score
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Temporary upload folder
UPLOAD_FOLDER = tempfile.mkdtemp()
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

#Routes

@app.route('/index')
def index():
    files = session.get('files', [])
    return render_template('index.html', files=files)

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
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
    except Exception as e:
        error = f"CSV upload error: {e}"

    return render_template('index.html', files=files, error=error)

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
    hist_script = None
    hist_div = None
    reg_div = None
    reg_script = None
    knn_div = None
    knn_script = None
    knn_predicted_class = None
    mean = None
    median = None
    mode = None
    r2 = None
    accuracy = None
    central_error = None
    bar_error = None
    scatter_error = None
    time_error = None
    hist_error = None
    reg_error = None
    classification_error = None
    charts_generated = None
    nb_accuracy = None
    dt_accuracy = None
    svm_accuracy = None
    accuracy_error = None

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
        charts_generated=True
        column = request.form.get('column', '').strip()
        x_column = request.form.get('x_column', '').strip()
        y_column = request.form.get('y_column', '').strip()
        line_x_column = request.form.get('line_x_column', '').strip()
        line_y_column = request.form.get('line_y_column', '').strip()
        hist = request.form.get('hist', '').strip()
        reg_x_column = request.form.get('reg_x_column', '').strip()
        reg_y_column = request.form.get('reg_y_column', '').strip()
        knn_column = request.form.get('knn_column', '').strip()
        knn_x = request.form.get('knn_x', '').strip()
        knn_y = request.form.get('knn_y', '').strip()
        central = request.form.get('central').strip()

        # Central Tendencies
        try:
            if central:
                if central not in df.columns:
                    central_error = f"Central Tendency column '{central}' not found in CSV."
                else:
                    # Check if columns are numerical
                    if not pd.api.types.is_numeric_dtype(df[central]):
                        central_error = f"Central Tendency column '{central}' is not numerical."
                    else:
                        mean = round(np.mean(df[central]), 2)
                        median = round(np.median(df[central]), 2)
                        mode = round(stats.mode(df[central])[0], 2)
        except Exception as e:
            central_error=f"Error (Could not calculate central tendencies): {e}"




        # Bar and Pie Charts
        if column:
            try:
                if column not in df.columns:
                    bar_error = f"Bar/Pie chart column '{column}' not found in CSV."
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
                    
                    # Bar Chart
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
                    
                    # Pie Chart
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
                    
                    # Create pie wedges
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

            except Exception as e:
                bar_error=f"Couldn't generate Bar and Pie Charts: {e}"
        
        
        # Scatter Plot
        # Check if user provided both X and Y column names
        if x_column and y_column:
            try:
                # Validate that both columns exist
                if x_column not in df.columns:
                    scatter_error = f"X-axis column '{x_column}' not found in CSV."
                elif y_column not in df.columns:
                    scatter_error = f"Y-axis column '{y_column}' not found in CSV."
                else:
                    # Check if columns are numerical
                    if not pd.api.types.is_numeric_dtype(df[x_column]):
                        scatter_error = f"X-axis column '{x_column}' is not numerical."
                    elif not pd.api.types.is_numeric_dtype(df[y_column]):
                        scatter_error = f"Y-axis column '{y_column}' is not numerical."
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
            except Exception as e:
                scatter_error=f"Couldn't generate scatter plot: {e}"
        
        # Time Series Graph
        # Check if user provided both date and Y column names for time series
        try:
            if line_x_column and line_y_column:
                # Validate that both columns exist
                if line_x_column not in df.columns:
                    time_error = f"Time series date column '{line_x_column}' not found in CSV."
                elif line_y_column not in df.columns:
                    time_error = f"Time series Y-axis column '{line_y_column}' not found in CSV."
                else:
                    # Check if Y column is numerical
                    if not pd.api.types.is_numeric_dtype(df[line_y_column]):
                        time_error = f"Time series Y-axis column '{line_y_column}' is not numerical."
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
                            time_error = f"Error parsing date column '{line_x_col}': {str(e)}. Please ensure the column contains valid dates in MM/DD/YYYY format (e.g., 01/15/2024)."
        except Exception as e:
            time_error=f"Could not generate time-series graph: {e}"
            
        #Histogram
        try:
            if hist:
                if hist not in df.columns:
                    hist_error = f"Numerical column '{hist}' not found in csv file"
                else:
                    if not pd.api.types.is_numeric_dtype(df[hist]):
                        hist_error = f"Column '{hist}' is not numerical."
                    else:
                        hist_fig=figure(
                            title=f"Histogram of {hist}",
                            toolbar_location="above",
                            x_axis_label=hist,
                            y_axis_label="Frequency",
                            height=400,
                            width=700
                        )
                        hist_data, edges=np.histogram(df[hist])
                        r = hist_fig.quad(
                            top=hist_data,
                            bottom=0,
                            left=edges[:-1],
                            right=edges[1:],
                            fill_color="skyblue",
                            line_color="white"
                        )
                        hover = HoverTool(
                            renderers=[r],
                            tooltips=[
                                ("Range", "@left{0.00} - @right{0.00}"),   # show bin edges
                                ("Count", "@top")                           # show frequency
                            ]
                        )
                        hist_fig.add_tools(hover)

                        # Add the data as a ColumnDataSource so hover works
                        
                        source = ColumnDataSource(data=dict(
                            left=edges[:-1],
                            right=edges[1:],
                            top=hist_data
                        ))
                        hist_fig.renderers[0].data_source = source  # bind data source
                        hist_script, hist_div = components(hist_fig)
        except Exception as e:
            hist_error=f"Could not generate histogram: {e}"

        #Regression
        try:
            if reg_x_column and reg_y_column:
                # Validate that both columns exist
                if reg_x_column not in df.columns:
                    reg_error = f"Regression X Column '{reg_x_column}' not found in CSV."
                elif reg_y_column not in df.columns:
                    reg_error = f"Regression Y Column '{reg_y_column}' not found in CSV."
                else:
                    # Check if Y column is numerical
                    if not pd.api.types.is_numeric_dtype(df[reg_x_column]):
                        reg_error = f"Regression Y-axis column '{reg_x_column}' is not numerical."
                    elif not pd.api.types.is_numeric_dtype(df[reg_y_column]):
                        reg_error = f"Y-axis column '{reg_y_column}' is not numerical."
                    else:
                        # Prepare and sort data by X for stability
                        df_sorted = df[[reg_x_column, reg_y_column]].dropna().sort_values(by=reg_x_column)
                        x = df_sorted[reg_x_column].to_numpy()
                        y = df_sorted[reg_y_column].to_numpy()

                        # Perform linear regression
                        res = linregress(x, y)
                        y_regress = res.slope * x + res.intercept
                        r2 = r2_score(y.tolist(), y_regress.tolist())

                        # Shared data source for scatter
                        source_scatter = ColumnDataSource(data=dict(
                            x=x.tolist(),
                            y=y.tolist()
                        ))

                        # Separate data source for regression line
                        source_line = ColumnDataSource(data=dict(
                            x=x.tolist(),
                            y_pred=y_regress.tolist()
                        ))

                        # Build Bokeh figure
                        p = figure(
                        title=f"Regression: {reg_y_column} vs {reg_x_column}",
                            x_axis_label=reg_x_column,
                            y_axis_label=reg_y_column,
                            toolbar_location="above",
                            height=400,
                            width=700,
                            tools="pan,wheel_zoom,box_zoom,reset,save"
                        )

                        # Scatter points (actual data)
                        scatter = p.circle(
                            'x', 'y', size=8, color="steelblue",
                            alpha=0.6, legend_label="Actual Data", source=source_scatter
                        )

                        # Regression line (predicted)
                        line = p.line(
                            'x', 'y_pred', color="red", line_width=2,
                            legend_label="Regression Line", source=source_line
                        )

                        # Hover for scatter (actual points)
                        hover_scatter = HoverTool(
                            renderers=[scatter],
                            tooltips=[
                                (f"{reg_x_column}", "@x"),
                                (f"{reg_y_column}", "@y")
                            ],
                            mode='mouse'
                        )

                        # Hover for regression line (predicted values)
                        hover_line = HoverTool(
                            renderers=[line],
                            tooltips=[
                                (f"Predicted {reg_y_column}", "@y_pred{0.00}"),
                                (f"{reg_x_column}", "@x{0.00}")
                            ],
                            mode='mouse',          # hover works across vertical slices
                            line_policy='interp',  # interpolate between points for smooth hover
                            point_policy='snap_to_data'
                        )

                        # Add both hover tools
                        p.add_tools(hover_scatter)
                        p.add_tools(hover_line)

                        # Let hover tools be active
                        p.toolbar.active_inspect = [hover_scatter, hover_line]

            
                        # Style legend
                        p.legend.location = "top_left"
                        p.legend.click_policy = "hide"

                        reg_script, reg_div = components(p)
        except Exception as e:
            reg_error=f"Could not generate regression plot: {e}"

        #Classification
        try:
            if reg_x_column and reg_y_column and knn_column and knn_x and knn_y:
                if (reg_x_column not in df.columns or reg_y_column not in df.columns or knn_column not in df.columns):
                    classification_error = f"KNN columns not found in CSV."
                elif not pd.api.types.is_numeric_dtype(df[reg_x_column]):
                    classification_error = f"Classification X-axis column '{reg_x_column}' is not numerical."
                elif not pd.api.types.is_numeric_dtype(df[reg_y_column]):
                    classification_error = f"Classifcation Y-axis column '{reg_y_column}' is not numerical."
                else:
                    data = df[[reg_x_column, reg_y_column, knn_column]].dropna()
                    # Encode labels
                    le = LabelEncoder()
                    data['label'] = le.fit_transform(data[knn_column])

                    X = data[[reg_x_column, reg_y_column]].values
                    y = data['label'].values

                    try:
                        k=5
                        mod = KNeighborsClassifier(n_neighbors=k)
                        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=2)
                        mod.fit(X_train, y_train)
                        y_pred=mod.predict(X_test)
                        accuracy = accuracy_score(y_test, y_pred)

                    except Exception as e:
                        classification_error = f"KNN error (Couldn't Generate Accuarcy Score): {e}"

                    try:
                        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=2)

                        nb = GaussianNB()
                        nb.fit(X_train, y_train)
                        y_pred_nb = nb.predict(X_test)
                        nb_accuracy = accuracy_score(y_test, y_pred_nb)

                        dt = DecisionTreeClassifier(
                            max_depth=3,
                            random_state=42
                        )
                        dt.fit(X_train, y_train)
                        y_pred_dt = dt.predict(X_test)
                        dt_accuracy = accuracy_score(y_test, y_pred_dt)

                        svm = Pipeline([
                            ("scaler", StandardScaler()),
                            ("svm", SVC(kernel="rbf", C=1.0, gamma="scale"))
                        ])
                        svm.fit(X_train, y_train)
                        y_pred_svm = svm.predict(X_test)
                        svm_accuracy = accuracy_score(y_test, y_pred_svm)

                    except Exception as e:
                        accuracy_error = f"Classification error (Couldn't Generate Accuarcy Scores): {e}"



                    try:
                        k = 5
                        model = KNeighborsClassifier(n_neighbors=k)
                        model.fit(X, y)

                        # Predict user point if provided
                        px = float(knn_x)
                        py = float(knn_y)

                        if px is not None and py is not None:
                            pred_label = model.predict([[px, py]])[0]
                            knn_predicted_class = le.inverse_transform([pred_label])[0]

                        # Plot with Bokeh
                        p = figure(
                            title=f"KNN Classification for {reg_x_column} and {reg_y_column} (k={k})",
                            x_axis_label=reg_x_column,
                            y_axis_label=reg_y_column,
                            toolbar_location="above",
                            width=700, height=400,
                            tools="pan,wheel_zoom,box_zoom,reset,save"
                        )

                        

                        hover = HoverTool(
                            tooltips=[
                                (f"{reg_x_column}", "@x"),
                                (f"{reg_y_column}", "@y"),
                                ("Class", "@label")
                            ]
                        )
                        p.add_tools(hover)

                        # Assign a color to each class
                        unique_labels = np.unique(y)
                        palette = Category20[max(3, min(len(unique_labels), 20))]

                        for i, label in enumerate(unique_labels):
                            subset = data[data['label'] == label]
                            source = ColumnDataSource(data=dict(
                                x=subset[reg_x_column],
                                y=subset[reg_y_column],
                                label=[le.inverse_transform([label])[0]] * len(subset)
                            ))
                            p.scatter(
                                'x', 'y',
                                marker="circle",  # specify the shape
                                size=8, alpha=0.6,
                                fill_color=palette[i % len(palette)],
                                line_color="black",
                                legend_label=str(le.inverse_transform([label])[0]),
                                source=source
                            )

                        # Plot the query point
                        if px is not None and py is not None:
                            p.scatter(
                            [px], [py],
                            marker="x",
                            size=18,
                            line_color="black",
                            fill_color=None,
                            line_width=3,
                            legend_label=f"Predicted → {knn_predicted_class}"
                        )

                        p.legend.location = "top_left"
                        p.legend.click_policy = "hide"

                        knn_script, knn_div = components(p)

                    except Exception as e:
                        classification_error = f"KNN error: {e}"
        except Exception as e:
            classification_error = f"Could not generate classification plot {e}"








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
                           line_div=line_div,
                           hist_script=hist_script,
                           hist_div=hist_div,
                           reg_script=reg_script,
                           reg_div=reg_div,
                           knn_script=knn_script,
                           knn_div=knn_div,
                           knn_predicted_class=knn_predicted_class,
                           mean=mean,
                           median=median,
                           mode=mode,
                           r2=r2,
                           accuracy=accuracy,
                           central_error=central_error,
                           bar_error=bar_error,
                           scatter_error=scatter_error,
                           time_error=time_error,
                           hist_error=hist_error,
                           reg_error=reg_error,
                           classification_error=classification_error,
                           charts_generated=charts_generated,
                           nb_accuracy=nb_accuracy,
                           dt_accuracy=dt_accuracy,
                           svm_accuracy=svm_accuracy,
                           accuracy_error=accuracy_error)



#OLD
@app.route('/')
@app.route('/home')
def home():
    return render_template("home.html")

@app.route('/regression_classification', methods=['GET', 'POST'])
def regression_classification():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]

    error = None
    reg_script = reg_div = None
    knn_script = knn_div = None
    knn_predicted_class = None

    if request.method == 'POST':
        try:
            reg_x = request.form.get('reg_x', '').strip()
            reg_y = request.form.get('reg_y', '').strip()
            categories = request.form.get('categories', '').strip()
        except Exception as e:
            error = f"Could not remove whitespace: {e}"

        try:
            try:
                reg_x_vals = [float(x.strip()) for x in reg_x.split(',') if x.strip()]
            except Exception as e:
                raise ValueError("Please enter comma-seperated numeric data for X")
            try:
                reg_y_vals = [float(y.strip()) for y in reg_y.split(',') if y.strip()]
            except Exception as e:
                raise ValueError("Please enter comma-seperated numeric data for Y")
            try:
                knn_vals = [s.strip() for s in categories.split(',') if s.strip()]
            except Exception as e:
                raise ValueError("Please enter comma-seperated numeric data for the categories")

            if not reg_x_vals or not reg_y_vals:
                raise ValueError("Please enter numeric data for both X and Y.")
            if len(reg_x_vals) != len(reg_y_vals):
                raise ValueError("X and Y must have the same number of elements.")
            if len(knn_vals) != len(reg_x_vals):
                raise ValueError("The number of categories must match the lengths of X and Y. (Ensure your categories are numeric and comma-seperated)")
        except Exception as e:
            error = str(e)
            return render_template('regression_classification.html', rows=rows[-12:-2], error=error)

        # Regression
        try:
            res = linregress(reg_x_vals, reg_y_vals)
            y_pred = [res.slope * x + res.intercept for x in reg_x_vals]

            source_scatter = ColumnDataSource(data=dict(x=reg_x_vals, y=reg_y_vals))
            source_line = ColumnDataSource(data=dict(x=reg_x_vals, y_pred=y_pred))

            p_reg = figure(
                title="Linear Regression",
                x_axis_label="X Values",
                y_axis_label="Y Values",
                width=700, height=400,
                tools="pan,wheel_zoom,box_zoom,reset,save"
            )
            scatter = p_reg.circle('x', 'y', size=8, color="steelblue", alpha=0.6, legend_label="Data Points", source=source_scatter)
            line = p_reg.line('x', 'y_pred', color="red", line_width=2, legend_label="Regression Line", source=source_line)

            hover_scatter = HoverTool(renderers=[scatter], tooltips=[("X", "@x"), ("Y", "@y")])
            hover_line = HoverTool(renderers=[line], tooltips=[("Predicted Y", "@y_pred{0.00}")])
            p_reg.add_tools(hover_scatter, hover_line)
            p_reg.legend.location = "top_left"

            reg_script, reg_div = components(p_reg)
        except Exception as e:
            error = f"Regression error: {e}"

        # KNN Classification
        try:
            df = pd.DataFrame({'X': reg_x_vals, 'Y': reg_y_vals, 'Label': knn_vals})
            le = LabelEncoder()
            df['LabelEnc'] = le.fit_transform(df['Label'])

            X = df[['X', 'Y']].values
            y = df['LabelEnc'].values

            model = KNeighborsClassifier(n_neighbors=2)
            model.fit(X, y)

            # Predict a test point (center of data)
            px = 2
            py = 3
            pred_label = model.predict([[px, py]])[0]
            knn_predicted_class = le.inverse_transform([pred_label])[0]

            p_knn = figure(
                title=f"KNN Classification (k=2), Predicting point (2, 3)",
                x_axis_label="X",
                y_axis_label="Y",
                width=700, height=400,
                tools="pan,wheel_zoom,box_zoom,reset,save"
            )

            palette = Category20[max(3, min(len(df['LabelEnc'].unique()), 20))]

            renderers = []  # store scatter renderers for hover
            for i, label in enumerate(df['LabelEnc'].unique()):
                subset = df[df['LabelEnc'] == label]
                src = ColumnDataSource(subset)
                scatter = p_knn.scatter(
                    'X', 'Y', source=src,
                    color=palette[i % len(palette)],
                    size=8, alpha=0.6,
                    legend_label=le.inverse_transform([label])[0]
                )
                renderers.append(scatter)

            # Predicted point
            pred_source = ColumnDataSource(data=dict(
                X=[px], Y=[py], Label=[f"Predicted: {knn_predicted_class}"]
            ))
            pred_scatter = p_knn.scatter(
                'X', 'Y', source=pred_source,
                marker="x", size=15, line_color="black",
                legend_label=f"Predicted: {knn_predicted_class}"
            )
            renderers.append(pred_scatter)

            #  Add hover tooltips
            hover = HoverTool(
                renderers=renderers,
                tooltips=[
                    ("X", "@X{0.0}"),
                    ("Y", "@Y{0.0}"),
                    ("Label", "@Label")
                ]
            )
            p_knn.add_tools(hover)

            p_knn.legend.location = "top_left"
            p_knn.legend.title = "Class"

            knn_script, knn_div = components(p_knn)

        except Exception as e:
            error = f"KNN error: {e}"

    return render_template('regression_classification.html',
                           rows=rows[-12:-2],
                           reg_script=reg_script, reg_div=reg_div,
                           knn_script=knn_script, knn_div=knn_div,
                           knn_predicted_class=knn_predicted_class,
                           error=error)


@app.route('/player_stats')
def player_stats():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    return render_template('player_stats.html', rows=rows)



@app.route('/learnhome')
def learnhome():
    return render_template("learnhome.html")

@app.route('/central_basket', methods=['GET', 'POST'])
def central_basket():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    mean=None
    median=None
    mode=None
    data=None
    error=None
    if request.method=='POST':
        raw_data = request.form.get('cent', '').strip()
        try:
            # Split by comma and convert to floats safely
            data = [float(item.strip()) for item in raw_data.split(',') if item.strip() != '']

            if not data:
                raise ValueError("No valid numeric data found.")
        
            data = [float(item) for item in data]
            mean = round(np.mean(data), 2)
            median=round(np.median(data), 2)
            mode=round(stats.mode(data)[0], 2)
        except ValueError:
            error = "Please enter a valid list of comma-separated numbers (e.g. 1, 2, 3, 4)."
            data = None
        except Exception as e:
            error = f"Unexpected error: {e}"
            data = None


    return render_template('central_basket.html',
                           rows=rows[-7:-2],
                           mean=mean,
                           median=median,
                           mode=mode,
                           data=data,
                           error=error)

@app.route('/central_health', methods=['GET', 'POST'])
def central_health():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]
    error=None
    bar_div=None
    bar_script=None
    pie_div=None
    pie_script=None
    bar_names = request.form.get('bar_names', '').strip()
    bar_values = request.form.get('bar_values', '').strip()
# Bar and Pie Charts
    if request.method=='POST':
        try:
            # Split by comma and convert to floats safely
            try:
                categories = [str(item.strip()) for item in bar_names.split(',') if item.strip() != '']
            except:
                raise ValueError("Enter Valid Comma-Separted Categories")
            try:
                values = [float(item.strip()) for item in bar_values.split(',') if item.strip() != '']
            except:
                raise ValueError("Enter Numeric Comma-Separted Values")


            if not categories:
                raise ValueError("No valid categorical data found.")
            if not values:
                raise ValueError("No valid numerical data found.")
            if len(categories)!=len(values):
                raise ValueError("Categories and Values must have same number of elements")
        
        
        except Exception as e:
            error = f"{e}"
            values=None
            categories=None
            return render_template('central_health.html',
                           rows=rows[-7:-2],
                           bar_script=bar_script,
                           bar_div=bar_div,
                           pie_script=pie_script,
                           pie_div=pie_div,
                           error=error)

        
        
        try:
            num_categories = len(categories)
                    
            # Generate colors dynamically
            if num_categories <= 20:
                colors = Category20[20][:num_categories]
            else:
                        # Generate colors for more than 20 categories
                colors = [f"#{i:06x}" for i in range(0, 0xffffff, 0xffffff // num_categories)][:num_categories]
                    
                    # Calculate percentages
            percentages = [f"{(val/sum(values)*100):.1f}%" for val in values]
                    
            # Bar Chart
            bar_source = ColumnDataSource(data=dict(
                x=categories, 
                top=values,
                category=categories,
                count=values,
                percentage=percentages
            ))

            bar_fig = figure(x_range=FactorRange(factors=categories), height=400,
                title=f"Bar Chart",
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

        except Exception as e:
            error = f"Could not generate bar chart: {e}"
                
        # Pie Chart
        try:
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

            pie_fig = figure(height=400, width=600, title=f"Pie Chart",
                            toolbar_location="above", tools="hover,save,pan,box_zoom,wheel_zoom,reset",
                            x_range=(-1.2, 1.2), y_range=(-1.2, 1.2))
                    
            # Create pie wedges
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
        
        except Exception as e:
            error=f"Could not generate pie chart: {e}"
    return render_template('central_health.html',
                           rows=rows[-7:-2],
                           bar_script=bar_script,
                           bar_div=bar_div,
                           pie_script=pie_script,
                           pie_div=pie_div,
                           error=error)

@app.route("/scatter_line_hist", methods=['GET', 'POST'])
def scatter_line_hist():
    with open('static/data/lebron.csv', mode='r') as file:
        reader = csv.DictReader(file)
        rows = [row for row in reader]

    error = None
    scatter_div = scatter_script = None
    line_div = line_script = None
    hist_div = hist_script = None
    x = None
    y = None

    #x = request.form.get('scatter_x', '').strip()
    #y = request.form.get('scatter_y', '').strip()

    if request.method == 'POST':
        try:
            x = request.form.get('scatter_x', '').strip()
            y = request.form.get('scatter_y', '').strip()
            try:
                x_vals = [float(item.strip()) for item in x.split(',') if item.strip()]
            except:
                raise ValueError("Enter Numeric Comma-Seperated Data for X")
            try:
                y_vals = [float(item.strip()) for item in y.split(',') if item.strip()]
            except:
                raise ValueError("Enter Numeric Comma-Seperated Data for Y")

            if not x_vals or not y_vals:
                raise ValueError("Both X and Y values are required.")
            if len(x_vals) != len(y_vals):
                raise ValueError("X and Y must have the same number of elements.")

        except Exception as e:
            error = str(e)
            x_vals, y_vals = [], []
        

        if not error:
            try:
                # Scatter Plot
                scatter_source = ColumnDataSource(data=dict(
                    x=x_vals,
                    y=y_vals,
                    x_label=[str(xv) for xv in x_vals],
                    y_label=[str(yv) for yv in y_vals]
                ))

                scatter_fig = figure(
                    height=400, width=600,
                    title="Scatter Plot",
                    toolbar_location="above",
                    tools="save,pan,box_zoom,wheel_zoom,reset"
                )

                points = scatter_fig.scatter(
                    x='x', y='y', size=8,
                    color="steelblue", alpha=0.6,
                    source=scatter_source
                )

                hover = HoverTool(
                    renderers=[points],
                    tooltips=[("X", "@x_label"), ("Y", "@y_label")]
                )
                scatter_fig.add_tools(hover)

                scatter_fig.xaxis.axis_label = 'X'
                scatter_fig.yaxis.axis_label = 'Y'
                scatter_fig.grid.grid_line_alpha = 0.3
                scatter_script, scatter_div = components(scatter_fig)
            except Exception as e:
                error=f"Couldn't generate scatter plot: {e}"

            # Line Graph
            try:
                sorted_pairs = sorted(zip(x_vals, y_vals))
                sorted_x, sorted_y = zip(*sorted_pairs)

                line_source = ColumnDataSource(data=dict(
                    x=sorted_x,
                    y=sorted_y,
                    x_label=[str(xv) for xv in sorted_x],
                    y_label=[str(yv) for yv in sorted_y]
                ))

                line_fig = figure(
                    height=400, width=700,
                    title="Line Graph",
                    toolbar_location="above",
                    tools="save,pan,box_zoom,wheel_zoom,reset"
                )
                line_fig.line(x='x', y='y', line_width=3, line_color="steelblue", source=line_source)
                line_points=line_fig.circle(x='x', y='y', size=6, color="steelblue", source=line_source)
                # Add custom hover tooltip for time series (only on data points)
                line_hover = HoverTool(
                    renderers=[line_points],
                    tooltips=[
                        (f"X", "@x_label"),
                        (f"Y", "@y_label"),
                    ]
                )
                line_fig.add_tools(line_hover)
                            

                line_fig.xaxis.axis_label = 'X'
                line_fig.yaxis.axis_label = 'Y'
                line_fig.grid.grid_line_alpha = 0.3
                line_script, line_div = components(line_fig)
            except Exception as e:
                error=f"Could not generate line graph: {e}"

            # Histogram
            try:
                hist_data, edges = np.histogram(x_vals, bins='auto')
                hist_fig = figure(
                    title="Histogram of X",
                    toolbar_location="above",
                    x_axis_label='X',
                    y_axis_label="Frequency",
                    height=400, width=700
                )
                r=hist_fig.quad(top=hist_data, bottom=0, left=edges[:-1], right=edges[1:],
                            fill_color="skyblue", line_color="white")
                hist_fig.grid.grid_line_alpha = 0.3
                hover = HoverTool(
                    renderers=[r],
                    tooltips=[
                        ("Range", "@left{0.00} - @right{0.00}"),   # show bin edges
                        ("Count", "@top")                           # show frequency
                    ]
                )
                hist_fig.add_tools(hover)

                # Add the data as a ColumnDataSource so hover works
                        
                source = ColumnDataSource(data=dict(
                    left=edges[:-1],
                    right=edges[1:],
                    top=hist_data
                ))
                hist_fig.renderers[0].data_source = source  # bind data source
                hist_script, hist_div = components(hist_fig)
            except Exception as e:
                error=f"Could not generate histogram: {e}"

    return render_template(
        "scatter_line_hist.html",
        rows=rows[-12:-2],
        scatter_div=scatter_div, scatter_script=scatter_script,
        line_div=line_div, line_script=line_script,
        hist_div=hist_div, hist_script=hist_script,
        error=error
    )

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

from quizgenerator import QUESTION_TYPES
import random

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    question=None
    answer=None
    qtype=None
    user_answer=None
    is_correct=None
    correct_answer=None
    quiz_error=None
    qtype = random.choice(list(QUESTION_TYPES.keys()))
    
    question, answer = QUESTION_TYPES[qtype]()
    if request.method=='POST':
        try:
            
            correct_answer = request.form.get("correct_answer", "").strip()
            user_answer = request.form.get("user_answer", "").strip()

            is_correct = False

            try:
                # Numeric Check(rounded to 2 decimals)
                # Check if both answers can be converted to float
                user_num = round(float(user_answer), 2)
                correct_num = round(float(correct_answer), 2)
                is_correct = (user_num == correct_num)

            except Exception:
                # Text Check
                is_correct = (user_answer.lower() == correct_answer.lower())
        except Exception as e:
            quiz_error = f"Error with Quiz Generation: {e}"

    return render_template(
        "quiz.html",
        question=question,
        answer=answer,
        qtype=qtype,
        user_answer=user_answer,
        is_correct=is_correct,
        correct_answer=correct_answer,
        quiz_error=quiz_error
    )

if __name__=="__main__":
    serve(app, host="0.0.0.0", port=8000)