"""달러·유로·엔이 각각 몇 원인지 가져와서 기준 날짜와 함께 출력합니다."""

import requests  # 인터넷에서 데이터를 받아 오는 라이브러리

# 환율 API 주소 (frankfurter v2, API 키 필요 없음)
URL = "https://api.frankfurter.dev/v2/rates"

# (통화 코드, 화면에 보여 줄 이름, 몇 단위 기준인지)
# 엔화는 우리나라에서 보통 100엔 기준으로 말하므로 100으로 둡니다.
CURRENCIES = [
    ("USD", "미국 달러", 1),
    ("EUR", "유로", 1),
    ("JPY", "일본 엔", 100),
]


def get_krw_rate(code):
    """통화 1단위가 몇 원인지와 기준 날짜를 돌려줍니다."""
    # 1) "code 1단위 = 몇 KRW?" 를 API에 물어봅니다. 10초 안에 응답이 없으면 포기합니다.
    response = requests.get(URL, params={"base": code, "quotes": "KRW"}, timeout=10)

    # 2) 응답이 실패(404, 500 등)였다면 여기서 에러를 냅니다.
    response.raise_for_status()

    # 3) 응답은 [{"date": ..., "base": ..., "quote": ..., "rate": ...}] 모양의 리스트입니다.
    data = response.json()[0]
    return data["rate"], data["date"]


def main():
    for code, name, unit in CURRENCIES:
        rate, date = get_krw_rate(code)

        # 4) 기준 단위(예: 100엔)에 맞춰 원화 금액을 계산합니다.
        won = rate * unit

        # 5) "2026-12-14 기준  미국 달러 1 USD = 1,324.87원" 모양으로 출력합니다.
        print(f"{date} 기준  {name} {unit} {code} = {won:,.2f}원")


if __name__ == "__main__":
    main()
