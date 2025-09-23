#!/usr/bin/env python3
"""
Error Handler Usage Examples
============================

This file demonstrates how to use the error_handler.py module
in your Azure DevOps Test Case Generator project.
"""

from error_handler import (
    handle_timeout, handle_network_request, handle_file_operations,
    handle_configuration_errors, safe_execute, log_error, check_system_health
)
import requests
import time
import json

def example_network_request():
    """Example of handling network requests with retry logic"""
    def make_request():
        return requests.get('https://dev.azure.com/your-org/_apis/projects', timeout=10)
    
    try:
        response = handle_network_request(make_request)
        print(f"Request successful: {response.status_code}")
        return response
    except Exception as e:
        log_error(e, "Network request to Azure DevOps")
        return None

def example_file_operations():
    """Example of handling file operations safely"""
    def read_config():
        with open('config.json', 'r') as f:
            return json.load(f)
    
    try:
        config = handle_file_operations(read_config)
        print("Config loaded successfully")
        return config
    except Exception as e:
        log_error(e, "Reading configuration file")
        return None

def example_timeout_protection():
    """Example of protecting against hanging scripts"""
    def potentially_slow_operation():
        # Simulate a slow operation
        time.sleep(5)
        return "Operation completed"
    
    try:
        result = handle_timeout(potentially_slow_operation)
        print(f"Operation result: {result}")
        return result
    except TimeoutError as e:
        log_error(e, "Slow operation timed out")
        return None

def example_safe_execution():
    """Example of safely executing any function"""
    def risky_function():
        # This might fail
        return 1 / 0
    
    result = safe_execute(risky_function)
    if result is None:
        print("Function failed safely")
    else:
        print(f"Function succeeded: {result}")

def main():
    """Run all examples"""
    print("=== Error Handler Examples ===\n")
    
    # Check system health first
    print("1. Checking system health...")
    health = check_system_health()
    for component, status in health.items():
        status_icon = "✅" if status else "❌"
        print(f"   {status_icon} {component}: {status}")
    print()
    
    # Test network request handling
    print("2. Testing network request handling...")
    example_network_request()
    print()
    
    # Test file operations
    print("3. Testing file operations...")
    example_file_operations()
    print()
    
    # Test timeout protection
    print("4. Testing timeout protection...")
    example_timeout_protection()
    print()
    
    # Test safe execution
    print("5. Testing safe execution...")
    example_safe_execution()
    print()
    
    print("=== Examples completed ===")

if __name__ == "__main__":
    main()
