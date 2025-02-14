from flask import render_template, request, redirect, url_for, Blueprint, session 
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # This sets the backend to 'Agg' (non-GUI backend)import seaborn as sns
import matplotlib.pyplot as plt
import seaborn as sns
from app.processing import process_data, process_data_, process_data_and_generate_charts  # Import the processing function
from sklearn.feature_selection import mutual_info_regression, mutual_info_classif

main = Blueprint('main', __name__)

@main.route('/')
def home():
    return render_template('upload.html')  # Replace 'upload.html' with your template file name

@main.route('/upload', methods=['POST', 'GET'])
def upload_file():
    if request.method == 'POST':
        # Check if the request contains a file
        if 'file' not in request.files:
            return "No file part", 400
        
        file = request.files['file']

        # If no file is selected, return an error
        if file.filename == '':
            return "No selected file", 400

        # Handle Excel (.xlsx) files
        if file.filename.endswith('.xlsx'):
            # Save the uploaded `.xlsx` file to a temporary location
            temp_dir = os.path.join('app/upload')
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, file.filename)
            file.save(temp_path)

            # Define the path for the converted `.csv` file
            csv_path = os.path.splitext(temp_path)[0] + '.csv'

            try:
                # Use pandas to read the Excel file and write it as a CSV
                df = pd.read_excel(temp_path, engine='openpyxl')
                df.to_csv(csv_path, index=False, encoding='utf-8')
            except UnicodeDecodeError:
                # Handle encoding issues by trying another encoding
                df.to_csv(csv_path, index=False, encoding='latin1')

            # Delete the original `.xlsx` file to save space
            if os.path.exists(temp_path):
                os.remove(temp_path)

            # Update `file` to refer to the new `.csv` file
            file.filename = os.path.basename(csv_path)
            file_path = csv_path

        # Handle CSV files directly
        elif file.filename.endswith('.csv'):
            # Save the file with a unique path
            upload_dir = os.path.join('upload', 'csv')
            os.makedirs(upload_dir, exist_ok=True)
            file_path = os.path.join(upload_dir, file.filename)
            file.save(file_path)
        
        else:
            # If the uploaded file is not supported, return an error
            return "Invalid file type. Please upload a .csv or .xlsx file.", 400

        # Store the filename in the session for later use
        session['uploaded_file'] = file.filename

        # Process the file (assuming `process_data` is your custom function)
        results = process_data(file_path)

        # Pass results to the results page
        return render_template('results.html', results=results)

    elif request.method == 'GET':
        # Handle GET request: check if a file is in the session
        uploaded_file = session.get('uploaded_file', None)
        if uploaded_file:
            file_path = os.path.join('upload', 'csv', uploaded_file)
            results = process_data(file_path)
            return render_template('results.html', results=results)

    # Default response for invalid methods
    return "Invalid request method", 405

@main.route('/detailed_eda', methods=['POST'])
def detailed_eda():
    column = request.form.get('column', None)
    if not column:
        return "No column specified", 400

    uploaded_file = session.get('uploaded_file', None)
    if not uploaded_file:
        return "No file uploaded", 400

    file_path = os.path.join('app', 'upload', uploaded_file)
    file_path = os.path.normpath(file_path)

    if not os.path.exists(file_path):
        return f"Uploaded file not found -> {file_path}", 400

    try:
        results = process_data_(file_path)  # Ensure this function is defined
    except Exception as e:
        return f"Error during data processing: {str(e)}", 500

    if not isinstance(results, pd.DataFrame):
        return "Processed data is not in the expected format", 500

    if column not in results.columns:
        return f"Column '{column}' not found in the uploaded data", 400

    column_data = results[column]
    is_numerical = pd.api.types.is_numeric_dtype(column_data)

    try:
        # Compute stats
        stats = {}
        if is_numerical:
            stats = column_data.describe().to_dict()
            stats["median"] = column_data.median()
        else:
            stats["unique_values"] = column_data.value_counts().to_dict()

        # Generate Plot
        fig, ax = plt.subplots(figsize=(6, 4))
        if is_numerical:
            sns.histplot(column_data, kde=True, ax=ax)
            ax.set_title(f'Distribution of {column}')
        else:
            sns.countplot(x=column_data, ax=ax)
            ax.set_title(f'Frequency of categories in {column}')

        # Save Plot
        plot_dir = os.path.join(main.root_path, 'static')
        os.makedirs(plot_dir, exist_ok=True)
        plot_path = os.path.join(plot_dir, 'eda_plot.png')
        plt.savefig(plot_path)
        plt.close()

    except Exception as e:
        return f"Error generating the plot: {str(e)}", 500

    return render_template('detailed_eda.html', column=column, plot_path=plot_path, stats=stats)
@main.route('/correlation', methods=['GET', 'POST'])
def correlation():
    # Get the uploaded file from session
    uploaded_file = session.get('uploaded_file', None)
    
    if not uploaded_file:
        return "No file uploaded", 400
    
    file_path = os.path.join(main.root_path, 'upload', uploaded_file)
    
    # Process the data and get the results
    results = process_data_(file_path)
    data = results  # Assuming results are in the form of a DataFrame

    columns = data.columns.tolist()  # Get the column names to show in the select options

    if request.method == 'POST':
        # Get the selected columns from the form
        column1 = request.form.get('column1')
        column2 = request.form.get('column2')

        # Ensure the selected columns are valid
        if column1 not in columns or column2 not in columns:
            return "Invalid columns selected", 400

        fig, ax = plt.subplots(figsize=(10, 6))

        # Check if both selected columns are numeric
        if pd.api.types.is_numeric_dtype(data[column1]) and pd.api.types.is_numeric_dtype(data[column2]):
            # Scatter plot for numeric data
            sns.scatterplot(x=data[column1], y=data[column2], ax=ax)
            ax.set_title(f"Scatter plot between {column1} and {column2}", fontsize=16)
            ax.set_xlabel(column1, fontsize=12)
            ax.set_ylabel(column2, fontsize=12)
            ax.grid(True)

            # Generate a heatmap of the correlation matrix for numerical data
            # Filter out non-numeric columns before computing the correlation matrix
            numeric_data = data.select_dtypes(include='number')
            correlation_matrix = numeric_data.corr()
            
            fig2, ax2 = plt.subplots(figsize=(10, 8))
            sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm", fmt=".2f", ax=ax2)
            ax2.set_title("Correlation Heatmap", fontsize=16)
            heatmap_path = os.path.join(main.root_path, 'static', 'heatmap.png')
            plt.savefig(heatmap_path)
            plt.close(fig2)

        else:
            # Handle categorical columns and interactions
            # Convert categorical to numeric if needed for certain plots
            if pd.api.types.is_string_dtype(data[column1]):
                # Encoding categorical values to numeric if needed
                data[column1] = data[column1].astype('category').cat.codes
            if pd.api.types.is_string_dtype(data[column2]):
                # Encoding categorical values to numeric if needed
                data[column2] = data[column2].astype('category').cat.codes
            
            # Create a countplot or barplot for categorical interactions
            sns.countplot(x=data[column1], hue=data[column2], ax=ax, palette="Set2")
            ax.set_title(f"Interaction between {column1} and {column2}", fontsize=16)
            ax.set_xlabel(column1, fontsize=12)
            ax.set_ylabel('Count', fontsize=12)
            ax.grid(True)

        # Save the plot for correlation visualization
        plot_path = os.path.join(main.root_path, 'static', 'correlation_plot.png')
        plt.savefig(plot_path)
        plt.close()

        return render_template('correlation.html', columns=columns, plot_path=plot_path, heatmap_path=heatmap_path if 'heatmap_path' in locals() else None)

    # Render the form with select options for choosing columns
    return render_template('correlation.html', columns=columns)

@main.route('/feature_selection', methods=['GET', 'POST'])
def feature_selection():
    """
    the method : mutual_info (Mutual Information (MI))
    the key component of the feature selection is to converting the categorical data into numerical by applying the one hot encoding
    if the target attribute numerical then {
        It uses k-nearest neighbor distances to estimate dependency.
    }
    if the target attribute categorical then{
        MI measures how much a feature reduces uncertainty about the target
        like how much accuracy the age will reflect the target
        or how much accuracy the height will reflect the target
    }
    """
    # Get the uploaded file from session
    uploaded_file = session.get('uploaded_file', None)
    if not uploaded_file:
        return "No file uploaded", 400
    
    file_path = os.path.join(main.root_path, 'upload', uploaded_file)
    
    # Process the data and get the results
    results = process_data_(file_path)
    data = results  # Assuming `results` contains the dataframe
    
    columns = data.columns.tolist()  # Get the column names for the select options
    
    if request.method == 'POST':
        # Get the target column selected by the user
        target_column = request.form.get('target_column')

        if not target_column:
            return "No target column selected", 400

        # Check if the target column is numerical or categorical
        target_is_numerical = pd.api.types.is_numeric_dtype(data[target_column])

        # Initialize a dictionary to store feature importance or correlations
        feature_scores = {}

        if target_is_numerical:
            # Numerical target: Use Mutual Information Regression
            try:
                X = data.drop(columns=[target_column])
                X = X.dropna(axis=1, how='any')  # Remove rows with missing values
                X = pd.get_dummies(X, drop_first=True)  # Handle categorical data for regression
                y = data[target_column]

                mi_scores = mutual_info_regression(X, y)
                feature_scores = {col: score for col, score in zip(X.columns, mi_scores)}
            except Exception as e:
                return f"Error calculating mutual information for regression: {e}", 500

        else:
            # Categorical target: Use Mutual Information Classif or Chi-Square Test
            try:
                X = data.drop(columns=[target_column])
                X = X.dropna(axis=1, how='any')  # Remove rows with missing values
                y = data[target_column]

                # Handle categorical data: Convert all features and target to numeric
                X = pd.get_dummies(X, drop_first=True)
                y = pd.factorize(y)[0]  # Convert the target to numeric (factorized)

                mi_scores = mutual_info_classif(X, y)
                feature_scores = {col: score for col, score in zip(X.columns, mi_scores)}
            except Exception as e:
                return f"Error calculating mutual information for classification: {e}", 500

        # Sort features by their importance
        sorted_features = sorted(feature_scores.items(), key=lambda x: x[1], reverse=True)

        # Prepare the result for display
        result_table = [
            {"Feature": feature, "Score": round(score, 4)} for feature, score in sorted_features
        ]

        # Plot the feature scores
        feature_names = [row["Feature"] for row in result_table[:10]]  # Top 10 features
        feature_importances = [row["Score"] for row in result_table[:10]]

        plt.figure(figsize=(10, 6))
        sns.barplot(x=feature_importances, y=feature_names, palette="viridis")
        plt.title(f"Top Features Affecting {target_column}")
        plt.xlabel("Importance Score")
        plt.ylabel("Features")

        # Save the plot
        plot_path = os.path.join(main.root_path, 'static', 'feature_importance_plot.png')
        plt.savefig(plot_path)
        plt.close()

        # Render the result page
        return render_template(
            'feature_selection.html',
            columns=columns,
            target_column=target_column,
            result_table=result_table,
            plot_path=plot_path,
        )

    # Render the form for selecting the target column
    return render_template('feature_selection.html', columns=columns)

@main.route('/charts', methods=['GET', 'POST'])
def charts():
    # Get the uploaded file from session
    uploaded_file = session.get('uploaded_file', None)
    if not uploaded_file:
        return "No file uploaded", 400
    
    file_path = os.path.join(main.root_path, 'upload', uploaded_file)
    
    # Process the data and get the results
    results = process_data_and_generate_charts(file_path)
    return render_template('chart_results.html', charts=results)
    