"""
command_receiver.py - 미들웨어로부터 명령 수신 (TCP :9001)

수신 JSON 예시:
  { "type": "buzzer", "pattern": "warning" }
  { "type": "servo", "action": "open" }
  { "type": "servo", "action": "close" }
"""

import socket
import struct
import json
import threading
import buzzer_handler
import servo_handler


def start(host="0.0.0.0", port=9001):
    def _run():
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(1)
        print(f"[CMD_RECV] 명령 수신 대기 :{port}")

        while True:
            conn, addr = server.accept()
            print(f"[CMD_RECV] 연결: {addr}")
            threading.Thread(
                target=_handle_client, args=(conn,), daemon=True
            ).start()

    t = threading.Thread(target=_run, daemon=True)
    t.start()


def _handle_client(conn):
    try:
        while True:
            header = _recv_exact(conn, 4)
            if not header:
                break
            length = struct.unpack(">I", header)[0]

            body = _recv_exact(conn, length)
            if not body:
                break

            msg = json.loads(body.decode("utf-8"))
            print(f"[CMD_RECV] 수신: {msg}")

            cmd_type = msg.get("type")

            if cmd_type == "buzzer":
                pattern = msg.get("pattern", "warning")
                if pattern == "alert":
                    buzzer_handler.play_alert()
                else:
                    buzzer_handler.play_warning()
                print(f"[CMD_RECV] 부저 재생: {pattern}")

            elif cmd_type == "servo":
                action = msg.get("action", "open")
                if action == "close":
                    servo_handler.close_door()
                else:
                    servo_handler.open_door()
                print(f"[CMD_RECV] 서보: {action}")

            else:
                print(f"[CMD_RECV] 알 수 없는 타입: {cmd_type}")

    except Exception as e:
        print(f"[CMD_RECV] 에러: {e}")
    finally:
        conn.close()


def _recv_exact(conn, n):
    data = b""
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk:
            return None
        data += chunk
    return data