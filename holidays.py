"""2026년 한국 공휴일을 받아 와서 날짜와 한국어 이름을 출력합니다."""

import requests  # 인터넷에서 데이터를 받아 오는 라이브러리

# 공휴일 정보를 주는 API 주소 (국가: KR = 한국). {year} 자리에 연도가 들어갑니다.
URL = "https://date.nager.at/api/v3/PublicHolidays/{year}/KR"


def get_holidays(year):
    """해당 연도의 한국 공휴일 목록을 돌려줍니다. 각 항목은 {'date': 'YYYY-MM-DD', 'localName': ...} 모양입니다."""
    response = requests.get(URL.format(year=year), timeout=10)
    response.raise_for_status()  # 응답이 실패(404, 500 등)였다면 에러를 냅니다.
    return response.json()


def main():
    # 1) API 주소로 GET 요청을 보냅니다. 10초 안에 응답이 없으면 포기합니다.
    response = requests.get(URL.format(year=2026), timeout=10)

    # 2) 응답이 실패(404, 500 등)였다면 여기서 에러를 냅니다.
    response.raise_for_status()

    # 서버에서 응답한 JSON 문자열을 가공하지 않고 그대로 출력합니다.
    #    response.text = 서버가 보낸 글자 그대로 (아직 파이썬 리스트로 바꾸기 전)
    print(response.text)

    # 3) 응답 내용(JSON)을 파이썬 리스트로 바꿉니다.
    holidays = response.json()

    # 4) 공휴일을 하나씩 꺼내 "날짜  이름" 형태로 출력합니다.
    #    localName = 그 나라 말(한국어) 이름
    for holiday in holidays:
        print(f"{holiday['date']}  {holiday['localName']}")


if __name__ == "__main__":
    main()
