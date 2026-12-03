from utils.logger import setup_logger
from core import transcriber
from core import audio_processor
from utils import config_loader
from utils import hardware
import sys
import argparse

logger = setup_logger()
logger.info("wisper has started")

def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("audio_path")

    arguments = parser.parse_args()
    return arguments


# application entry point
def main(audio_path):
    config = config_loader.load_config()

    # config file is empty
    if config is None:
        logger.error("Failed to load configuration. Exiting wisper")
        # print("Configure config.json")
        sys.exit(1)

    device=config["model"]["device"]
    compute_type=config["model"]["compute_type"]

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
            model_size=config["model"]["size"],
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
                            model_size=config["model"]["size"],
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
    return results


if __name__ == "__main__":
    # audio_path = "Enter file path: "
    # audio_path = "/home/user/Downloads/eagle/output.mp4"
    # audio_path = "/home/user/Downloads/eagle/eagle.wav"
    audio_path = "/home/user/Downloads/eagle/video.mp4"
    # audio_path = "/home/user/Downloads/eagle/corrupt.mp3"

    args = parse_arguments()
    audio_path = args.audio_path
    validation = audio_processor.validate_audio(audio_path)

    # validate audio path
    if not validation["success"]:
        logger.error(validation["error"])
        sys.exit(1)

    logger.info("Audio path validation complete: %s", audio_path)
    print(validation["data"])

    results = main(audio_path)
    if results["success"]:
        results = results["data"]
        print(f"\nDetected language: {results['language']}")
        print(f"\nlanguage probability: {results['language_probability']}")
        print(f"Duration: {results['duration']} seconds")  
        print("\nTRANSCRIPTION:\n")

        for segment in results['segments']:
            print(f"[{segment['start']:.2f} -> {segment['end']:.2f}]: {segment['text']}")

    else:
        print(results["error"])
    


