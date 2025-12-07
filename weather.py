import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import pytz

# 気象庁のXML基礎URL
BASE_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/"

# 都道府県コード
PREF_CODES = {
    "東京": "130000",
    "滋賀": "250000",
    # 必要に応じて追加
}

def get_weather(city_name: str):
    # 都道府県を探す
    prefecture_code = None
    for pref, code in PREF_CODES.items():
        if pref in city_name:
            prefecture_code = code
            break
    if not prefecture_code:
        return f"{city_name} の位置情報・観測所が見つかりませんでした。"

    # XMLデータ取得（1時間ごとの気象データ）
    url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{prefecture_code}.json"
    try:
        res = requests.get(url)
        res.raise_for_status()
    except Exception as e:
        return f"天気情報の取得に失敗しました: {e}"

    data = res.json()

    # 今日・明日の日付
    tz = pytz.timezone("Asia/Tokyo")
    now = datetime.now(tz)
    today_str = now.strftime("%Y-%m-%d")
    tomorrow_str = (now + timedelta(days=1)).strftime("%Y-%m-%d")

    weather_msg = f"{city_name} の天気情報:\n"

    # 時間ごとの気温・降水確率のサンプル抽出
    for day_data in data[:2]:  # 今日と明日
        date = day_data["timeSeries"][0]["timeDefines"][0][:10]  # YYYY-MM-DD
        temps = []
        pops = []
        for ts in day_data["timeSeries"]:
            if "temp" in ts["areas"][0]:
                temps = ts["areas"][0]["temps"]  # 1時間ごとの気温
            if "pops" in ts["areas"][0]:
                pops = ts["areas"][0]["pops"]  # 3時間ごとの降水確率

        if temps:
            temp_max = max(int(t) for t in temps if t != "")
            temp_min = min(int(t) for t in temps if t != "")
            weather_msg += f"{date}の最高気温: {temp_max}°C, 最低気温: {temp_min}°C\n"
            weather_msg += "1時間ごとの気温:\n"
            for i, t in enumerate(temps):
                if t != "":
                    weather_msg += f"{i:02d}時: {t}°C\n"

        if pops:
            weather_msg += "3時間ごとの降水確率:\n"
            for i in range(0, len(pops), 3):
                weather_msg += f"{i:02d}時: {pops[i]}%\n"

    return weather_msg
