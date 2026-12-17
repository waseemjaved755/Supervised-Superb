def detect_problem(df,target_column):
    if target_column not in df.columns:
        raise ValueError("Target column does not exist in dataste")

    target = df[target_column].dropna()

    if target.empty: # check target also contain value or not
        raise ValueError("Target column contains no valid values")

    if target.dtype == "object" or target.dtype.name == "category" or target.dtype == "bool":
        return "Classification"

    if target.nunique() <= 10: #if values less then 10 then it observe categorical data 
        return "Classification"

    return "Regression"