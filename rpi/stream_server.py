from http.server import HTTPServer, BaseHTTPRequestHandler
import time
from config import MJPEG_PORT, STREAM_FPS
from camera import get_frame

class StreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type",
                             "multipart/x-mixed-replace; boundary=frame")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            try:
                while True:
                    frame = get_frame()

                    self.wfile.write(b"--frame\r\n")
                    self.wfile.write(b"Content-Type: image/jpeg\r\n")
                    self.wfile.write(
                        f"Content-Length: {len(frame)}\r\n\r\n".encode()
                    )
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")

                    time.sleep(1 / STREAM_FPS)

            except (BrokenPipeError, ConnectionResetError):
                print("[스트리밍] 클라이언트 연결 끊김")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

def start_stream_server():
    server = HTTPServer(("0.0.0.0", MJPEG_PORT), StreamHandler)
    print(f"[스트리밍] http://0.0.0.0:{MJPEG_PORT}/stream")
    server.serve_forever()