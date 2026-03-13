/**
 * index.mjs - AI 인터폰 미들웨어
 */

import { WebSocketServer, WebSocket } from "ws";
import net from "net";

// ──── 설정 ────
const TCP_PORT = 9000;
const WS_PORT = 8000;
const RPI_CMD_HOST = "192.168.110.151";
const RPI_CMD_PORT = 9001;
const OLLAMA_HOST = "100.117.255.9";
const OLLAMA_PORT = 11434;
const OLLAMA_MODEL = "qwen3.5:9b";

// ──── WebSocket 서버 ────
const wss = new WebSocketServer({ port: WS_PORT });
console.log(`[WS] WebSocket 서버 :${WS_PORT}`);

function broadcast(data) {
  const msg = JSON.stringify(data);
  wss.clients.forEach((client) => {
    if (client.readyState === WebSocket.OPEN) client.send(msg);
  });
}

// ──── Ollama API 호출 ────
async function callOllama(prompt, images = []) {
  const body = {
    model: OLLAMA_MODEL,
    prompt,
    stream: false,
    ...(images.length > 0 && { images }),
  };

  const res = await fetch(`http://${OLLAMA_HOST}:${OLLAMA_PORT}/api/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) throw new Error(`Ollama HTTP ${res.status}`);
  const json = await res.json();
  return json.response || "";
}

// ──── JSON 파싱 헬퍼 ────
function parseJSON(raw) {
  try {
    const cleaned = raw.replace(/```json\s*/g, "").replace(/```\s*/g, "").trim();
    const jsonMatch = cleaned.match(/\{[\s\S]*\}/);
    if (jsonMatch) return JSON.parse(jsonMatch[0]);
  } catch (e) {
    console.error("[JSON] 파싱 실패:", e.message);
  }
  return null;
}

// ──── 의도 분류 + 응답 생성 ────
async function classifyAndRespond(userMessage) {
  const prompt = `AI 인터폰 도우미. 사용자 메시지: "${userMessage}"
JSON으로만 답하세요.
intent: "open"(문 열어줘), "dismiss"(내보내/거절), "chat"(기타 질문)
open 예시: 문 열어줘, 들어오라고 해, 열어, 오케이 열어줘
dismiss 예시: 나가라고 해, 거절해, 필요없어, 돌아가라고 해
chat 예시: 누구야?, 위험해?, 뭐라고 해?
{"intent": "open/dismiss/chat", "reply": "적절한 응답"}`;

  const raw = await callOllama(prompt);
  console.log("[OLLAMA] 의도 분류 원본:", raw);

  const parsed = parseJSON(raw);
  if (parsed && parsed.intent) return parsed;

  // 파싱 실패 시 키워드 폴백
  const openKeywords = ["열어", "열겠", "들어오", "오케이", "open"];
  const dismissKeywords = ["나가", "돌아가", "거절", "쫓아", "필요없", "관심없", "안 만나", "가라고"];

  if (openKeywords.some((kw) => userMessage.includes(kw))) {
    return { intent: "open", reply: "문을 열겠습니다." };
  }
  if (dismissKeywords.some((kw) => userMessage.includes(kw))) {
    return { intent: "dismiss", reply: "경고음을 울립니다." };
  }
  return { intent: "chat", reply: raw };
}

// ──── RPi 명령 전송 (범용) ────
function sendRpiCommand(payload) {
  return new Promise((resolve, reject) => {
    const client = new net.Socket();
    client.setTimeout(5000);

    client.connect(RPI_CMD_PORT, RPI_CMD_HOST, () => {
      const msg = JSON.stringify(payload);
      const buf = Buffer.from(msg, "utf-8");
      const header = Buffer.alloc(4);
      header.writeUInt32BE(buf.length, 0);
      client.write(Buffer.concat([header, buf]));
      console.log(`[CMD] 전송:`, payload);
      setTimeout(() => {
        client.destroy();
        resolve();
      }, 200);
    });

    client.on("error", (err) => {
      console.error(`[CMD] 전송 실패: ${err.message}`);
      client.destroy();
      reject(err);
    });

    client.on("timeout", () => {
      console.error("[CMD] 연결 타임아웃");
      client.destroy();
      reject(new Error("timeout"));
    });
  });
}

// ──── WebSocket 메시지 핸들러 (채팅) ────
wss.on("connection", (ws) => {
  console.log("[WS] 클라이언트 연결");

  ws.on("message", async (raw) => {
    try {
      const msg = JSON.parse(raw.toString());
      console.log("[WS] 수신:", msg);

      if (msg.type === "chat") {
        const userText = msg.text || "";

        broadcast({ type: "loading", text: "AI 분석 중..." });
        const result = await classifyAndRespond(userText);
        console.log("[INTENT]", result);

        if (result.intent === "open") {
          try {
            await sendRpiCommand({ type: "servo", action: "open" });
            broadcast({
              type: "door_opened",
              text: "문을 열었습니다. 잠시 후 자동으로 닫힙니다.",
              reply: result.reply,
            });
          } catch (err) {
            broadcast({ type: "error", text: `문 열기 실패: ${err.message}` });
          }
        } else if (result.intent === "dismiss") {
          try {
            await sendRpiCommand({ type: "buzzer", pattern: "warning" });
            broadcast({
              type: "buzzer_fired",
              text: "경고음을 울렸습니다!",
              reply: result.reply,
            });
          } catch (err) {
            broadcast({ type: "error", text: `부저 전송 실패: ${err.message}` });
          }
        } else {
          broadcast({
            type: "chat_reply",
            text: result.reply,
          });
        }
      }
    } catch (e) {
      console.error("[WS] 처리 에러:", e);
      broadcast({ type: "error", text: e.message });
    }
  });

  ws.on("close", () => console.log("[WS] 클라이언트 연결 해제"));
});

// ──── TCP 서버 (RPi 이미지 수신) ────
const tcpServer = net.createServer((conn) => {
  console.log("[TCP] RPi 연결");
  let buffer = Buffer.alloc(0);

  conn.on("data", (chunk) => {
    buffer = Buffer.concat([buffer, chunk]);

    while (buffer.length >= 4) {
      const length = buffer.readUInt32BE(0);
      if (buffer.length < 4 + length) break;

      const body = buffer.slice(4, 4 + length).toString("utf-8");
      buffer = buffer.slice(4 + length);

      try {
        const data = JSON.parse(body);
        console.log("[TCP] 이미지 수신, 분석 시작...");
        handleVisitorAnalysis(data.images || []);
      } catch (e) {
        console.error("[TCP] JSON 파싱 에러:", e.message);
      }
    }
  });

  conn.on("end", () => console.log("[TCP] RPi 연결 해제"));
  conn.on("error", (e) => console.error("[TCP] 에러:", e.message));
});

tcpServer.listen(TCP_PORT, () => {
  console.log(`[TCP] 이미지 수신 서버 :${TCP_PORT}`);
});

// ──── 방문자 이미지 분석 ────
async function handleVisitorAnalysis(images) {
  if (images.length === 0) return;

  broadcast({ type: "doorbell", text: "초인종이 울렸습니다!" });
  broadcast({ type: "loading", text: "방문자 분석 중..." });

  try {
    const prompt = `인터폰 카메라 이미지입니다. JSON으로만 답하세요. 반드시 한국어로만 작성하세요.
{"count": 사람 수, "description": "한국어 2~3문장", "risk": "safe/medium/danger/none"}

중요: 카메라에 가장 가까운 사람(방문자)을 기준으로 판단하세요. 뒤에 있는 사람은 무시하세요.

위험도 판단 (위에서부터 우선):
danger: 손에 흉기/무기 | 모자+마스크 동시 착용 | 후드 깊게 눌러써서 얼굴 안 보임
medium: 손이 화면에 보이지 않음(상반신만 찍혀도 해당) | 손이 주머니에 있음 | 큰 가방/백팩 소지
safe: 위 조건 해당 없음
none: 사람 없음 (count=0)

description 규칙:
- 가장 가까운 사람의 성별, 옷 색상/종류 설명. 로고/명찰 보이면 언급
- 손이 화면에 안 보이면 반드시 언급할 것
- danger면 "주의가 필요합니다!", medium이면 "조심하세요.", safe면 "위험해 보이지 않습니다."로 마무리`;

    const raw = await callOllama(prompt, images);
    console.log("[OLLAMA] 분석 원본:", raw);

    const analysis = parseJSON(raw);

    if (analysis) {
      const riskMap = { safe: "low", medium: "medium", danger: "high", none: "none" };
      const risk = riskMap[analysis.risk] || analysis.risk || "low";
      const desc = analysis.description || "분석 결과를 가져오지 못했습니다.";
      const count = analysis.count ?? 0;

      broadcast({
        type: "analysis",
        description: desc,
        risk: count === 0 ? "none" : risk,
        summary: count === 0 ? "방문자 없음" : `${count}명 감지`,
      });
    } else {
      // JSON 파싱 실패 시 원본 텍스트 표시
      broadcast({ type: "analysis_text", text: raw });
    }
  } catch (e) {
    console.error("[OLLAMA] 분석 에러:", e);
    broadcast({ type: "error", text: `분석 실패: ${e.message}` });
  }
}

console.log("\n=== AI 인터폰 미들웨어 시작 ===");
console.log(`  TCP :${TCP_PORT} (RPi 이미지)`);
console.log(`  WS  :${WS_PORT} (Vue 클라이언트)`);
console.log(`  Ollama: ${OLLAMA_HOST}:${OLLAMA_PORT} (${OLLAMA_MODEL})`);
console.log(`  RPi 부저: ${RPI_CMD_HOST}:${RPI_CMD_PORT}`);
console.log("================================\n");
