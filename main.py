from utils.logger import setup_logger
from core import transcriber
from core import audio_processor
from utils import config_loader
from utils import hardware
from utils import file_handler
import sys
import argparse
from pathlib import Path
import os

logger = setup_logger()
logger.info("wisper has started")

def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("audio_path",
                        help="Path to file to be transcribed"
                    )
    parser.add_argument("--model",
                        choices=["tiny", "base", "small", "medium", "large-v3"],
                        help="Choose your transcription preferred model",
                    )
    parser.add_argument("--device",
                        choices=["cpu", "cuda"],
                        help="Choose the device you want to do the transcription task. \n'cpu' -> uses the CPU. \n'cuda' -> uses CUDA supporting GPU."
                    )
    parser.add_argument("--compute-type",
                        choices=["int8", "float16", "float32"],
                        help="choose the type of computation type for transcription."
                    )
    parser.add_argument("--format",
                        choices=["txt", "srt", "vtt", "json"],
                        help="Select output format. Text '.txt' is the default format."
                    )
    parser.add_argument("--output",
                        help="Specify the path you want to save the transcript"
                    )
    parser.add_argument("--print",
                        choices=["true", "false"],
                        default='false',
                        help="Choose whether to print transcript on screen. Default is false."
                    )
    parser.add_argument("--overwrite",
                        action="store_true",
                        help="Allow overwriting existing transcript files."
                    )
    
    arguments = parser.parse_args()
    return arguments

# application entry point
def main(audio_path, args):
    config = config_loader.load_config()

    # config file is empty
    if config is None:
        logger.error("Failed to load configuration. Exiting wisper")
        sys.exit(1)

    device = args.device or config["model"]["device"]
    compute_type = args.compute_type or config["model"]["compute_type"]
    model_size = args.model or config["model"]["size"]
    
    overwrite_file = args.overwrite
    output_format = args.format or config["output"]["format"]
    output_dir = args.output or "exports"
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        logger.error("File path exists: %s", output_dir)
        sys.exit(1)

    except PermissionError:
        logger.error("Insufficient permission to create the directory: %s", output_dir)
        sys.exit(1)

    except OSError as e:
        logger.error("File operation failed: %s", e)
        sys.exit(1)

    file_name = ".".join([Path(audio_path).stem, output_format])
    export_path = Path(output_dir) / file_name


    # check for cuda gpu
    if device == "cuda":
        cuda_result = hardware.check_cuda()

        if not cuda_result["success"]:
            logger.warning("CUDA unavailable: %s", cuda_result["error"])
            logger.info("Falling back to CPU")

            device = "cpu"
            compute_type = "int8"

        else:
            compute_type = cuda_result["data"]["compute_type"]
            logger.info("Using CUDA with compute type: %s", compute_type)

    try:
        transcriber_instance = transcriber.Transcriber(
            model_size=model_size,
            device=device,
            compute_type=compute_type
        )
    except Exception as e:
        logger.exception("Model loading failed: %s",e)

        # cpu retry or quit
        if device == "cuda":
            while True:
                choice = input("Model loading failed on CUDA. Retry with CPU(y/n): ").strip().lower()

                # retry
                if choice == "y":
                    device = "cpu"
                    compute_type = "int8"
                    logger.info("Retrying model loading using CPU")

                    try:
                        transcriber_instance = transcriber.Transcriber(
                            model_size=model_size,
                            device=device,
                            compute_type=compute_type
                        )
                        break
                    except Exception as e:
                        logger.exception("CPU model loading failed: %s",e)
                        sys.exit(1)

                # quit
                elif choice == "n":
                    logger.info("User chose to QUIT")
                    sys.exit(0)

                else:
                    logger.warning("Invalid choice")

        #  cpu load fails
        else:
            logger.error("CPU model loading failed. Exiting wisper.")
            sys.exit(1)
        

    results = transcriber_instance.transcribe(audio_path)

    # export to file
    if results['success']:

        export_result = file_handler.export(
            format=output_format,
            transcription_data=results['data'],
            output_path=export_path,
            overwrite=overwrite_file
            )

        if not export_result['success']:
            logger.error("Transcript export failed: %s", export_result['error'])
            sys.exit(1)
        
        logger.info("Transcript exported to %s", export_path)
        if args.print == 'true':
            screen_output(results=results)
    else:
        logger.error("An error occured: %s", results['error'])

    return None


def screen_output(results):
    logger.info("Printing transcript to screen.")
    results = results["data"]
    print(f"\nDetected language: {results['language']}")
    print(f"\nlanguage probability: {results['language_probability']}")
    print(f"Duration: {results['duration']} seconds")  
    print("\nTRANSCRIPTION:\n")

    for segment in results['segments']:
        print(f"[{segment['start']:.2f} -> {segment['end']:.2f}]: {segment['text']}")

    logger.info("Transcript printed on screen.")


if __name__ == "__main__":
    # arguments
    args = parse_arguments()
    audio_path = args.audio_path
    validation = audio_processor.validate_audio(audio_path)

    # validate audio path
    if not validation["success"]:
        logger.error(validation["error"])
        sys.exit(1)

    logger.info("Audio path validation complete: %s", audio_path)

    main(audio_path, args)

