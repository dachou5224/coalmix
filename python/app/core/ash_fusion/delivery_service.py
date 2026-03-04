# coding=utf-8
"""
内嵌灰熔点预测逻辑，源自 nice2-py-develop/service/DeliveryService2.py。
模型文件从当前目录下的 runtime_model/ 加载，如 SVR_FT.pkl 等。
"""
import os
import pickle
import sys
import argparse
import numpy as np
import pandas as pd

FEATURE_NAMES = ["SiO2", "Al2O3", "Fe2O3", "CaO", "MgO", "SO3", "TiO2", "K2O", "Na2O", "P2O5"]
TARGETS = ["FT", "DT", "ST", "HT"]


def _get_runtime_model_dir() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "runtime_model")


def calculate(data_rows, model: str):
    """
    使用指定模型对灰成分数据预测 FT/DT/ST/HT。
    data_rows: list[list[float]]，每行 10 个特征（与 FEATURE_NAMES 顺序一致）
    model: 模型名，如 SVR, KNNR, XGBR, RFR
    返回: list[list]，每行为 [ft, dt, st, ht]（字符串数字）
    """
    runtime_dir = _get_runtime_model_dir()
    # pkl 可能引用训练时的顶层模块 "model"，将 stub 加入 path 以便反序列化
    _this_dir = os.path.dirname(os.path.abspath(__file__))
    _stub_dir = os.path.join(_this_dir, "stub")
    if _stub_dir not in sys.path:
        sys.path.insert(0, _stub_dir)

    res = []
    # 逐个目标温度加载对应的运行时模型，按顺序累积预测结果
    for target in TARGETS:
        model_path = os.path.join(runtime_dir, f"{model}_{target}.pkl")
        if not os.path.isfile(model_path):
            raise FileNotFoundError(f"灰熔点模型文件不存在: {model_path}")
        with open(model_path, "rb") as f:
            loaded_model = pickle.load(f)
        df = pd.DataFrame(data_rows, columns=FEATURE_NAMES)
        prediction = loaded_model.predict(df)
        for p in prediction:
            res.append("%.0f" % p)

    # res = [ft1, ft2, ..., ftn, dt1, ..., dtn, st1, ..., htn]，reshape 为 (n, 4)
    arr = np.array(res)
    result_data = pd.DataFrame(
        arr.reshape(4, -1).T,
        columns=TARGETS,
    ).values.tolist()
    return result_data


class DeliveryService:
    """与 DeliveryService2 兼容的类接口。"""

    @classmethod
    def calculate(cls, inputs: dict):
        datas = inputs["data"]
        model = inputs["model"]
        res = calculate(datas, model)
        return repr(res)
