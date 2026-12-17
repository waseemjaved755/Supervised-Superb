from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
#import regression models
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor

def get_model(problem_type):
    if problem_type == "Classification":
        models = {
            "Logistic Regression": LogisticRegression(max_iter=1000),
            "Decision Tree": DecisionTreeClassifier(random_state=42),
            "Random Forest": RandomForestClassifier(random_state=42),
            "KNN": KNeighborsClassifier()
        }

    elif problem_type == "Regression":
        models = {
            "Linear Regression": LinearRegression(),
            "Decision Tree": DecisionTreeRegressor(random_state=42),
            "Random Forest": RandomForestRegressor(random_state=42),
            "KNN": KNeighborsRegressor()
        }

    else:
        raise ValueError("Problem type must e Classification or Regression")

    return models

def train_models(models,X_train,y_train):
    trained_models = {}

    for name,model in models.items():
        model.fit(X_train,y_train)
        trained_models[name] = model

    return trained_models

def model_pred(trained_models,X_test):
    predictions = {}

    for name,model in trained_models.items():
        y_pred = model.predict(X_test)
        predictions[name] = y_pred #save prredictions in model name

    return predictions 