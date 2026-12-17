# handle exports
import logging
import json

logger = logging.getLogger("wisper.utils.file_handler")

def export_txt(segments, output_path):
    with open(output_path, "w", encoding="utf-8") as file:
        for segment in segments:
            text = segment['text']
            file.write(f"{text}\n")

def export_srt(segments, output_path):
    with open(output_path, "w", encoding="utf-8") as file:
        sequence_number = 1
        for segment in segments:
            start_time = format_timestamps(segment['start'])
            end_time = format_timestamps(segment['end'])
            text = segment['text']
            file.write(f"{sequence_number}\n{start_time} --> {end_time}\n{text}\n\n")
            sequence_number += 1

def export_vtt(segments, output_path):
    with open(output_path, "w", encoding='utf-8') as file:
        file.write('WEBVTT\n\n')
        for segment in segments:
            start_time = format_timestamps(segment['start']).replace(',', '.')
            end_time = format_timestamps(segment['end']).replace(',', '.')
            text = segment['text']
            file.write(f"{start_time} --> {end_time}\n{text}\n\n")

def export_json(transcription_data, output_path):
    with open(output_path, "w", encoding='utf-8') as file:
       json.dump(transcription_data, file, indent=4, ensure_ascii=False)

def format_timestamps(time):
    milliseconds = round((time - int(time)) * 1000)
    hours, remainder = divmod(int(time), 3600)
    minutes, seconds = divmod(remainder, 60)
    timestamp = f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"
    return timestamp

def export(format, transcription_data, output_path):
    logger.info("Export format: %s", format)
    logger.info("Exporting transcript to '%s'", output_path)

    if format == "txt":
        export_txt(transcription_data, output_path)

    elif format == "srt":
        export_srt(transcription_data, output_path)

    elif format == "vtt":
        export_vtt(transcription_data, output_path)

    elif format == "json":
        export_json(transcription_data, output_path)

    else:
        logger.error("Unsupported export format: %s", format)
        return False

    logger.info("Transcript exported successfully.")
    return True

