import { exec } from "child_process";
import { writeFileSync, unlinkSync } from "fs";

export function speakLocal(text) {
  console.log(`[TTS] 음성 생성중: ${text}`);

  exec(
    `edge-tts --voice ko-KR-SunHiNeural --text "${text}" --write-media /tmp/tts_output.mp3`,
    (err) => {
      if (err) {
        console.log(`[TTS 에러] ${err.message}`);
        return;
      }

      console.log("[TTS] 재생중...");
      exec("mpv --no-video /tmp/tts_output.mp3", (err2) => {
        if (err2) console.log(`[TTS 재생 에러] ${err2.message}`);
        else console.log("[TTS] 재생 완료");

        try { unlinkSync("/tmp/tts_output.mp3"); } catch {}
      });
    }
  );
}