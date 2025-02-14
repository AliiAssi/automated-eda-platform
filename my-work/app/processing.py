import pandas as pd
import matplotlib.pyplot as plt
import os
import seaborn as sns

def process_data_(file_path):
    # Ensure you're loading the CSV file as a DataFrame
    try:
        data = pd.read_csv(file_path)  # Ensure the file path is correct and accessible
        # Additional processing if needed
        return data  # This should be a pandas DataFrame
    except Exception as e:
        print(f"Error processing the file: {e}")
        return None  # Ensure it returns None or some error message on failure

def process_data(file_path):
    df = process_data_(file_path)
    if df is None:  # Check if loading the data failed
        return {'error': 'Failed to load the CSV file. Please check the file path and format.'}
    
    try:
        # Gather basic information about the DataFrame
        basic_info = {
            'shape': df.shape,
            'columns': df.columns.tolist(),
            'missing_values': df.isnull().sum().to_dict(),
            'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()},
        }

        # Generate the histogram for missing data
        histogram_path = generate_missing_data_histogram(df)

        # Convert the first and last few rows to HTML
        head = df.head().to_html(classes='table table-bordered table-striped', index=False)
        tail = df.tail().to_html(classes='table table-bordered table-striped', index=False)

        # Compile results
        results = {
            'basic_info': basic_info,
            'head': head,
            'tail': tail,
            'histogram_path': histogram_path,
        }

        return results
    except Exception as e:
        # Catch any unexpected errors during processing
        return {'error': f"An error occurred while processing the data: {e}"}

def generate_missing_data_histogram(df):
    try:
        # Calculate missing data percentage
        missing_data = df.isnull().sum() / len(df) * 100
        missing_data = missing_data[missing_data > 0]  # Filter columns with missing data

        if missing_data.empty:
            return None  # No missing data to plot

        # Plot histogram
        plt.figure(figsize=(7, 4))
        missing_data.plot(kind='bar', color='skyblue')
        plt.title('Percentage of Missing Data per Column')
        plt.xlabel('Columns')
        plt.ylabel('Missing Data (%)')

        # Save the plot to a file
        output_path = 'app/static/missing_data_histogram.png'
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        return output_path  # Return the path to the generated image
    except Exception as e:
        print(f"Error generating histogram: {e}")
        return None  # Return None if an error occurs

def generate_chart(data, column_name, chart_dir='app/static/'):
    """
    Generates and saves a chart based on the type of data:
    - Numerical data: Creates a histogram with KDE (Kernel Density Estimate).
    - Categorical data: Creates a pie chart.
    
    Args:
    - data (pd.Series): A pandas Series (vector of data) for the attribute.
    - column_name (str): The name of the column (used for naming the chart file).
    - chart_dir (str): Directory where the chart images will be saved.
    
    Returns:
    - chart_path (str): The path to the saved chart image.
    """
    # Ensure the directory for charts exists
    os.makedirs(chart_dir, exist_ok=True)

    # Check if the data is numerical
    if pd.api.types.is_numeric_dtype(data):
        # Generate a histogram with KDE
        plt.figure(figsize=(8, 6))
        sns.histplot(data.dropna(), kde=True, color='blue')  # Exclude NaN values
        plt.title(f'Distribution of Numerical Data: {column_name}')
        plt.xlabel(column_name)
        plt.ylabel('Frequency')
        
        # Save the chart with a unique name
        chart_path = os.path.join(chart_dir, f'{column_name}_numerical_distribution.png')
        plt.savefig(chart_path, bbox_inches='tight')
        plt.close()

    # Check if the data is categorical
    elif pd.api.types.is_categorical_dtype(data) or data.dtype == object:
        # Generate a pie chart for categorical data
        value_counts = data.value_counts()
        
        plt.figure(figsize=(8, 6))
        value_counts.plot.pie(
            autopct='%1.1f%%', 
            colors=sns.color_palette('Set3', len(value_counts)), 
            legend=False
        )
        plt.title(f'Distribution of Categorical Data: {column_name}')
        plt.ylabel('')  # Remove y-axis label for aesthetics
        
        # Save the chart with a unique name
        chart_path = os.path.join(chart_dir, f'{column_name}_categorical_distribution.png')
        plt.savefig(chart_path, bbox_inches='tight')
        plt.close()
    
    else:
        raise ValueError(f"Unsupported data type for column: {column_name}")

    return chart_path

def process_data_and_generate_charts(file_path):
    """
    Process the data from a CSV file and generate charts for each column.
    
    Args:
    - file_path (str): The path to the uploaded CSV file.
    
    Returns:
    - list_of_charts (list): A list of paths to saved chart images.
    """
    # Load the CSV file
    df = pd.read_csv(file_path)
    
    list_of_charts = []

    # Iterate over each column in the DataFrame
    for column in df.columns:
        data = df[column]    
        # Generate a chart for the current column
        chart_path = generate_chart(data, column)
        list_of_charts.append({
            'title' : column, 
            'chart_path' : chart_path,
            'data_type' : str(data.dtype)  # Convert dtype to string
        })

    return list_of_charts
