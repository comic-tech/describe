# imports
from pathlib import Path
import subprocess
import json


def check_file(file_path):
    path = Path(file_path)
    return path.exists() and path.is_file()

def check_format(file_path):
    supported_formats = {".mp3", ".wav", ".m4a"}
    path = Path(file_path)
    return path.suffix.lower() in supported_formats

# check if ffmpeg is installed and working properly 
def check_ffmpeg():
    try:
        result = subprocess.run(["ffmpeg", "-version"],
                                capture_output=True,
                                text=True
                                )
        return result.returncode == 0
    
    except FileNotFoundError:
        return False

# check if ffprobe is installed and working properly
def check_ffprobe():
    try:
        results = subprocess.run(["ffprobe", "-version"],
                                 capture_output=True,
                                 text=True
                                 )
        return results.returncode == 0 
    except FileNotFoundError:
        return False


# convert value to float and return none if it fails
def safe_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return None

# convert value to int and return none if it fails
def safe_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

# fetching audio metadata
def audio_info(file_path):
    try:
        result = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", 
                                    "-show_format", "-show_streams", file_path],
                                    capture_output=True,
                                    text=True
                                    )

        if result.returncode == 0:
            try:
                metadata = json.loads(result.stdout)
            except json.JSONDecodeError:
                return {
                    "success": False,
                    "data": None,
                    "error": "Error parsing ffprobe output"
                }

            # find the audio stream and extract relevant information
            audio_stream = None
            for stream in metadata.get("streams", []):
                if stream.get("codec_type") == "audio":
                    audio_stream = stream
                    break

            if audio_stream is None:
                return { 
                    "success": False,
                    "data": None,
                    "error": "No audio stream found"
                }

            codec = audio_stream.get("codec_name")
            channels = audio_stream.get("channels")
            sample_rate = safe_int(audio_stream.get("sample_rate"))
            duration = safe_float(audio_stream.get("duration"))

            return { 
                "success": True,
                "data": {
                    "codec": codec,
                    "channels": channels,
                    "sample_rate": sample_rate,
                    "duration": duration
                    },
                "error": None
            }

        else:
            return { 
                "success": False,
                "data": None,
                "error": result.stderr
            }
            
    except FileNotFoundError:
        return {
            "success": False,
            "data": None,
            "error": "ffprobe not found"
        }

# validate audio file
def validate_audio(file_path):
    if not check_file(file_path):
         return {
             "success": False,
             "data": None,
             "error": "File not found"
         }

    if not check_format(file_path):
        return {
            "success": False,
            "data": None,
            "error": "Unsupported audio format"
        }

    #metadata = audio_info(file_path)
    #return metadata # return with error msg if error occurs
        

if __name__ == "__main__":
    file_path = "/home/user/Downloads/eagle/eagle.wav"  # <-- paste your path here
    print(check_ffmpeg())
    print(check_file(file_path)) 
    print(check_format(file_path))
    print(audio_info(file_path))
    print(validate_audio(file_path))
