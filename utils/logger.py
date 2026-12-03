import logging
from pathlib import Path
import copy

# remove traceback msg from terminal view
class ConsoleHandler(logging.StreamHandler):
    def emit(self, record):
        record = copy.copy(record)
        record.exc_info = None
        record.exc_text = None

        super().emit(record)

def setup_logger():
    log_dir = Path(__file__).resolve().parent.parent/"logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir/"wisper.log"

    # logger retrieves log msgs
    logger = logging.getLogger("wisper")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger
    
    # file handler send msg to file
    file_handler = logging.FileHandler(log_file)

    # create the msg format
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)

    # terminal output
    console_handler = ConsoleHandler()
    console_handler.setLevel(logging.ERROR)
    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    return logger

