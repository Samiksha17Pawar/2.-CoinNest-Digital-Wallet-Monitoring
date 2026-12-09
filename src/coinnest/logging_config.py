import logging
from .config import ROOT_DIR


def configure_logging():
    log_dir = ROOT_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "coinnest.log"),
            logging.StreamHandler(),
        ],
        force=True,
    )
