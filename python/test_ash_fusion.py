#!/usr/bin/env python3
"""
灰熔点预测功能测试脚本。
用法：在 coalmix/python 目录下执行
  .venv/bin/python test_ash_fusion.py
"""
import sys
import warnings

# 抑制 pkl 与当前 sklearn 版本不一致时的告警（模型仍可正常预测）
warnings.filterwarnings("ignore", message="Trying to unpickle estimator", category=UserWarning, module="sklearn")

# 1) 测试内嵌模型（不启动服务）
def test_internal():
    from app.models import CoalQuality
    from app.core.ash_fusion_client import build_ash_fusion_features, call_ash_fusion_service, is_ash_fusion_available
    from app.core.ash_fusion_internal import predict_ash_fusion

    print("=== 1. 内嵌灰熔点模型（进程内）===")
    coal = CoalQuality(
        coal_name="测试煤",
        sio2=48.98, al2o3=18.14, fe2o3=10.02, cao=12.38, mgo=1.36,
        so3=4.76, tio2=0.79, k2o=1.53, na2o=1.06, p2o5=0.67,
    )
    features = build_ash_fusion_features(coal)
    print(f"  灰成分特征（10 维）: {[round(x, 2) for x in features]}")

    rows = predict_ash_fusion([features], model="SVR")
    print(f"  预测结果 [FT, DT, ST, HT]: {rows[0]}")

    result = call_ash_fusion_service(features, model="SVR")
    print(f"  call_ash_fusion_service 返回: ft={result['ft']}, dt={result['dt']}, st={result['st']}, ht={result['ht']}, model={result['model']}")
    print("  内嵌模型测试通过。\n")


# 2) 测试 HTTP 接口（需先启动 uvicorn）
def test_api():
    import httpx

    url = "http://127.0.0.1:8000/api/v1/ashFusion/predict"
    body = {
        "coal": {
            "coal_name": "API测试煤",
            "sio2": 48.98, "al2o3": 18.14, "fe2o3": 10.02, "cao": 12.38, "mgo": 1.36,
            "so3": 4.76, "tio2": 0.79, "k2o": 1.53, "na2o": 1.06, "p2o5": 0.67,
        },
        "model": "SVR",
    }
    print("=== 2. HTTP 接口 POST /api/v1/ashFusion/predict ===")
    try:
        r = httpx.post(url, json=body, timeout=10.0)
        r.raise_for_status()
        data = r.json()
        print(f"  状态码: {r.status_code}")
        print(f"  返回 coal.ft: {data.get('coal', {}).get('ft')}")
        print(f"  返回 ft/dt/st/ht: {data.get('ft')}, {data.get('dt')}, {data.get('st')}, {data.get('ht')}")
        print("  API 测试通过。\n")
    except (httpx.ConnectError, httpx.RemoteProtocolError) as e:
        print("  未检测到运行中的服务或连接被断开，跳过 API 测试。请先执行: uvicorn app.main:app --reload\n")
    except Exception as e:
        print(f"  API 测试异常: {e}\n")
        raise


if __name__ == "__main__":
    test_internal()
    test_api()
    print("灰熔点预测功能测试完成。")
