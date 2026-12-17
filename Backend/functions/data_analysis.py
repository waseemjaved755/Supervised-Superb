import pandas as pd

def analyze_dataset(df):
    total_rows = df.shape[0]
    total_columns = df.shape[1]

    column_names = df.columns.tolist() #make column name into list

    missing_values = df.isnull().sum().to_dict()

    data_types = df.dtypes.astype(str).to_dict()

    duplicate_rows =  int(df.duplicated().sum())

    numerical_columns = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_columns = df.select_dtypes(include=["object","category","bool"]).columns.tolist()

    result = {
        "Total rows": int(total_rows),
        "Total columns": int(total_columns),
        "Column names": column_names,
        "Missing values": missing_values,
        "Data types": data_types,
        "Duplicate rows": duplicate_rows,
        "Numerical columns": numerical_columns,
        "Categorical columns": categorical_columns
    }

    return result