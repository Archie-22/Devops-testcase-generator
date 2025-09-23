#!/usr/bin/env python3
"""
Comprehensive Error Handler for Azure DevOps Test Case Generator
==============================================================

This module provides centralized error handling for all types of errors including:
- Network timeouts and connection issues
- API rate limiting and authentication errors
- Script stalling and hanging issues
- File I/O errors
- Configuration errors
- Custom application errors
"""

import sys
import time
import logging
import traceback
import signal
from typing import Optional, Callable, Any, Dict
from datetime import datetime
import requests
from requests.exceptions import (
    Timeout, ConnectionError, RequestException, 
    HTTPError, TooManyRedirects, SSLError
)

class ErrorHandler:
    """Centralized error handling with timeout protection and retry logic"""
    
    def __init__(self, log_file: str = "error_log.txt"):
        self.log_file = log_file
        self.setup_logging()
        self.timeout_seconds = 30
        self.max_retries = 3
        self.retry_delay = 2
        
    def setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def handle_timeout(self, func: Callable, *args, **kwargs) -> Any:
        """Handle function execution with timeout protection"""
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Function {func.__name__} timed out after {self.timeout_seconds} seconds")
        
        # Set up timeout signal
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(self.timeout_seconds)
        
        try:
            result = func(*args, **kwargs)
            signal.alarm(0)  # Cancel timeout
            return result
        except TimeoutError as e:
            self.logger.error(f"Timeout error: {e}")
            raise
        except Exception as e:
            signal.alarm(0)  # Cancel timeout
            self.logger.error(f"Error in {func.__name__}: {e}")
            raise
        finally:
            signal.signal(signal.SIGALRM, old_handler)
    
    def handle_network_request(self, request_func: Callable, *args, **kwargs) -> Any:
        """Handle network requests with comprehensive error handling"""
        for attempt in range(self.max_retries):
            try:
                self.logger.info(f"Network request attempt {attempt + 1}/{self.max_retries}")
                return request_func(*args, **kwargs)
                
            except Timeout as e:
                self.logger.warning(f"Request timeout (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                else:
                    self.logger.error("Max retries exceeded for timeout")
                    raise
                    
            except ConnectionError as e:
                self.logger.warning(f"Connection error (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                    continue
                else:
                    self.logger.error("Max retries exceeded for connection error")
                    raise
                    
            except HTTPError as e:
                self.logger.error(f"HTTP error: {e}")
                if e.response.status_code == 429:  # Rate limiting
                    wait_time = int(e.response.headers.get('Retry-After', 60))
                    self.logger.info(f"Rate limited, waiting {wait_time} seconds")
                    time.sleep(wait_time)
                    continue
                else:
                    raise
                    
            except SSLError as e:
                self.logger.error(f"SSL error: {e}")
                raise
                
            except TooManyRedirects as e:
                self.logger.error(f"Too many redirects: {e}")
                raise
                
            except RequestException as e:
                self.logger.error(f"Request exception: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    raise
                    
            except Exception as e:
                self.logger.error(f"Unexpected error: {e}")
                raise
    
    def handle_file_operations(self, file_func: Callable, *args, **kwargs) -> Any:
        """Handle file operations with error recovery"""
        try:
            return file_func(*args, **kwargs)
        except FileNotFoundError as e:
            self.logger.error(f"File not found: {e}")
            raise
        except PermissionError as e:
            self.logger.error(f"Permission denied: {e}")
            raise
        except IOError as e:
            self.logger.error(f"IO error: {e}")
            raise
        except Exception as e:
            self.logger.error(f"File operation error: {e}")
            raise
    
    def handle_configuration_errors(self, config_func: Callable, *args, **kwargs) -> Any:
        """Handle configuration-related errors"""
        try:
            return config_func(*args, **kwargs)
        except KeyError as e:
            self.logger.error(f"Missing configuration key: {e}")
            raise
        except ValueError as e:
            self.logger.error(f"Invalid configuration value: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Configuration error: {e}")
            raise
    
    def log_error(self, error: Exception, context: str = ""):
        """Log error with full context and stack trace"""
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'stack_trace': traceback.format_exc()
        }
        
        self.logger.error(f"Error occurred: {error_info}")
        
        # Also write to a separate error file for detailed analysis
        with open(f"detailed_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log", 'w') as f:
            f.write(f"Error Details:\n")
            f.write(f"Timestamp: {error_info['timestamp']}\n")
            f.write(f"Type: {error_info['error_type']}\n")
            f.write(f"Message: {error_info['error_message']}\n")
            f.write(f"Context: {error_info['context']}\n")
            f.write(f"Stack Trace:\n{error_info['stack_trace']}\n")
    
    def safe_execute(self, func: Callable, *args, **kwargs) -> Optional[Any]:
        """Safely execute any function with comprehensive error handling"""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            self.log_error(e, f"Function: {func.__name__}")
            return None
    
    def check_system_health(self) -> Dict[str, bool]:
        """Check system health and connectivity"""
        health_status = {
            'internet_connection': False,
            'azure_devops_accessible': False,
            'file_system_writable': False,
            'python_environment': False
        }
        
        # Check internet connection
        try:
            response = requests.get('https://www.google.com', timeout=5)
            health_status['internet_connection'] = response.status_code == 200
        except:
            health_status['internet_connection'] = False
        
        # Check file system
        try:
            test_file = 'health_check_test.tmp'
            with open(test_file, 'w') as f:
                f.write('test')
            import os
            os.remove(test_file)
            health_status['file_system_writable'] = True
        except:
            health_status['file_system_writable'] = False
        
        # Check Python environment
        try:
            import sys
            import os
            health_status['python_environment'] = sys.version_info >= (3, 7)
        except:
            health_status['python_environment'] = False
        
        return health_status

# Global error handler instance
error_handler = ErrorHandler()

# Convenience functions for easy import
def handle_timeout(func, *args, **kwargs):
    """Handle function with timeout protection"""
    return error_handler.handle_timeout(func, *args, **kwargs)

def handle_network_request(request_func, *args, **kwargs):
    """Handle network request with retry logic"""
    return error_handler.handle_network_request(request_func, *args, **kwargs)

def handle_file_operations(file_func, *args, **kwargs):
    """Handle file operations safely"""
    return error_handler.handle_file_operations(file_func, *args, **kwargs)

def handle_configuration_errors(config_func, *args, **kwargs):
    """Handle configuration errors"""
    return error_handler.handle_configuration_errors(config_func, *args, **kwargs)

def safe_execute(func, *args, **kwargs):
    """Safely execute any function"""
    return error_handler.safe_execute(func, *args, **kwargs)

def log_error(error, context=""):
    """Log error with context"""
    error_handler.log_error(error, context)

def check_system_health():
    """Check system health"""
    return error_handler.check_system_health()

if __name__ == "__main__":
    # Test the error handler
    print("Testing Error Handler...")
    
    # Test system health
    health = check_system_health()
    print(f"System Health: {health}")
    
    # Test timeout handling
    def slow_function():
        time.sleep(35)  # This should timeout
    
    try:
        handle_timeout(slow_function)
    except TimeoutError as e:
        print(f"Timeout handled correctly: {e}")
    
    print("Error handler test completed!")
