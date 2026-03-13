# AI 스마트 인터폰 시스템

라즈베리파이 카메라 + AI 비전 언어 모델(Ollama)을 활용한 스마트 인터폰 시스템입니다.
초인종을 누르면 카메라가 방문자를 촬영하고, AI가 외형을 분석하여 위험도를 판단합니다.
채팅으로 "나가라고 해줘"라고 입력하면 부저 경고음이 울리고, "문 열어줘"라고 하면 서보모터로 문이 열립니다.

## 시스템 구성

```
┌─────────────────┐     TCP:9000      ┌──────────────────────┐    HTTP:11434    ┌─────────────────┐
│  Raspberry Pi 5  │ ───────────────→ │   노트북 미들웨어      │ ──────────────→ │  데스크톱 GPU     │
│                  │                   │   (Node.js)           │                  │  (Ollama VLM)    │
│  · 카메라        │     TCP:9001      │                       │                  │  qwen3.5:9b      │
│  · 버튼 (BCM 3) │ ←──────────────── │   · TCP 서버 (:9000)  │                  └─────────────────┘
│  · 부저 (BCM 27) │                   │   · WS 서버 (:8000)   │
│  · 서보 (BCM 18) │  MJPEG:8080       │                       │
│  · MJPEG 스트림  │ ─────────────→   │   Vue 클라이언트       │
└─────────────────┘                   │   (Vite + Vue 3)      │
                                       └──────────────────────┘
```

## 디렉토리 구조

```
ai-smart-intercom/
├── rpi/                    # 라즈베리파이 (Python)
│   ├── config.py           # 네트워크/GPIO/카메라 설정
│   ├── main.py             # 통합 실행 엔트리포인트
│   ├── camera.py           # picamera2 카메라 제어
│   ├── gpio_handler.py     # 초인종 버튼 GPIO 감지
│   ├── buzzer_handler.py   # 패시브 부저 PWM 경고음
│   ├── servo_handler.py    # 서보모터 문 열기/닫기
│   ├── tcp_client.py       # 이미지 TCP 전송
│   ├── command_receiver.py # 미들웨어 명령 수신 (부저/서보)
│   └── stream_server.py    # MJPEG 실시간 스트리밍
├── middleware/              # 노트북 미들웨어 (Node.js)
│   ├── package.json
│   └── index.mjs           # TCP + WebSocket + Ollama API
├── web-client/              # Vue 프론트엔드
│   ├── package.json
│   ├── vite.config.js
│   ├── .env
│   └── src/
│       ├── App.vue
│       ├── composables/
│       │   └── useWebSocket.js
│       └── components/
│           ├── CameraFeed.vue
│           ├── ChatPanel.vue
│           └── AnalysisCard.vue
└── README.md
```

## 주요 기능

### 방문자 분석
초인종 버튼을 누르면 카메라가 2장을 촬영하여 Ollama VLM에 전송합니다. AI가 방문자의 인원 수, 성별, 복장, 소지품을 분석하고 위험도를 판단합니다.

**위험도 기준:**
| 등급 | 조건 |
|------|------|
| danger | 손에 흉기/무기 소지, 모자+마스크 동시 착용, 후드로 얼굴 가림 |
| medium | 손이 보이지 않음(주머니 등), 큰 가방/백팩 소지 |
| safe | 위 조건 해당 없음 |

### 채팅 명령
| 입력 예시 | 동작 |
|-----------|------|
| "나가라고 해줘", "거절해" | 부저 경고음 재생 (BCM 27) |
| "문 열어줘", "들어오라고 해" | 서보모터 문 열기 (BCM 18, 5초 후 자동 닫힘) |
| "누구야?", "위험해?" | AI가 텍스트로 응답 |

### 실시간 영상
라즈베리파이 MJPEG 스트리밍(:8080)을 Vue 클라이언트에서 실시간으로 표시합니다.

## 환경 설정

### 하드웨어
- Raspberry Pi 5 (카메라 모듈, 패시브 부저, SG90 서보모터, 버튼)
- 노트북 (Ubuntu 22.04, Node.js 20+)
- GPU 데스크톱 (RTX 5070 Ti 16GB, Ollama)

### GPIO 핀 배치 (BCM)
| 핀 | 용도 |
|----|------|
| 3 | 초인종 버튼 (풀다운) |
| 18 | 서보모터 신호 (하드웨어 PWM) |
| 27 | 패시브 부저 |

### 네트워크
| 장치 | IP |
|------|-----|
| Raspberry Pi | 192.168.110.151 |
| 노트북 | 192.168.110.111 |
| 데스크톱 (Tailscale) | 100.117.255.9 |

## 실행 방법

### 1. 데스크톱 — Ollama 서버
```bash
OLLAMA_HOST=0.0.0.0 ollama serve
```

### 2. 노트북 — 미들웨어
```bash
cd middleware
npm install
node index.mjs
```

### 3. 노트북 — Vue 클라이언트
```bash
cd web-client
npm install
npm run dev
```

### 4. 라즈베리파이
```bash
cd rpi
python main.py
```
> venv 사용 불가 — picamera2/libcamera가 시스템 패키지이므로 `/usr/bin/python3`으로 실행

### 5. 브라우저 접속
```
http://localhost:5173
```

## 통신 프로토콜

모든 TCP 통신은 **4바이트 빅엔디안 길이 헤더 + UTF-8 JSON** 형식을 사용합니다.

```
[4 bytes: payload length (big-endian)] [N bytes: JSON payload (UTF-8)]
```

### RPi → 미들웨어 (이미지 전송)
```json
{"type": "doorbell", "images": ["base64...", "base64..."], "timestamp": "HH:MM:SS"}
```

### 미들웨어 → RPi (명령)
```json
{"type": "buzzer", "pattern": "warning"}
{"type": "servo", "action": "open"}
```

### 미들웨어 → Vue (WebSocket)
```json
{"type": "doorbell", "text": "..."}
{"type": "analysis", "description": "...", "risk": "low/medium/high/none", "summary": "..."}
{"type": "buzzer_fired", "text": "...", "reply": "..."}
{"type": "door_opened", "text": "...", "reply": "..."}
{"type": "chat_reply", "text": "..."}
```

## 기술 스택

| 구성 | 기술 |
|------|------|
| RPi | Python 3, picamera2, RPi.GPIO, edge-tts |
| 미들웨어 | Node.js 20, ws (WebSocket) |
| 프론트엔드 | Vue 3, Vite, Composition API |
| AI | Ollama, Qwen 2.5 VL 9B |
| 통신 | TCP Socket, WebSocket, MJPEG over HTTP |
| 네트워크 | Tailscale (데스크톱 원격 접근) |
