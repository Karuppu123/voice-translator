import logging
import sys
from collections import deque

# Store the last 100 log lines in memory
LOG_BUFFER = deque(maxlen=1000)

class MemoryLogHandler(logging.Handler):
    def emit(self, record):
        LOG_BUFFER.append(self.format(record))

def get_logger(name="voice_translator"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

        # 1. Print to Render console
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

        # 2. Save to memory for /logs web endpoint
        mem_handler = MemoryLogHandler()
        mem_handler.setFormatter(formatter)
        logger.addHandler(mem_handler)

    return logger
    
