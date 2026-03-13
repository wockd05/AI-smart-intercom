import RPi.GPIO as GPIO
from config import BUTTON_PIN

callback_fn = None

def init_gpio(on_button_press):
    global callback_fn
    callback_fn = on_button_press

    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
    GPIO.add_event_detect(
        BUTTON_PIN,
        GPIO.RISING,
        callback=_button_callback,
        bouncetime=3000
    )
    print(f"[GPIO] 버튼 핀 {BUTTON_PIN} 설정 완료 (BCM)")

def _button_callback(channel):
    print("[GPIO] 버튼 눌림!")
    if callback_fn:
        callback_fn()

def cleanup():
    GPIO.cleanup()
    print("[GPIO] 정리 완료")