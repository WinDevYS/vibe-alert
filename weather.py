"""서울의 현재 날씨(설명, 기온, 체감 온도, 습도)를 가져와서 출력합니다."""

import os  # 환경 변수를 읽기 위한 표준 라이브러리

import requests  # 인터넷에서 데이터를 받아 오는 라이브러리
from dotenv import load_dotenv  # .env 파일의 내용을 환경 변수로 불러오는 라이브러리

# 현재 날씨 API 주소
URL = "https://api.openweathermap.org/data/2.5/weather"

# 서울의 위도/경도 (문서에서 도시 이름 검색은 더 이상 권장하지 않아 좌표로 요청합니다)
SEOUL_LAT = 37.5665
SEOUL_LON = 126.9780


def get_weather():
    """서울의 현재 날씨를 딕셔너리로 돌려줍니다.

    실패하면 사용자에게 보여 줄 한국어 안내문이 담긴 RuntimeError 를 냅니다.
    (requests 의 에러 메시지에는 주소=API 키가 들어 있어서, 그대로 내보내지 않습니다.)
    """
    # 1) .env 파일을 읽어서 OPENWEATHER_API_KEY 를 가져옵니다.
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_API_KEY")

    # 2) 키가 없거나 비어 있으면 안내 문구와 함께 에러를 냅니다.
    if not api_key:
        raise RuntimeError(
            "API 키가 없습니다.\n"
            "1) 프로젝트 폴더의 .env 파일을 엽니다.\n"
            "2) OPENWEATHER_API_KEY= 뒤에 발급받은 키를 붙여 넣고 저장합니다.\n"
            "   (키는 https://openweathermap.org 에서 무료로 발급받을 수 있습니다.)"
        )

    # 3) 날씨를 요청합니다.
    #    units=metric -> 섭씨(℃), lang=kr -> 한국어 설명
    params = {
        "lat": SEOUL_LAT,
        "lon": SEOUL_LON,
        "appid": api_key,
        "units": "metric",
        "lang": "kr",
    }
    try:
        response = requests.get(URL, params=params, timeout=10)
        response.raise_for_status()  # 응답이 실패(401, 500 등)였다면 에러를 냅니다.
    except requests.exceptions.HTTPError as e:
        # 에러 메시지에는 주소(=API 키)가 들어 있어서, 상태 코드만 따로 보여 줍니다.
        status = e.response.status_code
        if status == 401:
            raise RuntimeError(
                "API 키가 올바르지 않거나 아직 활성화되지 않았습니다. (401)\n"
                "키를 다시 확인해 주세요. 새로 발급받은 키는 활성화에 최대 2시간이 걸릴 수 있습니다."
            ) from None
        raise RuntimeError(f"날씨 정보를 가져오지 못했습니다. (상태 코드: {status})") from None
    except requests.exceptions.RequestException:
        # 인터넷 연결 문제 등. 마찬가지로 에러 내용은 보여 주지 않습니다.
        raise RuntimeError("날씨 서버에 연결하지 못했습니다. 인터넷 연결을 확인해 주세요.") from None

    # 4) 응답(JSON)에서 필요한 값만 꺼내 돌려줍니다.
    data = response.json()
    return {
        "description": data["weather"][0]["description"],  # 날씨 설명
        "temp": data["main"]["temp"],  # 기온
        "feels_like": data["main"]["feels_like"],  # 체감 온도
        "humidity": data["main"]["humidity"],  # 습도(%)
    }


def main():
    try:
        weather = get_weather()
    except RuntimeError as e:
        print(e)
        return

    # 보기 좋게 출력합니다.
    print("서울 현재 날씨")
    print(f"  날씨: {weather['description']}")
    print(f"  기온: {weather['temp']:.1f}℃")
    print(f"  체감 온도: {weather['feels_like']:.1f}℃")
    print(f"  습도: {weather['humidity']}%")


if __name__ == "__main__":
    main()
