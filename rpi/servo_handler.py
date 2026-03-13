"""
servo_handler.py - 서보모터 제어 (문 열기/닫기)
GPIO BCM 18 (하드웨어 PWM 지원 핀)
"""

import RPi.GPIO as GPIO
import time
import threading

SERVO_PIN = 18
OPEN_ANGLE = 90     # 열림 각도
CLOSE_ANGLE = 0     # 닫힘 각도
AUTO_CLOSE_SEC = 5  # 자동 닫힘 (초)

_pwm = None
_lock = threading.Lock()
_close_timer = None


def init():
    global _pwm
    GPIO.setup(SERVO_PIN, GPIO.OUT)
    _pwm = GPIO.PWM(SERVO_PIN, 50)  # 서보 50Hz
    _pwm.start(0)
    _set_angle(CLOSE_ANGLE)
    _pwm.ChangeDutyCycle(0)  # 떨림 방지
    print(f"[SERVO] 초기화 완료 (BCM {SERVO_PIN})")


def _set_angle(angle):
    """각도 → 듀티사이클 변환 후 적용"""
    if _pwm is None:
        return
    # SG90 기준: 2.5%(0도) ~ 12.5%(180도)
    duty = 2.5 + (angle / 180.0) * 10.0
    _pwm.ChangeDutyCycle(duty)
    time.sleep(0.5)
    _pwm.ChangeDutyCycle(0)  # 떨림 방지


def open_door():
    """문 열기 (자동 닫힘 포함)"""
    global _close_timer

    with _lock:
        # 기존 자동닫힘 타이머 취소
        if _close_timer:
            _close_timer.cancel()

        print("[SERVO] 문 열기")
        _set_angle(OPEN_ANGLE)

        # 일정 시간 후 자동 닫기
        _close_timer = threading.Timer(AUTO_CLOSE_SEC, close_door)
        _close_timer.daemon = True
        _close_timer.start()


def close_door():
    """문 닫기"""
    with _lock:
        print("[SERVO] 문 닫기")
        _set_angle(CLOSE_ANGLE)


def cleanup():
    global _close_timer
    if _close_timer:
        _close_timer.cancel()
    if _pwm:
        _pwm.stop()