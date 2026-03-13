"""
main.py - AI 인터폰 RPi 통합 실행
"""

import RPi.GPIO as GPIO
import signal
import sys
import threading

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

import camera
import gpio_handler
import buzzer_handler
import servo_handler
import command_receiver
import stream_server
import config
from tcp_client import send_doorbell


def on_button_press():
    print("[MAIN] 버튼 → 캡처 시작")
    images = camera.capture_images(count=2)
    send_doorbell(images)


def cleanup(sig=None, frame=None):
    print("\n[MAIN] 종료 중...")
    camera.stop_camera()
    servo_handler.cleanup()
    buzzer_handler.cleanup()
    gpio_handler.cleanup()
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    print("=" * 50)
    print("  AI 스마트 인터폰 - 라즈베리파이")
    print("=" * 50)

    # 1) 부저 초기화
    buzzer_handler.init()

    # 2) 서보모터 초기화
    servo_handler.init()

    # 3) 카메라 초기화
    camera.init_camera()

    # 4) GPIO 버튼 핸들러
    gpio_handler.init_gpio(on_button_press)

    # 5) 명령 수신 서버 (부저+서보, :9001)
    command_receiver.start(port=config.TCP_RECV_PORT)

    # 6) MJPEG 스트리밍 서버
    threading.Thread(
        target=stream_server.start_stream_server,
        daemon=True
    ).start()

    print("[MAIN] 모든 모듈 시작 완료. Ctrl+C로 종료.")
    signal.pause()


if __name__ == "__main__":
    main()