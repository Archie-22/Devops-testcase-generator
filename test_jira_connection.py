#!/usr/bin/env python3
"""
Test Jira Connection Script

This script tests the connection to your Jira instance and displays
basic information about your project and available issue types.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from jira_client import JiraClient
from config import Config

def main():
    print("🔍 Testing Jira Connection...")
    print("=" * 50)
    
    # Check if required environment variables are set
    required_vars = [
        'JIRA_BASE_URL',
        'JIRA_USERNAME', 
        'JIRA_API_TOKEN',
        'JIRA_PROJECT_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not getattr(Config, var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file.")
        print("Copy env_example.txt to .env and fill in your values.")
        return False
    
    print("✅ All required environment variables are set")
    print(f"   Jira URL: {Config.JIRA_BASE_URL}")
    print(f"   Username: {Config.JIRA_USERNAME}")
    print(f"   Project Key: {Config.JIRA_PROJECT_KEY}")
    print()
    
    # Initialize Jira client
    try:
        jira_client = JiraClient()
    except Exception as e:
        print(f"❌ Failed to initialize Jira client: {e}")
        return False
    
    # Test connection
    print("🔗 Testing connection to Jira...")
    if not jira_client.test_connection():
        return False
    
    print()
    
    # Get project information
    print("📋 Getting project information...")
    project_info = jira_client.get_project_info()
    if not project_info:
        return False
    
    print()
    
    # Get available issue types
    print("📝 Getting available issue types...")
    issue_types = jira_client.get_issue_types()
    if not issue_types:
        print("⚠️  Could not retrieve issue types")
    else:
        print(f"✅ Found {len(issue_types)} issue types")
    
    print()
    
    # Test getting user stories
    print("📖 Testing retrieval of user stories...")
    stories = jira_client.get_all_stories()
    if stories:
        print(f"✅ Found {len(stories)} user stories in project")
        print("   Sample stories:")
        for story in stories[:3]:  # Show first 3 stories
            print(f"   - {story['key']}: {story['title']}")
    else:
        print("ℹ️  No user stories found in project")
    
    print()
    print("🎉 Jira connection test completed successfully!")
    print("   You can now use the Jira integration features.")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
