import pandas as pd

from sklearn.model_selection import cross_validate,StratifiedKFold,KFold
from sklearn.base import clone #for making copies of models and preprocessing
from sklearn.metrics import (precision_score,recall_score,f1_score,make_scorer)

#preprocessing tools
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

def cross_validate_models(df,target_column,problem_type,models,n_splits=5):
    
    
    X = df.drop(columns=[target_column])
    y = df[target_column]

    numeric_columns = X.select_dtypes(include=["number"]).columns.tolist()
    text_columns = X.select_dtypes(exclude=["number"]).columns.tolist()

    transformers = []
    if numeric_columns:
        numeric_pipeline = Pipeline([
            ("imputer",SimpleImputer(strategy="median")),
            ("scaler",StandardScaler())
        ])

        transformers.append(("numeric",numeric_pipeline,numeric_columns))

    if text_columns:
        text_pipeline = Pipeline([
            ("imputer",SimpleImputer(strategy="most_frequent")),
            ("encoder",OneHotEncoder(handle_unknown="ignore"))
        ])

        transformers.append(("text",text_pipeline,text_columns))
    preprocessor = ColumnTransformer(transformers)

    if problem_type == "Classification":
         #identify the classes in target column
        classes = list(y.unique())

        scoring = {
            "Accuracy": "accuracy",
            "Precision": "precision_weighted",
            "Recall": "recall_weighted",
            "F1 Score": "f1_weighted"
        }

        if len(classes) == 2:

            if 1 in classes:
                positive_label = 1
            else:
                positive_label = sorted(classes)[-1]

            scoring["Positive_Class_Precision"] = make_scorer(
                precision_score,
                pos_label=positive_label,
                average="binary",
                zero_division=0
            )

            scoring["Positive_Class_Recall"] = make_scorer(
                recall_score,
                pos_label=positive_label,
                average="binary",
                zero_division=0
            )

            #positive class F1 score
            scoring["Positive_Class_F1"] = make_scorer(
                f1_score,
                pos_label=positive_label,
                average="binary",
                zero_division=0
            )

        min_class_count = y.value_counts().min()

        actual_splits = min(n_splits, int(min_class_count))

        if actual_splits < 2:
            raise ValueError(
                "Cross Validation requires at least 2 samples in every class."
            )
        cv = StratifiedKFold(
            n_splits=actual_splits,
            shuffle=True,
            random_state=42
        )

    elif problem_type == "Regression":
        actual_splits = min(n_splits,len(X))
        if actual_splits < 2:
            raise ValueError("Cross Validation req atleast 2 rows")

        cv = KFold(
            n_splits=actual_splits,
            shuffle=True,
            random_state=42
        )
        scoring = {
            "MAE": "neg_mean_absolute_error",
            "RMSE": "neg_root_mean_squared_error",
            "R2 Score": "r2"
        }

    else:
        raise ValueError("Invalid problem type")

    results = {}

    for name,model in models.items():
        pipeline = Pipeline([
            ("preprocessor",clone(preprocessor)),
            ("model",clone(model))
        ])

        scores = cross_validate(pipeline,X,y,cv=cv,scoring=scoring,return_train_score = False,error_score = "raise")

        model_results = {}
        for metric in scoring:
            mean_score = scores["test_" + metric].mean()
            std_score = scores["test_" + metric].std()

            if metric in ["MAE","RMSE"]:
                mean_score = -mean_score
            model_results[metric] = round(float(mean_score),4)
            model_results[metric + " Std"] = round(float(std_score),4)

        results[name] = model_results
    return{
        "folds": actual_splits,
        "results": results
    }