"""HTTP GET 요청에 간단한 문구로 응답하는 미니 웹서버."""

from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8000
MESSAGE = "안녕하세요! 미니 웹서버입니다."


class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = MESSAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    server = HTTPServer((HOST, PORT), SimpleHandler)
    print(f"서버 실행 중: http://{HOST}:{PORT}  (종료: Ctrl+C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
