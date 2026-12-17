import json
from pathlib import Path
import logging

logger = logging.getLogger("wisper.utils.config_logger")

def load_config():
    config_path = Path(__file__).resolve().parent.parent/"config.json"
    valid_model_sizes = ["tiny", "base", "small", "medium", "large-v3"]
    valid_devices = ["cpu", "cuda"]
    valid_compute_types = ["int8", "float16", "float32"]
    valid_output_formats = ["txt", "srt", "vtt", "json"]

    try:
        with open(config_path, "r") as file:
                config = json.load(file)

        # value check
        try:
            # model configurations
            if "model" not in config:
                logger.error("Missing model configurations.")
                return None

            if "size" not in config["model"]:
                logger.error("Missing model size configuration.")
                return None

            if "device" not in config["model"]:
                logger.error("Missing device configuration.")
                return None
            
            if "compute_type" not in config["model"]:
                logger.error("Missing compute type configuration.")
                return None
            
            if config["model"]["device"] not in valid_devices:
                logger.error("Invalid device '%s'. Expected one of: %s",
                             config["model"]["device"],
                             valid_devices
                        )
                
                return None
            
            if config["model"]["size"] not in valid_model_sizes:
                logger.error("Invalid size value '%s'. Expected one of:%s",
                              config["model"]["size"],
                              valid_model_sizes
                        )
                return None

            if config["model"]["compute_type"] not in valid_compute_types:
                logger.error("Invalid compute_type value '%s'. Expected one of: %s",
                             config["model"]["compute_type"],
                             valid_compute_types
                        )
                return None

            # output format
            if "output" not in config:
                logger.error("Missing output configuration")
                return None

            if "format" not in config["output"]:
                logger.error("Missing output format")
                return None
            
            if config["output"]["format"] not in valid_output_formats:
                logger.error("Specified format is not supported: %s", 
                             config["output"]["format"]
                        )
                return None

        except KeyError as e:
            logger.error("Missing required configuration key: %s", e)
            return None

        logger.info("Configuraions fetched successfully")
        return config
        
    except FileNotFoundError:
        logger.error("Configuration file not found: %s", config_path)
        return None

    except json.JSONDecodeError as e:
        logger.error("Invalid JSON configuration: %s", e)
        return None
