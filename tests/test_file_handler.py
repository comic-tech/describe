import json
from unittest.mock import patch
from utils import file_handler

def test_format_timestamps():
    input_values = [0, 5.5, 65.25, 3665.75]
    expected_output = ["00:00:00,000", "00:00:05,500", "00:01:05,250", "01:01:05,750"]

    for value, expected in zip(input_values, expected_output):
        output_value = file_handler.format_timestamps(value)
        assert output_value == expected

def test_format_timestamps_rounding():
    result = file_handler.format_timestamps(1.9999)
    assert result == '00:00:02,000'

def test_export_txt(tmp_path):
    segments = [
        {"text": "Hello there."},
        {"text": "Welcome to Wisper"}
    ]
    output_path = tmp_path / "test.txt"
    result = file_handler.export_txt(segments, output_path)
    assert result["success"] is True
    assert output_path.read_text(encoding="utf8") == "Hello there.\nWelcome to Wisper\n"

def test_export_srt(tmp_path):
    segments = [
        {"start": 0.0, "end": 2.5, "text": "Hello there"},
        {"start": 2.5, "end": 5.0, "text": "Welcome to Wisper."}
    ]
    output_path = tmp_path / "test.srt"
    result = file_handler.export_srt(segments, output_path)

    expected_output = "1\n00:00:00,000 --> 00:00:02,500\nHello there\n\n2\n00:00:02,500 --> 00:00:05,000\nWelcome to Wisper.\n\n"
    assert result["success"] is True
    assert output_path.read_text(encoding="utf-8") == expected_output

def test_export_vtt(tmp_path):
    segments = [
        {"start": 0.0, "end": 2.5, "text": "Hello there"},
        {"start": 2.5, "end": 5.0, "text": "Welcome to Wisper."}
    ]
    output_path = tmp_path / "test.vtt"
    result = file_handler.export_vtt(segments, output_path)

    expected_output = "WEBVTT\n\n00:00:00.000 --> 00:00:02.500\nHello there\n\n00:00:02.500 --> 00:00:05.000\nWelcome to Wisper.\n\n"
    assert result["success"] is True
    assert output_path.read_text(encoding="utf-8") == expected_output

def test_export_json(tmp_path):
    transcription_data = {
        "language": "en",
        "language_probability": 0.99,
        "duration": 5.0,
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello there"},
            {"start": 2.5, "end": 5.0, "text": "Welcome to Wisper."}
        ]
    }

    output_path = tmp_path / "test.json"
    result = file_handler.export_json(transcription_data, output_path)

    assert result["success"] is True

    with output_path.open(encoding='utf-8') as file:
        actual_output = json.load(file)

    assert actual_output == transcription_data

def test_export_no_overwrite(tmp_path):
    segments = {
        'segments':[
            {"start": 0.0, "end": 2.5, "text": "Hello there"}
        ]
    }

    output_path = tmp_path / "test.txt"
    output_path.write_text("original contents", encoding='utf-8')
    result = file_handler.export(
        format='txt', 
        transcription_data=segments, 
        output_path=output_path, 
        overwrite=False
    )

    assert result["success"] is False
    assert output_path.read_text(encoding='utf-8') == "original contents"

def test_export_with_overwrite(tmp_path):
    segments = {
        'segments':[
            {"start": 0.0, "end": 2.5, "text": "Hello there"}
        ]
    }

    output_path = tmp_path / "test.txt"
    output_path.write_text("original contents", encoding='utf-8')
    result = file_handler.export(
        format='txt', 
        transcription_data=segments, 
        output_path=output_path, 
        overwrite=True
    )

    assert result["success"] is True
    assert output_path.read_text(encoding='utf-8') == "Hello there\n"

def test_export_txt_permission_error(tmp_path):
    output_path = tmp_path / "test.txt"
    with patch("builtins.open", side_effect=PermissionError("Permission denied")):
        result = file_handler.export_txt(
            [{"text": "Hello there"}],
            output_path=output_path
        )
    assert result['success'] is False
    assert result['error'] == f"Permission denied: {output_path}"

def test_export_txt_os_error(tmp_path):
    output_path = tmp_path / 'test.txt'
    with patch("builtins.open", side_effect=OSError("Disk error")):
        result = file_handler.export_txt(
            [{"text": "Hello there"}],
            output_path=output_path
        )
    assert result['success'] is False
    assert result['error'] == "Disk error"

def test_export_txt_unsupported_format(tmp_path):
    transcription_data = {
            "language": "en",
            "language_probability": 0.99,
            "duration": 5.0,
            "segments": [
                {"start": 0.0, "end": 2.5, "text": "Hello there"},
                {"start": 2.5, "end": 5.0, "text": "Welcome to Wisper."}
            ]
        }
    
    output_path = tmp_path / 'test.xyz'
    result = file_handler.export(
        format='xyz',
        transcription_data=transcription_data,
        output_path=output_path,
        overwrite=False
    )

    assert result['success'] is False
    assert result['error'] == "Unsupported export format: xyz"