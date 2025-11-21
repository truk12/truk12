"""
Tests for retry utilities.
"""

import pytest
import time
from unittest.mock import Mock, patch
import requests

from astroempires_scraper.utils.retry import (
    RetryConfig,
    RetryManager,
    exponential_backoff_with_jitter,
    NETWORK_RETRY_CONFIG,
    PARSING_RETRY_CONFIG,
    SCRAPING_RETRY_CONFIG
)


class TestRetryConfig:
    """Test RetryConfig class."""
    
    def test_default_config(self):
        """Test default retry configuration."""
        config = RetryConfig()
        
        assert config.max_attempts == 3
        assert config.min_delay == 1.0
        assert config.max_delay == 60.0
        assert config.exponential_base == 2.0
        assert config.jitter is True
        assert config.retryable_exceptions == (ConnectionError, TimeoutError, OSError)
    
    def test_custom_config(self):
        """Test custom retry configuration."""
        config = RetryConfig(
            max_attempts=5,
            min_delay=0.5,
            max_delay=30.0,
            exponential_base=1.5,
            jitter=False,
            retryable_exceptions=(ValueError, KeyError)
        )
        
        assert config.max_attempts == 5
        assert config.min_delay == 0.5
        assert config.max_delay == 30.0
        assert config.exponential_base == 1.5
        assert config.jitter is False
        assert config.retryable_exceptions == (ValueError, KeyError)


class TestExponentialBackoff:
    """Test exponential backoff calculation."""
    
    def test_exponential_backoff_no_jitter(self):
        """Test exponential backoff without jitter."""
        config = RetryConfig(
            min_delay=1.0,
            max_delay=10.0,
            exponential_base=2.0,
            jitter=False
        )
        
        # Test exponential growth
        assert exponential_backoff_with_jitter(1, config) == 1.0  # 1.0 * 2^0
        assert exponential_backoff_with_jitter(2, config) == 2.0  # 1.0 * 2^1
        assert exponential_backoff_with_jitter(3, config) == 4.0  # 1.0 * 2^2
        assert exponential_backoff_with_jitter(4, config) == 8.0  # 1.0 * 2^3
        
        # Test max delay cap
        config.max_delay = 5.0
        assert exponential_backoff_with_jitter(4, config) == 5.0  # Capped at max
    
    def test_exponential_backoff_with_jitter(self):
        """Test exponential backoff with jitter."""
        config = RetryConfig(
            min_delay=1.0,
            max_delay=10.0,
            exponential_base=2.0,
            jitter=True
        )
        
        # With jitter, delay should be between base and base + 25%
        delay = exponential_backoff_with_jitter(2, config)
        assert 2.0 <= delay <= 2.5  # 2.0 + 25% jitter
        
        delay = exponential_backoff_with_jitter(3, config)
        assert 4.0 <= delay <= 5.0  # 4.0 + 25% jitter


class TestRetryManager:
    """Test RetryManager class."""
    
    def test_successful_execution(self):
        """Test successful function execution without retries."""
        config = RetryConfig(max_attempts=3)
        manager = RetryManager(config)
        
        def success_func():
            return "success"
        
        result = manager.execute_with_retry(success_func)
        assert result == "success"
    
    def test_retryable_exception_success(self):
        """Test successful retry after retryable exception."""
        config = RetryConfig(max_attempts=3, min_delay=0.01)  # Fast for testing
        manager = RetryManager(config)
        
        call_count = 0
        
        def sometimes_fails():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ConnectionError("Temporary failure")
            return "success"
        
        result = manager.execute_with_retry(sometimes_fails)
        assert result == "success"
        assert call_count == 2
    
    def test_retryable_exception_exhausted(self):
        """Test failure after exhausting retry attempts."""
        config = RetryConfig(max_attempts=2, min_delay=0.01)
        manager = RetryManager(config)
        
        def always_fails():
            raise ConnectionError("Persistent failure")
        
        with pytest.raises(ConnectionError):
            manager.execute_with_retry(always_fails)
    
    def test_non_retryable_exception(self):
        """Test immediate failure on non-retryable exception."""
        config = RetryConfig(max_attempts=3, min_delay=0.01)
        manager = RetryManager(config)
        
        def non_retryable_failure():
            raise ValueError("Non-retryable error")
        
        with pytest.raises(ValueError):
            manager.execute_with_retry(non_retryable_failure)
    
    @patch('time.sleep')
    def test_retry_delays(self, mock_sleep):
        """Test that retries include proper delays."""
        config = RetryConfig(max_attempts=3, min_delay=0.1, jitter=False)
        manager = RetryManager(config)
        
        call_count = 0
        
        def sometimes_fails():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ConnectionError("Temporary failure")
            return "success"
        
        result = manager.execute_with_retry(sometimes_fails)
        
        # Should have slept twice (after first and second failures)
        assert mock_sleep.call_count == 2
        assert result == "success"
    
    def test_is_retryable_exception(self):
        """Test checking if exception is retryable."""
        config = RetryConfig(retryable_exceptions=(ConnectionError, TimeoutError))
        manager = RetryManager(config)
        
        assert manager.is_retryable_exception(ConnectionError("test"))
        assert manager.is_retryable_exception(TimeoutError("test"))
        assert not manager.is_retryable_exception(ValueError("test"))
        assert not manager.is_retryable_exception(RuntimeError("test"))


class TestPredefinedConfigs:
    """Test predefined retry configurations."""
    
    def test_network_retry_config(self):
        """Test network retry configuration."""
        assert NETWORK_RETRY_CONFIG.max_attempts == 5
        assert NETWORK_RETRY_CONFIG.min_delay == 0.5
        assert NETWORK_RETRY_CONFIG.max_delay == 30.0
        assert NETWORK_RETRY_CONFIG.jitter is True
        assert ConnectionError in NETWORK_RETRY_CONFIG.retryable_exceptions
        assert TimeoutError in NETWORK_RETRY_CONFIG.retryable_exceptions
    
    def test_parsing_retry_config(self):
        """Test parsing retry configuration."""
        assert PARSING_RETRY_CONFIG.max_attempts == 3
        assert PARSING_RETRY_CONFIG.min_delay == 0.1
        assert PARSING_RETRY_CONFIG.max_delay == 2.0
        assert PARSING_RETRY_CONFIG.jitter is False
        assert ValueError in PARSING_RETRY_CONFIG.retryable_exceptions
        assert AttributeError in PARSING_RETRY_CONFIG.retryable_exceptions
    
    def test_scraping_retry_config(self):
        """Test scraping retry configuration."""
        assert SCRAPING_RETRY_CONFIG.max_attempts == 4
        assert SCRAPING_RETRY_CONFIG.min_delay == 1.0
        assert SCRAPING_RETRY_CONFIG.max_delay == 15.0
        assert SCRAPING_RETRY_CONFIG.jitter is True
        assert ConnectionError in SCRAPING_RETRY_CONFIG.retryable_exceptions
        assert ValueError in SCRAPING_RETRY_CONFIG.retryable_exceptions


class TestRetryDecorator:
    """Test retry decorator functionality."""
    
    @patch('astroempires_scraper.utils.retry.logger')
    def test_retry_decorator_success(self, mock_logger):
        """Test retry decorator with successful function."""
        from astroempires_scraper.utils.retry import retry_with_backoff
        
        config = RetryConfig(max_attempts=3, min_delay=0.01)
        
        @retry_with_backoff(config)
        def test_func():
            return "success"
        
        result = test_func()
        assert result == "success"
    
    @patch('astroempires_scraper.utils.retry.logger')
    @patch('time.sleep')
    def test_retry_decorator_with_retry(self, mock_sleep, mock_logger):
        """Test retry decorator with retryable exception."""
        from astroempires_scraper.utils.retry import retry_with_backoff
        
        config = RetryConfig(max_attempts=3, min_delay=0.01)
        call_count = 0
        
        @retry_with_backoff(config)
        def test_func():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ConnectionError("Temporary failure")
            return "success"
        
        result = test_func()
        assert result == "success"
        assert call_count == 2
    
    @patch('astroempires_scraper.utils.retry.logger')
    def test_retry_decorator_failure(self, mock_logger):
        """Test retry decorator with exhausted retries."""
        from astroempires_scraper.utils.retry import retry_with_backoff
        
        config = RetryConfig(max_attempts=2, min_delay=0.01)
        
        @retry_with_backoff(config)
        def test_func():
            raise ConnectionError("Persistent failure")
        
        with pytest.raises(Exception):  # tenacity wraps the original exception
            test_func()
