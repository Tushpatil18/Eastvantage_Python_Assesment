import logging

def setup_logger():
    # Set up basic configuration for logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    return logging.getLogger("address_book_api")

logger = setup_logger()
