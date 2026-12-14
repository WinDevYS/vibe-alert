"""http://localhost:8000 에 GET 요청을 보내고, 서버의 응답을 그대로 출력하는 클라이언트."""

import socket  # 네트워크 통신(TCP 연결)을 위한 표준 라이브러리


def main():
    # 1) TCP 소켓을 만들고 localhost:8000 서버에 연결합니다.
    #    AF_INET = IPv4, SOCK_STREAM = TCP
    #    with 문을 쓰면 블록이 끝날 때 소켓이 자동으로 닫힙니다.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect(("localhost", 8000))

        # 2) HTTP 요청 메시지를 만들어 보냅니다.
        #    줄바꿈은 반드시 \r\n 이고, 마지막의 빈 줄(\r\n\r\n)이 "헤더 끝" 신호입니다.
        #    Connection: close -> 응답을 다 보내면 서버가 연결을 끊게 합니다.
        request = (
            "GET / HTTP/1.1\r\n"
            "Host: localhost:8000\r\n"
            "Connection: close\r\n"
            "\r\n"
        )
        sock.sendall(request.encode("ascii"))  # 소켓은 글자가 아닌 바이트만 보낼 수 있음

        # 3) 서버가 연결을 끊을 때까지(recv 가 빈 바이트를 돌려줄 때까지) 응답을 모읍니다.
        response = b""
        while True:
            data = sock.recv(4096)
            if not data:
                break
            response += data

    # 4) 상태 라인, 헤더, 본문을 가공하지 않고 서버가 보낸 그대로 출력합니다.
    print(response.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
