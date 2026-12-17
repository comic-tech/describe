# handle exports
import logging
import json
from pathlib import Path

logger = logging.getLogger("wisper.utils.file_handler")

def export_txt(segments, output_path):
    try:
        with open(output_path, "w", encoding="utf-8") as file:
            for segment in segments:
                text = segment['text']
                file.write(f"{text}\n")
        return {'success': True,
                'data': None,
                'error': None
            }

    except PermissionError:
        logger.error("Permission denied when writing to: %s", output_path)
        return {'success': False,
                'data': None,
                'error': f"Permission denied: {output_path}"
            }
    except OSError as e:
        logger.exception("File operation failed: %s", e)
        return {'success': False,
                'data': None,
                'error': str(e)
            }

def export_srt(segments, output_path):
    try:
        with open(output_path, "w", encoding="utf-8") as file:
            sequence_number = 1
            for segment in segments:
                start_time = format_timestamps(segment['start'])
                end_time = format_timestamps(segment['end'])
                text = segment['text']
                file.write(f"{sequence_number}\n{start_time} --> {end_time}\n{text}\n\n")
                sequence_number += 1

        return {'success': True,
                        'data': None,
                        'error': None
                    }

    except PermissionError:
        logger.error("Permission denied when writing to: %s", output_path)
        return {'success': False,
                'data': None,
                'error': f"Permission denied: {output_path}"
            }
    except OSError as e:
        logger.exception("File operation failed: %s", e)
        return {'success': False,
                'data': None,
                'error': str(e)
            }
    
def export_vtt(segments, output_path):
    try:
        with open(output_path, "w", encoding='utf-8') as file:
            file.write('WEBVTT\n\n')
            for segment in segments:
                start_time = format_timestamps(segment['start']).replace(',', '.')
                end_time = format_timestamps(segment['end']).replace(',', '.')
                text = segment['text']
                file.write(f"{start_time} --> {end_time}\n{text}\n\n")

        return {'success': True,
                        'data': None,
                        'error': None
                    }

    except PermissionError:
        logger.error("Permission denied when writing to: %s", output_path)
        return {'success': False,
                'data': None,
                'error': f"Permission denied: {output_path}"
            }
    except OSError as e:
        logger.exception("File operation failed: %s", e)
        return {'success': False,
                'data': None,
                'error': str(e)
            }
    
def export_json(transcription_data, output_path):
    try:
        with open(output_path, "w", encoding='utf-8') as file:
            json.dump(transcription_data, file, indent=4, ensure_ascii=False)

        return {'success': True,
                        'data': None,
                        'error': None
                    }

    except PermissionError:
        logger.error("Permission denied when writing to: %s", output_path)
        return {'success': False,
                'data': None,
                'error': f"Permission denied: {output_path}"
            }
    except OSError as e:
        logger.exception("File operation failed: %s", e)
        return {'success': False,
                'data': None,
                'error': str(e)
            }


def format_timestamps(time):
    milliseconds = round((time - int(time)) * 1000)
    hours, remainder = divmod(int(time), 3600)
    minutes, seconds = divmod(remainder, 60)
    timestamp = f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"
    return timestamp

def export(format, transcription_data, output_path, overwrite):
    logger.info("Export format: %s", format)
    logger.info("Exporting transcript to '%s'", output_path)

    if Path(output_path).exists():
        logger.error("Path already exists: %s", output_path)
        if overwrite:
            logger.info("Overwriting the existing contents in file: %s", output_path)

        else:
            return {"success": False,
                    "data": None,
                    "error": f"Output file already exists: {output_path}"
                    }

        
    if format == "txt":
        result = export_txt(transcription_data['segments'], output_path)

    elif format == "srt":
        result = export_srt(transcription_data['segments'], output_path)

    elif format == "vtt":
        result = export_vtt(transcription_data['segments'], output_path)

    elif format == "json":
        result = export_json(transcription_data, output_path)

    else:
        logger.error("Unsupported export format: %s", format)
        return {'success': False,
                'data': None,
                'error': f"Unsuported export format: {format}"
            }

    if result['success']:
        logger.info("Transcript exported successfully.")
    else:
        logger.error("Failed to export transcript to: %s", output_path)

    return result

