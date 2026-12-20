from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

ENCODING_STRATEGIES = {
    "onehot" : lambda : OneHotEncoder(handle_unknown='ignore',sparse_output=False),
    "ordinal" : lambda : OrdinalEncoder(handle_unknown='use_encoded_value',unknown_value=-1)
}