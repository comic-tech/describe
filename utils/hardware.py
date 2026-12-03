import ctranslate2
from utils.logger import setup_logger
import logging


setup_logger()
logger = logging.getLogger("wisper.utils.hardware")

# select compute type
def select_compute_type(supported_types):
    priority = ["float16", "int8_float16", "int8"]

    for compute_type in priority:
        if compute_type in supported_types:
            return compute_type

    if supported_types:
        return next(iter(supported_types))
    return None


def check_cuda():
    try:
        logger.info("checking CUDA availability ...")
        device_count = ctranslate2.get_cuda_device_count()

        if device_count == 0:
            logger.warning("No CUDA device detected")
            return {
                "success": False,
                "data": None,
                "error": "No CUDA device detected"
            }

        # check compatibility
        supported_types = ctranslate2.get_supported_supported_types("cuda")
        logger.info("%s CUDA devices detected. supported_compute_types: %s",
                    device_count,
                    supported_types
                )

        compute_type = select_compute_type(supported_types)

        if compute_type == None:
            return {
                "success": False,
                "data": None,
                "error": "No supported CUDA compute types found"
            }

        return {
            "success": True,
            "data": {
                "device_count": device_count,
                "compute_type": compute_type
            },
            "error": None

        }

    except RuntimeError as e:
        logger.error("CUDA detection failed: %s", e)

        return {
            "success": False,
            "data": None,
            "error":str(e)
        }
