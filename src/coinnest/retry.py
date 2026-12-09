from functools import wraps
import logging
import time

logger = logging.getLogger(__name__)


def retry_failed_payment(max_attempts=3, delay_seconds=0):
    """Retry a payment operation and log every attempt.

    The wrapped function receives attempt_number as a keyword argument.
    It must return True for success and False for a failed attempt.
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt_number in range(1, max_attempts + 1):
                logger.info(
                    "Payment attempt %s/%s", attempt_number, max_attempts
                )
                result = func(*args, attempt_number=attempt_number, **kwargs)
                if result:
                    return True
                if attempt_number < max_attempts and delay_seconds:
                    time.sleep(delay_seconds)
            return False

        return wrapper

    return decorator
