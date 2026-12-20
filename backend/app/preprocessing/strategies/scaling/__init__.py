from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler

SCALING_STRATEGIES = {
    "standard": lambda: StandardScaler(),
    "minmax":   lambda: MinMaxScaler(),
    "robust":   lambda: RobustScaler(),
}