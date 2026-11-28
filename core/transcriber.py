# imports
from faster_whisper import WhisperModel

class Transcriber:
    def __init__(self, model_size="small", device="cpu", compute_type="int8"):
        print("Loading Whisper model...")


        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )

        print("Model loaded successfully!")


    def transcribe(self, audio_path):
        segments, info = self.model.transcribe(audio_path)

        # store segments together with their start and end times
        transcription_segments = []

        for segment in segments:
            transcription_segments.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip()
            })

        return {
            "language": info.language,
            "language_probability": info.language_probability,
            "duration": info.duration,
            "segments": transcription_segments
        }


if __name__ == "__main__":
    transcriber = Transcriber()
    audio_path = input("Enter audio file path: ")
    results = transcriber.transcribe(audio_path)

    print(f"\nDetected language: {results['language']}")
    print(f"\nlanguage probability: {results['language_probability']}")
    print(f"Duration: {results['duration']} seconds")  
    print("\nTRANSCRIPTION:\n")

    for segment in results['segments']:
        print(f"[{segment['start']:.2f}] -> [{segment['end']:.2f}]: {segment['text']}")
