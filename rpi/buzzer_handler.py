"""
buzzer_handler.py - 패시브 부저 PWM 경고음 제어
GPIO BCM 27, 패시브 부저 (PWM 주파수로 음 조절)
"""

import RPi.GPIO as GPIO
import time
import threading

BUZZER_PIN = 27

# 음계 주파수 (Hz)
NOTE = {
    "C4": 262, "D4": 294, "E4": 330, "F4": 349,
    "G4": 392, "A4": 440, "B4": 494,
    "C5": 523, "D5": 587, "E5": 659, "F5": 698,
    "G5": 784, "A5": 880, "B5": 988,
    "C6": 1047,
    "REST": 0,
}

# 경고음 패턴 정의: (음이름, 지속시간(초))
# "삐비삑!" 느낌의 경고음
WARNING_PATTERN = [
    ("E5", 0.15),
    ("REST", 0.05),
    ("E5", 0.15),
    ("REST", 0.05),
    ("G5", 0.12),
    ("REST", 0.04),
    ("E5", 0.1),
    ("REST", 0.03),
    ("C6", 0.25),
    ("REST", 0.08),
    ("G5", 0.15),
    ("REST", 0.05),
    ("C6", 0.3),
]

# 좀 더 강한 경고 (반복 호출 시 사용 가능)
ALERT_PATTERN = [
    ("C6", 0.1),
    ("REST", 0.05),
    ("C6", 0.1),
    ("REST", 0.05),
    ("C6", 0.1),
    ("REST", 0.15),
    ("C6", 0.1),
    ("REST", 0.05),
    ("C6", 0.1),
    ("REST", 0.05),
    ("C6", 0.1),
]

_pwm = None
_lock = threading.Lock()
_playing = False


def init():
    """부저 GPIO 초기화 (main.py에서 GPIO.setmode 이후 호출)"""
    global _pwm
    GPIO.setup(BUZZER_PIN, GPIO.OUT)
    _pwm = GPIO.PWM(BUZZER_PIN, 440)  # 초기 주파수 (의미 없음)
    print(f"[BUZZER] 초기화 완료 (BCM {BUZZER_PIN})")


def _play_pattern(pattern):
    """패턴 재생 (내부용, 별도 스레드에서 실행)"""
    global _playing
    if _pwm is None:
        print("[BUZZER] 초기화되지 않음")
        return

    with _lock:
        if _playing:
            return
        _playing = True

    try:
        for note_name, duration in pattern:
            freq = NOTE.get(note_name, 0)
            if freq == 0:
                _pwm.stop()
            else:
                _pwm.ChangeFrequency(freq)
                _pwm.start(50)  # 듀티사이클 50%
            time.sleep(duration)
        _pwm.stop()
    finally:
        _playing = False


def play_warning():
    """경고음 재생 (비동기, 중복 호출 무시)"""
    t = threading.Thread(target=_play_pattern, args=(WARNING_PATTERN,), daemon=True)
    t.start()


def play_alert():
    """강한 경고음 재생 (비동기)"""
    t = threading.Thread(target=_play_pattern, args=(ALERT_PATTERN,), daemon=True)
    t.start()


def cleanup():
    """GPIO 정리"""
    if _pwm:
        _pwm.stop()