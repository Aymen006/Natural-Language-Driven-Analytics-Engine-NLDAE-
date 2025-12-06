"""Model evaluation utilities (placeholder).
Compute RMSE, MAPE and other metrics for saved forecasting models.
"""

from sklearn.metrics import mean_squared_error
import numpy as np


def rmse(y_true, y_pred):
    return np.sqrt(mean_squared_error(y_true, y_pred))


if __name__ == '__main__':
    print("Evaluation utilities placeholder")
