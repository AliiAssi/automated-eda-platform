# Automated EDA platform

Upload a CSV or Excel file and get a first look at your data in the browser, without writing code. EDA stands for exploratory data analysis: checking what a dataset contains before you model it. Built with Flask, pandas, seaborn and scikit-learn.

![Results page, showing a data preview and the missing values in each column](Demo/home.png)

## What you get

| Page | What it shows |
|---|---|
| Results | Size, column types, first and last rows, and missing values |
| Column details | Statistics and a distribution chart for one column |
| Correlation | How two columns relate, plus a heatmap of all numeric columns |
| Feature selection | Which columns tell you the most about a target column |
| Charts | One chart for every column |

You can export the results and charts as a PDF.

**Feature selection** scores each column with mutual information, which measures how much knowing one value tells you about another. It works for numeric and categorical targets, and also picks up relationships that are not linear. Columns with missing values are left out.

## Run it

You need Python 3.9 or later.

```bash
git clone https://github.com/AliiAssi/automated-eda-platform.git
cd automated-eda-platform
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cd my-work
python run.py
```

Then open http://localhost:5000 and upload a file of up to 16 MB.

The app is meant for one person on their own computer. Uploaded files and charts are saved in shared folders, so it needs changes before several people can use it at once.

## Screenshots

| Column details | Correlation |
|---|---|
| ![Statistics and chart for one column](Demo/att.png) | ![Correlation between two columns](Demo/corr.png) |

| Feature selection | Charts |
|---|---|
| ![Feature importance scores](Demo/feature.png) | ![Charts for every column](Demo/charts.png) |
