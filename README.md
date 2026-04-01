# Mercedes Cars Data Analysis Web App

## Project Overview
This project is a web application for analyzing and visualizing data on Mercedes cars. It allows users to explore a cleaned dataset of Mercedes vehicles, view summary statistics, and interact with various visualizations related to mileage, price, and usage. The application is built using Python and leverages web technologies for an interactive user experience.

## Features
- **Data Source:** Uses a cleaned dataset (`cleaned_mercedes_cars.csv`) containing information about Mercedes cars.
- **Web Interface:** Built with Flask (Python web framework) to serve dynamic content.
- **Templates:** Utilizes Jinja2 templating engine for rendering HTML pages.
- **Visualizations:** Provides interactive charts and graphs for:
  - Mileage analysis
  - Price distribution
  - Usage patterns
- **Summary Page:** Displays key statistics and insights about the dataset.

## Project Structure
```
├── cleaned_mercedes_cars.csv         # Cleaned dataset of Mercedes cars
├── Mercedes.py                      # Main Flask application
├── static/                          # Static files (CSS, JS, images)
└── templates/                       # Jinja2 HTML templates
    ├── Cars_summary.jinja2
    ├── Cars_visuals_milleage.jinja2
    ├── Cars_visuals_price.jinja2
    ├── Cars_visuals_use.jinja2
    └── Cars_web.jinja2
```

## Technologies Used
- **Python**: Core programming language
- **Flask**: Web framework for serving the application
- **Jinja2**: Templating engine for dynamic HTML
- **Pandas**: Data analysis and manipulation (assumed for CSV handling)
- **Matplotlib/Plotly/Seaborn**: For data visualization (assumed, specify if used)
- **HTML/CSS/JavaScript**: Frontend technologies for UI and interactivity

## How to Run the Project
1. **Install Dependencies:**
   - Ensure Python is installed.
   - Install required packages (Flask, pandas, etc.):
     ```bash
     pip install flask pandas matplotlib plotly seaborn
     ```
2. **Run the Application:**
   - Execute the main script:
     ```bash
     python Mercedes.py
     ```
   - The app will be available at `http://localhost:5000/` by default.

3. **Explore the App:**
   - Navigate through the summary and visualization pages to analyze the Mercedes cars dataset which can be done via the Navigation bar and pagination available.

## License
This project is for educational and demonstration purposes. Please check the dataset source for any usage restrictions.

---
**Author:** Malik Irfan
