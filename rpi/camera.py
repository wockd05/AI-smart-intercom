from picamera2 import Picamera2
from io import BytesIO
import base64
import time
import threading
from config import STREAM_SIZE, CAPTURE_DELAY

camera = None
lock = threading.Lock()

def init_camera():
    global camera
    camera = Picamera2()
    camera.configure(
        camera.create_video_configuration(main={"size": STREAM_SIZE})
    )
    camera.start()
    time.sleep(1)
    print("[카메라] 초기화 완료")

def get_frame():
    """스트리밍용: 현재 프레임 JPEG bytes 반환"""
    with lock:
        buf = BytesIO()
        camera.capture_file(buf, format="jpeg")
        return buf.getvalue()

def capture_images(count=2):
    """버튼용: 현재 화면에서 count장 캡처, base64 리스트 반환"""
    images = []
    for i in range(count):
        with lock:
            buf = BytesIO()
            camera.capture_file(buf, format="jpeg")
            img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        images.append(img_b64)
        print(f"[캡처] {i+1}/{count} ({len(buf.getvalue())} bytes)")
        if i < count - 1:
            time.sleep(CAPTURE_DELAY)
    return images

def stop_camera():
    global camera
    if camera:
        camera.stop()
        print("[카메라] 종료")