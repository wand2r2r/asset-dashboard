"""
원/달러(KRW=X) 3년(756거래일) 이동평균 및 환율 틸팅 레짐 자동 업데이트 스크립트
GitHub Actions에서 매 영업일 자동 실행되어 data/fx_data.json을 갱신합니다.
"""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pandas as pd
import yfinance as yf

FX_BAND = 3.0        # 3년 이동평균 ±3% 중립 밴드
MA_TRADING_DAYS = 756  # 약 3년 (252거래일 * 3)

def main():
    # 최근 5년치 일간 원/달러 종가 다운로드 (3년 이평 + 36개월 차트 여유분 확보)
    df = yf.download("KRW=X", period="7y", interval="1d", auto_adjust=True, progress=False)
    if df.empty:
        raise RuntimeError("Yahoo Finance에서 KRW=X 데이터를 불러오지 못했습니다.")

    close = df["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close = close.dropna().sort_index()

    ma3y = close.rolling(MA_TRADING_DAYS, min_periods=500).mean()

    latest_date = close.index[-1]
    latest_fx = float(close.iloc[-1])
    latest_ma3y = float(ma3y.iloc[-1])
    dev_pct = (latest_fx / latest_ma3y - 1.0) * 100.0

    if dev_pct > FX_BAND:
        regime = "weak_krw"
        regime_label = "원화 약세 (고환율: +3% 초과)"
        krw_share, usd_share = 0.65, 0.35
    elif dev_pct < -FX_BAND:
        regime = "strong_krw"
        regime_label = "원화 강세 (저환율: -3% 미만)"
        krw_share, usd_share = 0.35, 0.65
    else:
        regime = "neutral_fx"
        regime_label = "중립 구간 (±3% 이내)"
        krw_share, usd_share = 0.50, 0.50

    # 최근 36개월 월말 차트 데이터 생성
    hist_df = pd.DataFrame({"usdkrw": close, "ma3y": ma3y}).dropna()
    try:
        hist_m = hist_df.resample("ME").last().tail(36)
    except ValueError:
        hist_m = hist_df.resample("M").last().tail(36)

    history_36m = [
        {
            "date": dt.strftime("%Y-%m"),
            "usdkrw": round(float(row["usdkrw"]), 2),
            "ma3y": round(float(row["ma3y"]), 2),
        }
        for dt, row in hist_m.iterrows()
    ]

    kst = timezone(timedelta(hours=9))
    now_kst = datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

    payload = {
        "updated_at_kst": now_kst,
        "as_of_date": latest_date.strftime("%Y-%m-%d"),
        "usdkrw": round(latest_fx, 2),
        "ma3y": round(latest_ma3y, 2),
        "dev_pct": round(dev_pct, 2),
        "fx_band": FX_BAND,
        "regime": regime,
        "regime_label": regime_label,
        "krw_share": krw_share,
        "usd_share": usd_share,
        "history_36m": history_36m,
    }

    out_path = Path("data/fx_data.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Updated {out_path}: USD/KRW={latest_fx:.2f}, 3Y MA={latest_ma3y:.2f} ({dev_pct:+.2f}%, {regime})")

if __name__ == "__main__":
    main()
