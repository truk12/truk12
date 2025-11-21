"""
Retry and backoff utilities for handling transient failures.
"""

import time
import random
from typing import Callable, TypeVar, Optional, Any, Union
from functools import wraps
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
    after_log
)
import logging

T = TypeVar('T')
logger = logging.getLogger(__name__)


class RetryConfig:
    """Configuration for retry behavior."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        min_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
        retryable_exceptions: tuple = (ConnectionError, TimeoutError, OSError)
    ):
        self.max_attempts = max_attempts
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
        self.retryable_exceptions = retryable_exceptions


def exponential_backoff_with_jitter(
    attempt: int,
    config: RetryConfig
) -> float:
    """Calculate delay with exponential backoff and optional jitter."""
    
    # Calculate exponential delay
    delay = config.min_delay * (config.exponential_base ** (attempt - 1))
    delay = min(delay, config.max_delay)
    
    # Add jitter if enabled
    if config.jitter:
        # Add up to 25% random jitter
        jitter_amount = delay * 0.25 * random.random()
        delay += jitter_amount
    
    return delay


def retry_with_backoff(
    config: Optional[RetryConfig] = None,
    logger_instance: Optional[logging.Logger] = None
):
    """Decorator for retrying functions with exponential backoff."""
    
    if config is None:
        config = RetryConfig()
    
    if logger_instance is None:
        logger_instance = logger
    
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @retry(
            stop=stop_after_attempt(config.max_attempts),
            wait=wait_exponential(
                multiplier=config.min_delay,
                max=config.max_delay,
                exp_base=config.exponential_base
            ),
            retry=retry_if_exception_type(config.retryable_exceptions),
            before_sleep=before_sleep_log(logger_instance, logging.WARNING),
            after=after_log(logger_instance, logging.INFO)
        )
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


class RetryManager:
    """Manager class for handling retry logic across the scraper."""
    
    def __init__(self, config: Optional[RetryConfig] = None):
        self.config = config or RetryConfig()
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def execute_with_retry(
        self,
        func: Callable[..., T],
        *args,
        **kwargs
    ) -> T:
        """Execute a function with retry logic."""
        
        last_exception = None
        
        for attempt in range(1, self.config.max_attempts + 1):
            try:
                return func(*args, **kwargs)
            
            except self.config.retryable_exceptions as e:
                last_exception = e
                
                if attempt == self.config.max_attempts:
                    self.logger.error(
                        f"Function {func.__name__} failed after {attempt} attempts. "
                        f"Final error: {e}"
                    )
                    raise
                
                delay = exponential_backoff_with_jitter(attempt, self.config)
                self.logger.warning(
                    f"Function {func.__name__} failed (attempt {attempt}/{self.config.max_attempts}). "
                    f"Retrying in {delay:.2f}s. Error: {e}"
                )
                time.sleep(delay)
            
            except Exception as e:
                # Non-retryable exception, re-raise immediately
                self.logger.error(
                    f"Function {func.__name__} encountered non-retryable error: {e}"
                )
                raise
        
        # This should never be reached, but just in case
        if last_exception:
            raise last_exception
        raise RuntimeError("Unexpected error in retry logic")
    
    def is_retryable_exception(self, exception: Exception) -> bool:
        """Check if an exception is retryable."""
        return isinstance(exception, self.config.retryable_exceptions)


# Predefined retry configurations
NETWORK_RETRY_CONFIG = RetryConfig(
    max_attempts=5,
    min_delay=0.5,
    max_delay=30.0,
    exponential_base=2.0,
    jitter=True,
    retryable_exceptions=(ConnectionError, TimeoutError, OSError)
)

PARSING_RETRY_CONFIG = RetryConfig(
    max_attempts=3,
    min_delay=0.1,
    max_delay=2.0,
    exponential_base=1.5,
    jitter=False,
    retryable_exceptions=(ValueError, AttributeError, KeyError)
)

SCRAPING_RETRY_CONFIG = RetryConfig(
    max_attempts=4,
    min_delay=1.0,
    max_delay=15.0,
    exponential_base=2.0,
    jitter=True,
    retryable_exceptions=(ConnectionError, TimeoutError, OSError, ValueError)
)
