# 从 nice2-py-develop/model/base_model.py 复制，供 pkl 反序列化及 predict 调用。
from typing import Any
import pandas as pd


class ModelRuntime:
    def __init__(self, model, feature_compose, feature_decompose, x_scaler, y_scaler):
        self.model = model
        self.feature_compose = feature_compose
        self.feature_decompose = feature_decompose
        self.x_scaler = x_scaler
        self.y_scaler = y_scaler

    def predict(self, x):
        x = self.feature_compose(x)
        x = self.feature_decompose(x)
        feature_name = x.columns.values
        x = self.x_scaler.transform(x.values)
        x = pd.DataFrame(x, columns=feature_name)
        y_predict = self.model.predict(x)
        y_predict = y_predict.reshape(-1, 1)
        y_predict = self.y_scaler.inverse_transform(y_predict).ravel()
        return y_predict


class FeatureDecompose:
    def __init__(self, **kwargs) -> None:
        self.kwargs = kwargs

    def __call__(self, feature) -> Any:
        if not self.kwargs:
            return feature
        elif list(self.kwargs.keys())[0] == "pca":
            pca = self.kwargs["pca"]
            feature = pca.transform(feature)
            return pd.DataFrame(
                feature,
                columns=["feature {}".format(i) for i in range(1, feature.shape[1] + 1)],
            )
        elif list(self.kwargs.keys())[0] == "drop_feature":
            drop_feature = self.kwargs["drop_feature"]
            for f in drop_feature:
                feature = feature.drop(f, axis=1)
            return feature
        return feature


class FeatureCompose:
    def __call__(self, feature) -> Any:
        feature = feature.copy()
        feature["Dolomite"] = (feature["CaO"] + feature["MgO"]) / (
            feature["Fe2O3"]
            + feature["CaO"]
            + feature["MgO"]
            + feature["Na2O"]
            + feature["K2O"]
        )
        feature["R250"] = (feature["Al2O3"] + feature["SiO2"]) / (
            feature["Al2O3"]
            + feature["SiO2"]
            + feature["CaO"]
            + feature["Fe2O3"]
        )
        feature["CaO+Fe2O3+MgO"] = (
            feature["CaO"] + feature["Fe2O3"] + feature["MgO"]
        )
        feature["Acid"] = feature["Al2O3"] + feature["SiO2"] + feature["TiO2"]
        feature["Base"] = (
            feature["Fe2O3"]
            + feature["CaO"]
            + feature["MgO"]
            + feature["Na2O"]
            + feature["K2O"]
        )
        feature["SiO2+Al2O3"] = feature["SiO2"] + feature["Al2O3"]
        feature["SiO2/Al2O3"] = feature["SiO2"] / feature["Al2O3"]
        feature["SiO2/Al2O3"] = feature["SiO2/Al2O3"].fillna(0)
        feature["Acid/Base"] = feature["Acid"] / feature["Base"]
        feature["Acid/Base"] = feature["Acid/Base"].fillna(0)
        return feature
