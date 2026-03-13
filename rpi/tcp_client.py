import socket
import json
import time
from config import MIDDLEWARE_IP, TCP_SEND_PORT

def send_doorbell(images: list):
    """이미지 리스트를 미들웨어로 TCP 전송"""
    payload = json.dumps({
        "type": "doorbell",
        "images": images,
        "timestamp": time.strftime("%H:%M:%S")
    }).encode("utf-8")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((MIDDLEWARE_IP, TCP_SEND_PORT))

        sock.sendall(len(payload).to_bytes(4, byteorder="big"))
        sock.sendall(payload)
        sock.close()
        print(f"[TCP] 전송 완료 ({len(payload)} bytes, 이미지 {len(images)}장)")
    except Exception as e:
        print(f"[TCP 에러] {e}")