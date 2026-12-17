import numpy as np

from sklearn.metrics import confusion_matrix
from sklearn.metrics import precision_recall_fscore_support
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import cohen_kappa_score

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score

def evaluate_model(trained_models,X_test,y_test,problem_type):
    results = {}

    for name,model in trained_models.items():
        y_pred = model.predict(X_test)

        if problem_type == "Classification":
            # calculate weighted metrics
            accuracy = accuracy_score(y_test,y_pred) #how many correct in total predictions
            precision = precision_score(y_test,y_pred,average="weighted",zero_division=0) #how any correct inwhose model predic positive
            recall = recall_score(y_test,y_pred,average="weighted",zero_division=0) #how many get in actaul pos
            f1 = f1_score(y_test,y_pred,average="weighted",zero_division=0) #Comined measure of presicion and recall

            #get all classes present in actual test data
            classes = np.unique(y_test) 
        
            class_precision,class_recall,class_f1,_ = (
                precision_recall_fscore_support(y_test,y_pred,labels=classes,zero_division=0)
            )
            class_wise_metrics = {}
            for i,class_label in enumerate(classes):
                class_wise_metrics[str(class_label)] = {
                    "Precision": round(float(class_precision[i]),4),
                    "Recall": round(float(class_recall[i]),4),
                    "F1 Score": round(float(class_f1[i]),4)
                }

            #store the exixting weighted metrics
            results[name] = {
                "Accuracy": round(accuracy,4),
                "Precision": round(precision,4),
                "Recall": round(recall,4),
                "F1 Score": round(f1,4),
                "Cohen Kappa": round(cohen_kappa_score(y_test,y_pred),4
                                    ),"Confusion Matrix": confusion_matrix(y_test,y_pred).tolist(),
                                    "Class_Wise_Metrics": class_wise_metrics
            }

            #identify pos class for bin classifiction
            if len(classes) == 2:
                if 1 in classes:
                    positive_label = 1
                else:
                    positive_label = classes[-1]
                positive_index = list(classes).index(positive_label)

                results[name]["Positive_Class_Label"] = str(positive_label)

                results[name]["Positive_Class_Precision"] = round(float(class_precision[positive_index]),4)
                results[name]["Positive_Class_Recall"] = round(float(class_recall[positive_index]),4)
                results[name]["Positive_Class_F1"] = round(float(class_f1[positive_index]),4)
                
        elif problem_type == "Regression":
            mse = mean_squared_error(y_test,y_pred)

            results[name] = {
                "MAE": round(mean_absolute_error(y_test,y_pred),4), #avg diff bet actual and pred
                "RMSE": round(float(np.sqrt(mse)),4), #it mesures target variable
                "R2 Score": round(r2_score(y_test,y_pred),4) #explain mode data variation
            }

        else:
            raise ValueError("Problem type must be Classification or Regression")

    return results