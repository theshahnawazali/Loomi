from sklearn.impute import SimpleImputer

IMPUTATION_STRATEGIES = {
    "mean":          lambda fill_value=None: SimpleImputer(strategy="mean"),
    "median":        lambda fill_value=None: SimpleImputer(strategy="median"),
    "most_frequent": lambda fill_value=None: SimpleImputer(strategy="most_frequent"),
    "constant":      lambda fill_value=None: SimpleImputer(strategy="constant", fill_value=fill_value),
}

# These strategies only work on numeric columns (the validator will use them)
NUMERIC_ONLY = {"mean", "median"}