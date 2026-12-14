# CLAUDE.md

이 파일은 Claude Code(claude.ai/code)가 이 저장소(repository)에서 코드를 작업할 때 참고할 지침(guidance)을 담고 있습니다.

## 프로젝트 (Project)

날것 그대로의 HTTP(raw HTTP)를 탐구하는 작은 Python 학습 프로젝트입니다 (uv 프로젝트, `--no-package`, Python 3.13 이상). 빌드 단계(build step), 린터(linter), 테스트 모음(test suite)은 설정되어 있지 않습니다. 코드 주석(comment)과 사용자에게 보이는 문자열(user-facing string)은 한국어로 작성합니다. 이 규칙을 계속 지켜주세요.

의존성(dependencies)인 `requests`, `python-dotenv`는 설치되어 있지만, 아직 어떤 스크립트(script)에서도 사용하지 않습니다.

## 작업 규칙 (Working rules)

- 사용자는 코딩 초보자(beginner)입니다. 쉬운 한국어로 설명해주세요.
- 코드에는 한국어 주석(comment)을 작성하세요.
- Python은 `uv run`으로 실행하고, 패키지(package)는 `uv add`로 설치하세요.
- API 키(API key) 같은 비밀 값(secret)은 절대 코드에 직접 쓰지 마세요. `.env` 파일에서 불러오세요 (예: `python-dotenv` 사용).
- `.env` 파일의 내용은 절대 읽거나 출력하지 마세요. 키(key)는 사용자가 직접 채워 넣습니다.
- git 커밋 메시지(commit message)는 한국어로 작성하세요.

## 명령어 (Commands)

```powershell
uv sync                       # uv.lock 기준으로 .venv(가상환경)를 만들거나 새로 고침
uv add <package>              # 의존성(dependency) 추가
uv run mini_webserver.py      # http://127.0.0.1:8000 에서 서버 시작 (Ctrl+C로 종료)
uv run mini_webclient.py      # 두 번째 터미널에서: 서버로 GET 요청을 보내고 날것의 응답(raw response)을 출력
```

## 구조 (Architecture)

두 스크립트는 짝을 이루는 서버/클라이언트(server/client) 한 쌍이며, 코드에 고정된(hardcoded) 포트 `8000`을 통해서만 함께 동작합니다.

- [mini_webserver.py](mini_webserver.py) — `http.server.HTTPServer`와 `BaseHTTPRequestHandler`를 사용해, 어떤 경로(path)로 들어온 GET 요청이든 고정된 `text/plain` 메시지로 응답합니다. 호스트(host)·포트(port)·메시지(message)는 모듈 상수(module constant)인 `HOST`, `PORT`, `MESSAGE`입니다.
- [mini_webclient.py](mini_webclient.py) — 일부러 `requests`가 아닌 날것의 `socket`을 사용해서 HTTP/1.1 요청(request)을 직접 손으로 작성하고, 해석하지 않은(unparsed) 상태 줄(status line)·헤더(header)·본문(body)을 그대로 출력합니다. `localhost:8000`에 연결하며 `Connection: close`를 설정해서, `recv()`가 빈 값을 돌려줄 때까지 읽으면 끝나도록 했습니다.

한쪽 파일의 포트를 바꾸면 다른 쪽 파일도 같이 바꾸세요. 포트 번호가 두 파일에 중복되어 있고, 클라이언트의 `Host:` 헤더에도 들어 있습니다.

[main.py](main.py)는 `uv init`이 만든 그대로의 기본 파일(stub)이며, 서버/클라이언트 한 쌍과는 관련이 없습니다.
