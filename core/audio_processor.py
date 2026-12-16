# imports
from pathlib import Path
import subprocess
import json
import av
import numpy as np
import logging


logger = logging.getLogger("wisper.core.audio_processor")

def check_file(file_path):
    path = Path(file_path)
    return path.exists() and path.is_file()

def check_format(file_path):
    supported_formats = {".mp3", ".wav", ".m4a", ".mp4"}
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
            except json.JSONDecodeError as e:
                logger.exception("Error parsing ffprobe output: %s",)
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
                logger.warning("FFProbe found no audio stream.")
                return { 
                    "success": False,
                    "data": None,
                    "error": "No audio stream found"
                }

            codec = audio_stream.get("codec_name")
            channels = safe_int(audio_stream.get("channels"))
            sample_rate = safe_int(audio_stream.get("sample_rate"))
            duration = safe_float(audio_stream.get("duration"))

            logger.info("Metadata retrieved successfully.")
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
            logger.errorc("FFProbe error: %s", result.stderr)
            return { 
                "success": False,
                "data": None,
                "error": result.stderr
            }
            
    except FileNotFoundError as e:
        logger.exception("FFProbe not found: %s", e)
        return {
            "success": False,
            "data": None,
            "error": "ffprobe not found"
        }

# validate audio file
def validate_audio(file_path):
    if not check_file(file_path):
         logger.error("File not found: %s", file_path)
         return {
             "success": False,
             "data": None,
             "error": f"File not found: {file_path}"
         }

    if not check_format(file_path):
        logger.error("Unsupported file formart '%s'",)
        return {
            "success": False,
            "data": None,
            "error": "Unsupported audio format"
        }
    
    return {
        "success": True,
        "data": audio_info(file_path),
        "error": None
    }

#get audio info using pyav
def inspect_audio(file_path): 
    try:
        logger.info("Inspecting audio for codec, channels and sample rate.")
        with av.open(file_path) as container:
            for stream in container.streams:
                if stream.type == "audio":
                    return {
                        "success": True,
                        "data": {
                            "codec": stream.codec_context.name,
                            "channels": stream.channels,
                            "sample_rate": stream.rate
                        },
                        "error": None
                    }
            return {
                "success": False,
                "data": None,
                "error": "audio stream not found"
            }

    except av.error.FFmpegError as e:
        logger.exception("AV ffmpeg error: %s", e)
        return {
            "success": False,
            "data": None,
            "error": str(e)
        }

# decode audio
def decode_audio(file_path):
    logger.info("Decoding audio file: %s", file_path)
    try:
        with av.open(file_path) as container:
            audio_stream = container.streams.audio
            if not audio_stream:
                logger.warning("No audio stream found: %s",file_path)
                return {
                    "success": False,
                    "data": None,
                    "error": "No audio stream found"
                }
            
            audio_stream = container.streams.audio[0]
            
            resampler = av.AudioResampler(
                format="fltp",
                layout="mono",
                rate=16000
            )

            audio_frames = []
            for frame in container.decode(audio=audio_stream.index):
                resampled_frames = resampler.resample(frame)

                # convert resampled frames to np arrays and appendto list
                for resampled_frame in resampled_frames:
                    audio_data = resampled_frame.to_ndarray()
                    audio_frames.append(audio_data)

            # flush any remaining buffered audio
            flushed_frames = resampler.resample(None)
            for flushed_frame in flushed_frames:
                audio_data = flushed_frame.to_ndarray()
                audio_frames.append(audio_data)

            # join audio_list arrays to a single 2d array and flatten/change to 1d
            if not audio_frames:
                logger.warning("No audio data decoded: %s", file_path)
                return {
                    "success": False,
                    "data": None,
                    "error": "no audio data decoded"
                }
            audio = np.concatenate(audio_frames, axis=1).flatten()
            audio = np.ascontiguousarray(audio)

            logger.info("Audio decoding completed successfully: %s", file_path)
            return {
                "success": True,
                "data": audio,
                "error": None
            }
    
    except av.error.FFmpegError as e:
        logger.exception("Audio decoding failed")
        return {
            "success": False,
            "data": None,
            "error": str(e)
        }
