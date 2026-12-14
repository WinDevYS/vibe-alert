"""날씨, 환율, 다음 공휴일을 한 화면에 보여 주는 '아침 알리미'."""

import os  # 환경 변수를 읽기 위한 표준 라이브러리
from datetime import date
from functools import cache  # 같은 요청의 결과를 기억해 두는 도구

import requests  # 인터넷 에러 종류를 구분하기 위해 가져옵니다.
from dotenv import load_dotenv  # .env 파일의 내용을 환경 변수로 불러오는 라이브러리

from exchange import CURRENCIES, get_krw_rate  # 환율 (exchange.py 재사용)
from holidays import get_holidays  # 공휴일 (holidays.py 재사용)
from weather import get_weather  # 날씨 (weather.py 재사용)

# .env 에 TARGET_USD_RATE 가 없을 때 쓰는 기준 환율(원)
DEFAULT_TARGET_USD_RATE = 1350


@cache
def cached_weather():
    """날씨를 한 번만 가져옵니다. ([날씨] 구역과 [알림] 구역이 같이 쓰므로 API 호출을 아낍니다.)"""
    return get_weather()


@cache
def cached_krw_rate(code):
    """환율을 한 번만 가져옵니다. ([환율] 구역과 [알림] 구역이 같이 쓰므로 API 호출을 아낍니다.)"""
    return get_krw_rate(code)


def read_target_usd_rate():
    """.env 의 TARGET_USD_RATE 를 읽어 (기준 환율, 안내 문구 또는 None)으로 돌려줍니다."""
    load_dotenv()
    text = os.getenv("TARGET_USD_RATE")

    # 값이 없거나 비어 있으면 기본값을 조용히 사용합니다.
    if not text or not text.strip():
        return DEFAULT_TARGET_USD_RATE, None

    try:
        # "1,350" 처럼 쉼표가 들어 있어도 읽을 수 있게 쉼표를 지웁니다.
        target = float(text.strip().replace(",", ""))
    except ValueError:
        target = 0

    # 숫자가 아니거나 0 이하이면 기본값을 쓰고, 왜 그런지 알려 줍니다.
    if target <= 0:
        notice = f"TARGET_USD_RATE 값이 올바른 숫자가 아니라서 {DEFAULT_TARGET_USD_RATE:,}원을 기준으로 합니다."
        return DEFAULT_TARGET_USD_RATE, notice
    return target, None


def format_won(amount):
    """1350.0 -> '1,350', 1350.5 -> '1,350.5' 처럼 보기 좋게 바꿉니다."""
    if amount == int(amount):
        return f"{int(amount):,}"
    return f"{amount:,}"


def alert_lines():
    """[알림] 구역에 보여 줄 줄들을 만듭니다. 알릴 것이 없으면 그렇다고 알려 줍니다."""
    lines = []

    # 1) 환율 알림: 달러 환율이 기준 환율 이하인지 확인합니다.
    target, notice = read_target_usd_rate()
    if notice:
        lines.append(notice)
    try:
        usd_won, _ = cached_krw_rate("USD")
        if usd_won <= target:
            lines.append(f"달러 환율이 {format_won(target)}원 이하입니다. 환전하기 좋은 때입니다!")
    except Exception:
        pass  # 환율을 못 가져온 이유는 [환율] 구역에 나오므로 여기서는 알림만 건너뜁니다.

    # 2) 날씨 알림: 날씨 설명에 "비"나 "눈"이 들어 있는지 확인합니다.
    try:
        description = cached_weather()["description"]
        if "비" in description or "눈" in description:
            lines.append("우산을 챙기세요!")
    except Exception:
        pass  # 날씨를 못 가져온 이유는 [날씨] 구역에 나오므로 여기서는 알림만 건너뜁니다.

    if not lines:
        lines.append("지금은 특별한 알림이 없습니다.")
    return lines


def weather_lines():
    """[날씨] 구역에 보여 줄 줄들을 만듭니다."""
    weather = cached_weather()
    return [
        f"서울: {weather['description']}",
        f"기온 {weather['temp']:.1f}℃ (체감 {weather['feels_like']:.1f}℃), 습도 {weather['humidity']}%",
    ]


def exchange_lines():
    """[환율] 구역에 보여 줄 줄들을 만듭니다."""
    lines = []
    for code, name, unit in CURRENCIES:
        rate, rate_date = cached_krw_rate(code)
        won = rate * unit  # 100엔처럼 기준 단위에 맞춰 원화로 계산
        lines.append(f"{name} {unit} {code} = {won:,.2f}원 ({rate_date} 기준)")
    return lines


def find_next_holiday(today):
    """오늘(포함) 이후 가장 가까운 공휴일을 (날짜, 이름)으로 돌려줍니다. 없으면 None."""
    # 올해 공휴일이 이미 다 지났을 수 있으니(예: 12월 말) 내년 것까지 확인합니다.
    for year in (today.year, today.year + 1):
        upcoming = []
        for holiday in get_holidays(year):
            holiday_date = date.fromisoformat(holiday["date"])  # "2026-12-25" -> 날짜
            if holiday_date >= today:
                upcoming.append((holiday_date, holiday["localName"]))
        if upcoming:
            return min(upcoming)  # 날짜가 가장 빠른 것
    return None


def holiday_lines(today):
    """[다음 공휴일] 구역에 보여 줄 줄들을 만듭니다."""
    found = find_next_holiday(today)
    if found is None:
        return ["다가오는 공휴일 정보가 없습니다."]

    holiday_date, name = found
    days_left = (holiday_date - today).days
    if days_left == 0:
        left_text = "오늘입니다!"
    else:
        left_text = f"{days_left}일 남음"
    return [f"{name} ({holiday_date.isoformat()}) - {left_text}"]


def show_section(title, make_lines):
    """구역 하나를 출력합니다. 도중에 실패해도 에러 문구만 보여 주고 넘어갑니다."""
    print(f"[{title}]")
    try:
        lines = make_lines()
    except RuntimeError as e:
        # weather.py 가 사용자용으로 만들어 둔 안내문 (API 키 없음 등)
        lines = [str(e)]
    except requests.exceptions.RequestException:
        # 인터넷 끊김, 시간 초과, 서버 오류 등
        lines = ["정보를 가져오지 못했습니다. 인터넷 연결을 확인해 주세요."]
    except Exception:
        # 예상하지 못한 문제(응답 모양이 달라진 경우 등)도 다른 구역을 막지 않게 합니다.
        lines = ["정보를 처리하는 중 문제가 생겼습니다."]

    for line in lines:
        print(f"  {line}")
    print()  # 구역 사이 빈 줄


def main():
    today = date.today()
    print(f"=== 아침 알리미 ({today.isoformat()}) ===")
    print()

    show_section("알림", alert_lines)
    show_section("날씨", weather_lines)
    show_section("환율", exchange_lines)
    show_section("다음 공휴일", lambda: holiday_lines(today))


if __name__ == "__main__":
    main()
