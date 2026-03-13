import socket
import json
import asyncio
import subprocess
import os
import threading
from config import TCP_RECV_PORT, TTS_VOICE

async def _speak(text):
    import edge_tts
    output = "/tmp/tts_output.mp3"

    communicate = edge_tts.Communicate(text, voice=TTS_VOICE)
    await communicate.save(output)
    print("[TTS] 음성 생성 완료")

    subprocess.run(
        ["mpv", "--no-video", output],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    os.remove(output)
    print("[TTS] 재생 완료")

def speak(text):
    asyncio.run(_speak(text))

def start_tts_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", TCP_RECV_PORT))
    server.listen(1)
    print(f"[TTS] 수신 서버 대기중 (포트: {TCP_RECV_PORT})")

    while True:
        try:
            conn, addr = server.accept()

            length_data = conn.recv(4)
            if not length_data:
                conn.close()
                continue
            length = int.from_bytes(length_data, byteorder="big")

            data = b""
            while len(data) < length:
                chunk = conn.recv(min(4096, length - len(data)))
                if not chunk:
                    break
                data += chunk
            conn.close()

            message = json.loads(data.decode("utf-8"))
            text = message.get("text", "")
            print(f"[TTS] 수신: {text}")

            if text:
                threading.Thread(target=speak, args=(text,), daemon=True).start()

        except Exception as e:
            print(f"[TTS 에러] {e}")