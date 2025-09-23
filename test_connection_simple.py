#!/usr/bin/env python3
"""
Simple Connection Test
=====================

Test Azure DevOps connection without complex operations.
"""

import sys
import requests
from config import Config
from error_handler import handle_network_request, log_error, safe_execute

def test_simple_connection():
    """Test basic Azure DevOps connection"""
    print("🔍 Testing simple Azure DevOps connection...")
    
    if not Config.AZURE_DEVOPS_ORG_URL or not Config.AZURE_DEVOPS_PAT:
        print("❌ Missing configuration")
        return False
    
    # Test basic API call
    url = f"{Config.AZURE_DEVOPS_ORG_URL}/{Config.AZURE_DEVOPS_PROJECT}/_apis/projects?api-version=7.0"
    
    # Create headers
    import base64
    credentials = f":{Config.AZURE_DEVOPS_PAT}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/json'
    }
    
    try:
        print(f"Making request to: {url}")
        response = handle_network_request(lambda: requests.get(url, headers=headers, timeout=10))
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Connection successful!")
            return True
        else:
            print(f"❌ Connection failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Connection timed out")
        return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

if __name__ == "__main__":
    success = test_simple_connection()
    sys.exit(0 if success else 1)
