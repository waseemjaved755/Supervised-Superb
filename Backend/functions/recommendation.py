def recommend_best_model(results,problem_type,metric=None):
    if not results:
        raise ValueError("No evaluation results available")

    if problem_type == "Classification":
        if metric is None:
            metric = "F1 Score" #make f1 for default metric weight 

        if metric not in ["Accuracy","Precision","Recall","F1 Score","Cohen Kappa"]:
            raise ValueError("Invalid classification metric")

        best_model = max(results,key=lambda name: results[name][metric])

    elif problem_type == "Regression":
        if metric is None:
            metric = "MAE" # make MAE default
        
        if metric not in ["MAE","RMSE","R2 Score"]:
            raise ValueError("Invalid regression metric")

        if metric in ["MAE","RMSE"]:
            best_model = min(results,key=lambda name: results[name][metric])

        else:
            best_model = max(results,key=lambda name: results[name][metric])

    else:
        raise ValueError("Problem type must be Classification or Regression")

    recommendation = {
        "Best_Model": best_model,
        "Problem_type": problem_type,
        "Selected_metric": metric,
        "Best_Score": results[best_model][metric],
        "All_results": results
    }

    return recommendation