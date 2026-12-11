import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluate_prediction_model(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if len(actual) == 0 or len(actual) != len(predicted):
        raise ValueError("Actual and predicted must have the same non-zero length.")
    mse = mean_squared_error(actual, predicted)
    result = {
        "mae": round(mean_absolute_error(actual, predicted), 2),
        "mse": round(mse, 2),
        "rmse": round(float(np.sqrt(mse)), 2),
        "r2": round(r2_score(actual, predicted), 3) if len(actual) > 1 else None
    }
    print(result)
    return result

if __name__ == "__main__":
    evaluate_prediction_model([5000, 5500, 6000, 6500], [5100, 5400, 6100, 6400])
