from utils.logger import setup_logger
from core import transcriber
from utils import config_loader
from utils import hardware
import sys


logger = setup_logger()
logger.info("wisper has started")

# audio_path = "/home/user/Downloads/eagle/output.mp4"
# # audio_path = "/home/user/Downloads/eagle/eagle.wav"
audio_path = "/home/user/Downloads/eagle/video.mp4"
# # audio_path = "/home/user/Downloads/eagle/corrupt.mp3"


def main(audio_path):
    config = config_loader.load_config()

    if config is None:
        logger.error("Failed to load configuration. Exiting wisper")
        sys.exit(1)

    device=config["model"]["device"]
    compute_type=config["model"]["compute_type"]

    # check for cuda gpu
    if device == "cuda":
        cuda_result = hardware.check_cuda()

        if not cuda_result["success"]:
            logger.warning("CUDA unavailaable: %s", cuda_result["error"])
            logger.info("Falling back to CPU")

            device = "cpu"
            compute_type = "int8"

        else:
            compute_type = cuda_result["data"]["compute_type"]
            logger.info("Using CUDA with compute type: %s", compute_type)

    transcriber_instance = transcriber.Transcriber(
        model_size=config["model"]["size"],
        device=device,
        compute_type=compute_type
    )
    results = transcriber_instance.transcribe(audio_path)
    return results



if __name__ == "__main__":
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

main(audio_path)