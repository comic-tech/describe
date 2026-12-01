import json
from pathlib import Path
import logging

logger = logging.getLogger("wisper.utils.config_logger")

def load_config():
    config_path = Path(__file__).resolve().parent.parent/"config.json"
    valid_values = {
         "size": {"tiny", "base", "small", "medium", "large-v3"},
         "device": {"cpu", "cuda"},
         "compute_type": {"int8", "float16", "float32"}
    }

    try:
        with open(config_path, "r") as file:
                config = json.load(file)

        # value check
        try:
            if config["model"]["device"] not in valid_values["device"]:
                logger.error("Invalid device '%s'. Expected one of: %s",
                             config["model"]["device"],
                             valid_values["device"]
                        )
                
                return None
            
            if config["model"]["size"] not in valid_values["size"]:
                logger.error("Invalid size value '%s'. Expected one of:%s",
                              config["model"]["size"],
                              valid_values["size"]
                        )
                return None

            if config["model"]["compute_type"] not in valid_values["compute_type"]:
                logger.error("Invalid compute_type value '%s'. Expected one of: %s",
                             config["model"]["compute_type"],
                             valid_values["compute_type"]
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
