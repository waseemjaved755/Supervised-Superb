from fastapi import FastAPI,UploadFile,File,Form,HTTPException
from io import BytesIO
import pandas as pd

from sklearn.model_selection import train_test_split
from fastapi.middleware.cors import CORSMiddleware

# import function
from functions.data_analysis import analyze_dataset
from functions.problem_detection import detect_problem
from functions.preprocessing import prepare_train_test
from functions.model_training import get_model,train_models
from functions.evaluation import evaluate_model
from functions.recommendation import recommend_best_model
from functions.cross_validation import cross_validate_models

app = FastAPI(title="Model Recommender")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Model recommender is running"}

@app.post("/recommend")
async def recommend(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    problem_type: str = Form(""),
    metric: str = Form("")
):
    try:
    
        if not file.filename or not file.filename.lower().endswith(".csv"):
            raise HTTPException(status_code=400,detail="Upload a CSV file")

        #read csv which uploaded
        content = await file.read()
        df = pd.read_csv(BytesIO(content))

        if df.empty:
            raise ValueError("The Uploaded dataset is empty")

        analysis = analyze_dataset(df)

        if not problem_type:
            problem_type = detect_problem(df,target_column)

        if problem_type not in ["Classification","Regression"]:
            raise ValueError("Choose Classification or Regression")

        df = df.dropna(subset=[target_column]).copy()

        if df.empty:
            raise ValueError("No valid target values found")

        y = df[target_column]
        stratify_value = y if problem_type == "Classification" else None

        train_df,test_df = train_test_split(df,test_size=0.2,random_state=42,stratify=stratify_value)

        X_train,X_test,y_train,y_test,preprocessor = prepare_train_test(train_df,test_df,target_column)

        models = get_model(problem_type)

        #perform cross validation
        cv_result = cross_validate_models(train_df,target_column,problem_type,models,n_splits=5)

        #select best model using cross validation results
        cv_scores = cv_result["results"]

        recommendation = recommend_best_model(cv_scores,problem_type,metric or None)

        best_model_name = recommendation["Best_Model"]
        best_model = models[best_model_name]

        trained_model = train_models({best_model_name: best_model},X_train,y_train)

        final_results = evaluate_model(trained_model,X_test,y_test,problem_type)

        return {
            "data_analysis": analysis,
            "target column": target_column,
            "problem type": problem_type,
            "cross validation": cv_result,
            "recommendation": recommendation,
            "final test results": final_results
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(status_code=400,detail=str(error))