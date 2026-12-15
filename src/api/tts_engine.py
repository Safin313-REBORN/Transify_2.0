"""
Text-to-Speech (TTS) Service for Transify.
Provides audio synthesis support for browser playback and screen reader integration.
"""

import io
import re
import wave
import math
import struct
import base64
from typing import Dict, Any, Optional

try:
    from gtts import gTTS
except ImportError:
    gTTS = None


class TTSService:
    """
    Synthesizes speech notifications and accessible audio tokens.
    """

    def generate_tone_wav(self, duration: float = 0.3, freq: float = 520.0) -> bytes:
        """Generates standard uncompressed 16-bit PCM WAV notification chime."""
        sample_rate = 16000
        n_samples = int(sample_rate * duration)
        buf = io.BytesIO()

        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)

            for i in range(n_samples):
                # Smooth envelope to avoid clicking
                env = math.sin(math.pi * i / n_samples)
                val = int(math.sin(2.0 * math.pi * freq * (i / sample_rate)) * env * 14000)
                wf.writeframes(struct.pack('<h', val))

        return buf.getvalue()

    def synthesize(self, text: str, voice: Optional[str] = None, speed: float = 1.0) -> Dict[str, Any]:
        """
        Processes TTS request for text.
        Uses gTTS for natural Bengali/English speech MP3 synthesis and falls back
        to a local 16-bit PCM WAV chime if offline or gTTS is unavailable.
        """
        if not text or not text.strip():
            return {"success": False, "error": "Empty text provided"}

        clean_text = text.replace("\n", " ").strip()
        has_bengali = bool(re.search(r"[\u0980-\u09FF]", clean_text))
        is_bn = has_bengali or (voice is not None and voice.lower().startswith("bn"))
        lang_code = "bn" if is_bn else "en"
        bcp47_lang = "bn-BD" if is_bn else (voice or "en-US")

        if gTTS is not None:
            try:
                mp3_buf = io.BytesIO()
                tts = gTTS(text=clean_text, lang=lang_code, slow=(speed < 0.85))
                tts.write_to_fp(mp3_buf)
                b64_mp3 = base64.b64encode(mp3_buf.getvalue()).decode("ascii")
                data_uri = f"data:audio/mp3;base64,{b64_mp3}"
                return {
                    "success": True,
                    "text": clean_text,
                    "voice": bcp47_lang,
                    "speed": speed,
                    "format": "audio/mp3",
                    "audio_data_uri": data_uri,
                    "audio_uri": data_uri,
                    "client_speech_supported": True,
                    "client_utterance": {
                        "text": clean_text,
                        "lang": bcp47_lang,
                        "rate": speed,
                        "pitch": 1.0
                    }
                }
            except Exception:
                pass

        chime_bytes = self.generate_tone_wav()
        b64_audio = base64.b64encode(chime_bytes).decode("ascii")

        return {
            "success": True,
            "text": clean_text,
            "voice": bcp47_lang,
            "speed": speed,
            "format": "audio/wav",
            "audio_data_uri": f"data:audio/wav;base64,{b64_audio}",
            "audio_uri": f"data:audio/wav;base64,{b64_audio}",
            "client_speech_supported": True,
            "client_utterance": {
                "text": clean_text,
                "lang": bcp47_lang,
                "rate": speed,
                "pitch": 1.0
            }
        }


tts_service = TTSService()
