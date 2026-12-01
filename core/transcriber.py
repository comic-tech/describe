# imports
from faster_whisper import WhisperModel
from core import audio_processor as apc
import logging

logger = logging.getLogger("wisper.core.transcriber")

class Transcriber:
    def __init__(self, model_size="small", device="cpu", compute_type="int8"):
        logger.info("Loading Whisper model...")

        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )

        logger.info("Model loaded successfully: %s, %s, %s",
                    model_size, device, compute_type)


    def transcribe(self, audio_path):
        result = apc.decode_audio(audio_path)
        if not result["success"]:
            logger.error("Audio decoding failed: %s", result["error"])
            return {
                "success": False,
                "data": None,
                "error": result["error"]
            }
        
        logger.info("Audio decoded successfully")

        try:
            segments, info = self.model.transcribe(result["data"])

            # store segments together with their start and end times
            transcription_segments = []

            for segment in segments:
                transcription_segments.append({
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text.strip()
                })
            logger.info("Audio transcribed sucessfully")
            return {
                "success": True,
                "data": {
                    "language": info.language,
                    "language_probability": info.language_probability,
                    "duration": info.duration,
                    "segments": transcription_segments
                },
                "error": None
            }
        except Exception as e:
            logger.exception("Transcription failed")
            return {
                "success": False,
                "data": None,
                "error": str(e)
            }


