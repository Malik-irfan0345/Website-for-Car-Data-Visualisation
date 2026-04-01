# import neccessary libraries
import pandas as pd  
import numpy as np  
import matplotlib.pyplot as plt  
import mpld3  
import math  
from mpld3 import plugins  
import mysql.connector 
import plotly  
import plotly.graph_objects as go  
from flask import Flask, render_template, request 

conn = None  # Have a variable to hold the database connection for error handling
try:
    # load dataset from csv file into a pandas DataFrame
    df = pd.read_csv('cleaned_mercedes_cars.csv') 
    # Connect without selecting a database so we can create it if missing
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Bilawal1@"
    )
    cursor = conn.cursor()  # Create a cursor to run SQL statements
    cursor.execute("CREATE DATABASE IF NOT EXISTS mercedes_db")  # Ensure database exists
    conn.commit()  # keep database creation if needed
    cursor.close()  # close cursor resources
    conn.close()  # Close initial connection before reconnecting with database specified

    # Reconnect to the created database and ensure the table exists
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Bilawal1@",
        database="mercedes_db"
    )
    cursor = conn.cursor()  # Create cursor for table for data insertion if one doesn't already exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            make VARCHAR(255),
            model VARCHAR(255),
            price DOUBLE,
            mileage INT,
            price_range VARCHAR(255),
            mileage_range VARCHAR(255),
            year INT,
            use_type VARCHAR(50)
        )
    """)
    conn.commit()  # continue if table creation is needed
    # Insert CSV rows into the table
    cursor.execute("SELECT COUNT(*) FROM cars")  # Check whether table already has data
    if cursor.fetchone()[0] == 0:  # Insert only on first run to avoid duplicate insertions
        for _, row in df.iterrows():  # Loop through CSV rows
            cursor.execute("""
                INSERT INTO cars (make, model, price, mileage, price_range, mileage_range,year, use_type)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""", tuple(row))  
    else:
        print("Data already exists in the database, skipping insertion.")  # Avoid duplicate seed data
    conn.commit()  # add all inserted rows
    cursor.close()  # Close cursor after inserts
    conn.close()  # Close database connection after setup
except mysql.connector.Error as e:
    if conn is not None:  # Close connection if it was created before the error
        try:
            conn.close()
        except Exception:
            pass  # Ignore close errors while handling original exception
    raise e  # Re-raise for visibility/debugging
print("Data inserted successfully") 

# CarDatabase class that stores a database connection configuration and provides methods to query specific datasets needed for the website pages. 
# Each method runs a SQL query and returns a DataFrame with the results which can then be used for rendering specific tables or charts.
# It also handles any database errors by returning an empty DataFrame and an error message instead of crashing.
class CarDatabase:
    def __init__(self):
        self.config = {  # Store database connection settings in one place
            'host': 'localhost',
            'user': 'root',
            'password': 'Bilawal1@',
            'database': 'mercedes_db'
        }
    def query(self,sql,params=None):
        try:
            conn = mysql.connector.connect(**self.config)  # Open connection
            df = pd.read_sql(sql, conn, params=params)  # Run query and return DataFrame
            conn.close()  # Close connection after query
            return df  # Return query results
        except mysql.connector.Error as e:
            print(f"Database error: {e}")  # Print database error for debugging
            return pd.DataFrame()  # Return empty frame to avoid app crash
    def get_cars(self):
        return self.query("SELECT * FROM cars")  # Select all cars from database for rows for main table data
    def get_price_data(self):
        return self.query("SELECT year, price, price_range FROM cars")  # Columns for price charts using price,year and price_range from database
    def get_mileage_data(self):
        return self.query("SELECT price, mileage,mileage_range FROM cars")  # Columns for mileage charts using mileage,price and mileage_range from database
    def get_use_type_data(self):
        return self.query("SELECT price, use_type FROM cars")  # Columns for use-type charts using price and use_type from database
    def get_avg_price_by_year(self):
        return self.query("""SELECT year, ROUND(AVG(price), 2) as avg_price, COUNT(*) AS total FROM cars GROUP BY year ORDER BY year""")  # Yearly trend data by averaging price and counting cars per year for summary trend chart (Ordered and Grouped by Year)
    def get_new_vs_used_cars(self):
        return self.query("""SELECT use_type, ROUND(AVG(price), 2) AS avg_price, COUNT(*) AS count FROM cars GROUP BY use_type""")  # New/used comparison by averaging price and counting cars per use type for summary bar chart (Grouped by use_type)
    def get_summary_stats(self):
        return self.query("""SELECT COUNT(*) AS total_cars, ROUND(AVG(price), 2) AS avg_price, MIN(price) AS min_price, MAX(price) AS max_price FROM cars""")  # summary statistics for total cars, average price, minimum price, and maximum price for summary page
    def get_avg_price_by_model(self):
        return self.query("""SELECT model, ROUND(AVG(price),2) AS avg_price, COUNT(*) AS total FROM cars GROUP BY model ORDER BY avg_price DESC""")  # Model average price and count for summary page (Ordered by average price descending)

# This class contains methods to build different types of charts (scatter, histogram, categorical histogram, pie chart, summary trend line, and summary bar) it uses Matplotlib/mpld3 for interactivity and Plotly for pie charts 
# Each method takes in the necessary data and parameters to customize the chart and returns an HTML string that can be put into the Flask templates 
# The scatter and histogram methods also include tooltips for better interactivity using mpld3's PointHTMLTooltip plugin 
# Tooltips are used to show additional information when hovering over points or bars, improving the user experience
# This was created to keep everything organised and reusable for different pages and charts while also removing the need to type all the individual code out for all the different charts in the route
class ChartBuilder:
    def scatter(self, df, x_col, y_col, title, x_label, y_label, labels, y_ticks=None, y_tick_labels=None):
        fig, ax = plt.subplots(figsize=(10, 5))  # Create figure and axis
        scatter = ax.scatter(df[x_col], df[y_col])  # Draw scatter points
        ax.set_title(title)  # Set chart title
        ax.set_xlabel(x_label)  # Set x-axis label
        ax.set_ylabel(y_label)  # Set y-axis label
        if y_ticks is not None and y_tick_labels is not None:
            ax.set_yticks(y_ticks)  # Use custom y tick positions 
            ax.set_yticklabels(y_tick_labels)  # Show readable labels for those ticks
        plt.tight_layout()  # Prevents clipping of titles/labels
        tooltip = plugins.PointHTMLTooltip(scatter, labels=labels)  # Build hover tooltip
        plugins.connect(fig, tooltip)  # Attach tooltip plugin to figure
        return mpld3.fig_to_html(fig)  # Return interactive chart as HTML

    def histogram(self, series, title, x_label, y_label, labels):
        hist, ax = plt.subplots(figsize=(10, 5))  # Create histogram figure/axis
        counts, bin_edges = np.histogram(series, bins=20)  # Compute bin frequencies
        bar_width = bin_edges[1] - bin_edges[0]  # Uniform bin width
        bars = ax.bar(bin_edges[:-1], counts, width=bar_width, align='edge', edgecolor='black')  # Draw bars
        ax.set_title(title)  # Set chart title
        ax.set_xlabel(x_label)  # Set x-axis label
        ax.set_ylabel(y_label)  # Set y-axis label
        plt.tight_layout()  # Avoid overlap/cropping
        for i, patch in enumerate(bars.patches):
            tooltip = plugins.PointHTMLTooltip(patch, labels=[labels[i]])  # Tooltip per bar
            plugins.connect(hist, tooltip)  # Attach tooltip to histogram
        return mpld3.fig_to_html(hist)  # Return HTML string

    def categorical_histogram(self, categories, title, x_label, y_label, labels):
        hist, ax = plt.subplots(figsize=(10, 5))  # Create chart for category counts
        counts = categories.value_counts(sort=False)  # Keep category order as provided
        bars = ax.bar(counts.index.astype(str), counts.values, edgecolor='black')  # Draw bars per category
        ax.set_title(title)  # Set chart title
        ax.set_xlabel(x_label)  # Set x-axis label
        ax.set_ylabel(y_label)  # Set y-axis label
        plt.xticks(rotation=25, ha='right')  # Rotate labels for readability
        plt.tight_layout()  # Improve spacing
        for i, patch in enumerate(bars.patches):
            tooltip = plugins.PointHTMLTooltip(patch, labels=[labels[i]])  # Build tooltip for each category
            plugins.connect(hist, tooltip)  # Attach tooltip plugin
        return mpld3.fig_to_html(hist), counts  # Return HTML and counts

    def pie(self, labels, values, title):
        pie = go.Figure(data=[go.Pie(labels=labels, values=values)])  # Build pie chart
        pie.update_layout(title=title)  # Apply chart title
        return plotly.io.to_json(pie)  # Return JSON for front-end rendering

    def summary_trend(self, avg_by_year):
        line, ax = plt.subplots(figsize=(10, 5))  # Create trend figure
        ax.plot(avg_by_year['year'], avg_by_year['avg_price'], marker='o')  # Draw line chart
        scatter = ax.scatter(
            avg_by_year['year'], # X values are years
            avg_by_year['avg_price'], # Y values are average prices
            s=25,
            color='red',
            zorder=3 # points are above the line for better visibility
        )
        labels = [  # Build tooltip labels per yearly point
            f"Year: {y}<br>Avg price: ${p:,.2f}<br>Total cars: {t}"
            for y, p, t in zip(avg_by_year['year'], avg_by_year['avg_price'], avg_by_year['total'])
        ]
        tooltip = plugins.PointHTMLTooltip(scatter, labels=labels)  # Tooltip on points
        plugins.connect(line, tooltip)  # Attach to line figure
        ax.set_title('Average Price Trend by Year')  # Title
        ax.set_xlabel('Year')  # X-axis label
        ax.set_ylabel('Average Price')  # Y-axis label
        return mpld3.fig_to_html(line)  # Return interactive HTML

    def summary_bar(self, new_vs_used):
        bar_fig, ax = plt.subplots(figsize=(6, 4))  # Create bar chart figure
        bars = ax.bar(new_vs_used['use_type'], new_vs_used['avg_price'])  # Plot average price by use type
        labels = [  # Build tooltip labels for each bar
            f"Use type: {ut}<br>Avg price: ${p:,.2f}<br>Count: {c}" # Include count in tooltip for additional context
            for ut, p, c in zip(new_vs_used['use_type'], new_vs_used['avg_price'], new_vs_used['count']) # Zip together use type, average price, and count for tooltips
        ]
        for i, patch in enumerate(bars.patches):
            tooltip = plugins.PointHTMLTooltip(patch, labels=[labels[i]])  # Tooltip per bar
            plugins.connect(bar_fig, tooltip)  # Attach tooltip plugin
        ax.set_title('New vs Used Cars - Average Price')  # Title
        ax.set_xlabel('Use Type')  # X-axis label
        ax.set_ylabel('Average Price')  # Y-axis label
        return mpld3.fig_to_html(bar_fig)  # Return HTML output

db = CarDatabase()  # Database class assinged to variable for use in routes to fetch data for tables and charts
chart_builder = ChartBuilder()  # Chart class assigned to variable for use in routes to build charts for different pages using the methods defined in the class
app = Flask(__name__)  # Flask app created to handle web requests and render templates for the website pages
ROWS_PER_PAGE = 20  # Pagination size for table view
@app.route('/mercedes_page')
def index():
    try:
        df = db.get_cars()  # Fetch all cars for display/filtering
        q = request.args.get('q', '').strip()  # Read search query from URL
        if q:
            # Filter rows where any column contains the search text
            mask = df.astype(str).apply(lambda col: col.str.contains(q, case=False, na=False))  # use lamda to check if query is in any column, case-insensitive, and handle NaN values
            df = df[mask.any(axis=1)]  # Keep rows where at least one column matches query

        page = int(request.args.get('page', 1))  # Get requested page number
        total_rows = len(df)  # Total filtered rows
        total_pages = math.ceil(total_rows / ROWS_PER_PAGE)  # Number of pages needed
        if total_pages == 0:
            total_pages = 1  # Keep at least one page for empty results UI

        start = (page - 1) * ROWS_PER_PAGE  # Start row index (inclusive)
        end = start + ROWS_PER_PAGE  # End row index (exclusive)

    # Take only the rows for this page
        page_df = df.iloc[start:end].copy()  # Slice rows for current page

    # Add a 1-based row index column for display
        page_df = page_df.reset_index(drop=False)  # Bring original index into a column
        page_df['index'] = page_df['index'] + 1 + start  # Convert to user-friendly row number

    # Variable (column) names, excluding the index
        columns = db.get_cars().columns.tolist()  # Get table column names for header
    # Convert rows to list of dicts for Jinja
        rows = page_df.to_dict(orient='records')  # Convert DataFrame rows for template rendering

        return render_template(  # Render paginated table template
            'Cars_web.jinja2',
            columns=columns,
            rows=rows,
            page=page,
            total_pages=total_pages,
            q=q
        )
    except Exception as e:
        return f"An error occurred: {e}"  # Return readable error message in browser

@app.route("/mercedes_charts")
def scatter_page():
    try:
        df = db.get_price_data()  # Data needed for price-based charts
        scatter_labels = [f"Year: {row['year']}<br>Price: {row['price']:,.0f}" for _, row in df.iterrows()]  # Scatter tooltips
        html_str = chart_builder.scatter(
            df, 'year', 'price', 'Price vs Year', 'Year', 'Price', scatter_labels
        )

        counts, bin_edges = np.histogram(df['price'], bins=20)  # Histogram bin stats for tooltips (shows price range and count per bar when hovering)
        hist_labels = [  # Tooltip text for each histogram bar
            f"Price range: {bin_edges[i]:,.0f} - {bin_edges[i+1]:,.0f}<br>Count: {int(counts[i])}"
            for i in range(len(counts))
        ]
        hist_str = chart_builder.histogram(
            df['price'], 'Price Distribution', 'Price', 'Frequency', hist_labels
        ) # histogram HTML with tooltips

        count = df["price_range"].value_counts()  # Aggregate price-range counts
        pie_str = chart_builder.pie(count.index, count.values, 'Price Range Distribution')  # Pie Chart for price ranges using Plotly

        return render_template("Cars_visuals_price.jinja2", scatter=html_str, hist=hist_str, pie=pie_str)  # Render page
    except Exception as e:
        return f"An error occurred: {e}"  # Error message instead of crashing
    
@app.route("/mercedes_charts_millages")
def mileage_page():
    try:
        df = db.get_mileage_data()  # Data needed for mileage-based charts
        scatter_labels = [f"Price: ${row['price']:,.0f}<br>Mileage: {row['mileage']:,.0f}" for _, row in df.iterrows()]  # Scatter labels
        html_str1 = chart_builder.scatter(
            df, 'price', 'mileage', 'Mileage vs Price', 'Price', 'Mileage', scatter_labels
        )

        counts, bin_edges = np.histogram(df['mileage'], bins=20)  # Bin mileage values
        hist_labels = [  # Tooltip text for mileage histogram bars
            f"Mileage range: {bin_edges[i]:,.0f} - {bin_edges[i+1]:,.0f}<br>Count: {int(counts[i])}"
            for i in range(len(counts))
        ]
        hist_str1 = chart_builder.histogram(
            df['mileage'], 'Mileage Distribution', 'Mileage', 'Frequency', hist_labels
        )

        count = df["mileage_range"].value_counts()  # Aggregate mileage-range counts
        pie_str1 = chart_builder.pie(count.index, count.values, 'Mileage Range Distribution')  # Build pie chart JSON

        return render_template("Cars_visuals_milleage.jinja2", scatter1=html_str1, hist1=hist_str1, pie1=pie_str1)  # Render mileage page
    except Exception as e:
        return f"An error occurred: {e}"  # Error fallback


@app.route("/mercedes_charts_use")
def Use_page():
    try:
        df = db.get_use_type_data()  # Data needed for use-type charts
        use_cat = pd.Categorical(df['use_type'])  # Convert text categories to categorical object
        df = df.copy()  # Work on a copy to avoid chained assignment issues
        df['Use_Type_code'] = use_cat.codes  # Numeric codes for scatter y-axis
        scatter_labels = [f"Price: ${row['price']:,.0f}<br>Use Type: {row['use_type']}" for _, row in df.iterrows()]  # Scatter tooltips
        html_str2 = chart_builder.scatter(
            df,
            'price',
            'Use_Type_code',
            'Use Type vs Price',
            'Price',
            'Use Type',
            scatter_labels,
            y_ticks=range(len(use_cat.categories)),
            y_tick_labels=use_cat.categories
        )

        counts_ordered = df['use_type'].value_counts().reindex(use_cat.categories, fill_value=0)  # Preserve category order
        hist_labels = [ 
            f"Use Type: {counts_ordered.index[i]}<br>Count: {int(counts_ordered.values[i])}"
            for i in range(len(counts_ordered))
        ]
        hist_str2, _ = chart_builder.categorical_histogram(
            pd.Series(pd.Categorical(df['use_type'], categories=use_cat.categories, ordered=True)),
            'Use Type Distribution',
            'Use Type',
            'Count',
            hist_labels
        )

        pie_str2 = chart_builder.pie(  # pie chart for use_type distribution using Plotly
            counts_ordered.index.astype(str),
            counts_ordered.values,
            'Use Type Distribution'
        )

        return render_template("Cars_visuals_use.jinja2", scatter2=html_str2, hist2=hist_str2, pie2=pie_str2)  # Render use_type page
    except Exception as e:
        return f"An error occurred: {e}"  # Error message instead of crashing

@app.route("/mercedes_summary_page")
def summary_page():
    try:
        avg_by_year = db.get_avg_price_by_year()  # Yearly average price + count
        new_vs_used = db.get_new_vs_used_cars()  # New vs used aggregate data
        stats = db.get_summary_stats()  # Overall summary stats for total cars, average price, min price, max price
        trend_html = chart_builder.summary_trend(avg_by_year)  # trend chart HTML
        bar_html = chart_builder.summary_bar(new_vs_used)  # bar chart HTML
        total_cars = int(stats['total_cars'].iloc[0])  # Extract total car count
        avg_price = f"{stats['avg_price'].iloc[0]:,.2f}"  # average price 
        min_price = f"{stats['min_price'].iloc[0]:,.2f}"  # minimum price
        max_price = f"{stats['max_price'].iloc[0]:,.2f}"  # maximum price
        avg_price_by_model = db.get_avg_price_by_model()  # Model average prices
        return render_template("Cars_summary.jinja2", trend=trend_html, bar=bar_html,summary=new_vs_used.to_dict(orient='records'),total_cars=total_cars, avg_price=avg_price, min_price=min_price, max_price=max_price, model_summary=avg_price_by_model.to_dict(orient='records'))  # Render summary page
    except Exception as e:
        return f"An error occurred: {e}"  # Error message instead of crashing
if __name__ == '__main__': 
    app.run(debug=True,port=5000)  # Start Flask server on port 5000, dubug mode for development 
