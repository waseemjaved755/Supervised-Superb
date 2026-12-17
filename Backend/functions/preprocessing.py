import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer #use for fill missing values
from sklearn.preprocessing import OneHotEncoder 
from sklearn.compose import ColumnTransformer #Use for diff preprocessing on diff col 
from sklearn.pipeline import Pipeline #Combine preprocessing steps

def prepare_dataset(df,target_column,problem_type=None):
    if target_column not in df.columns:
        raise ValueError("Target column does not exist")    
    df = df.dropna(subset=[target_column])

    if df.empty:
        raise ValueError("No valid rows")

    X = df.drop(columns=[target_column]) #all column features without target column
    y = df[target_column] 

    numeric_columns = X.select_dtypes(include=["number"]).columns.tolist()
    text_columns = X.select_dtypes(exclude=["number"]).columns.tolist()  # Text aur categorical columns identify kiye

    numeric_pipeline = Pipeline([
        ("imputer",SimpleImputer(strategy="median")),
        ("scaler",StandardScaler())
    ])

    text_pipeline = Pipeline([
        ("imputer",SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric",numeric_pipeline,numeric_columns),
        ("text",text_pipeline,text_columns)
    ])

    if problem_type == "Classification":
        stratify_value = y
    else:
        None

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42,stratify=stratify_value)

    X_train = preprocessor.fit_transform(X_train)  
    X_test = preprocessor.transform(X_test)  

    return X_train, X_test, y_train, y_test, preprocessor

def prepare_train_test(train_df, test_df, target_column):

    #separate training features and target
    X_train = train_df.drop(columns=[target_column])
    y_train = train_df[target_column]

    #separate testing features and target
    X_test = test_df.drop(columns=[target_column])
    y_test = test_df[target_column]

    numeric_columns = X_train.select_dtypes(
        include=["number"]
    ).columns.tolist()

    text_columns = X_train.select_dtypes(
        exclude=["number"]
    ).columns.tolist()

    if not numeric_columns and not text_columns:
        raise ValueError("Dataset must contain input features.")

    transformers = []

    #numerical preprocessing
    if numeric_columns:
        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ])

        transformers.append(("numeric", numeric_pipeline, numeric_columns))

    #categorical preprocessing
    if text_columns:
        text_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore"))
        ])

        transformers.append(("text", text_pipeline, text_columns))

    preprocessor = ColumnTransformer(transformers)

    X_train = preprocessor.fit_transform(X_train)

    X_test = preprocessor.transform(X_test)

    return X_train, X_test, y_train, y_test, preprocessor