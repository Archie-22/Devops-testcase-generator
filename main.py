#!/usr/bin/env python3
"""
Azure DevOps Test Case Generator - Main Entry Point
==================================================

This is the main entry point for the Azure DevOps Test Case Generator.
It provides options to run the interactive workshop or generate test cases.
"""

import sys
import argparse
from typing import Optional
from config import Config
from interactive_workshop_devops import InteractiveWorkshop
from azure_devops_client import AzureDevOpsClient
from error_handler import handle_configuration_errors, safe_execute, log_error, check_system_health

def check_configuration() -> bool:
    """Check if all required configuration is present"""
    def _check_config():
        missing_config = []
        
        if not Config.AZURE_DEVOPS_ORG_URL:
            missing_config.append("AZURE_DEVOPS_ORG_URL")
        if not Config.AZURE_DEVOPS_PROJECT:
            missing_config.append("AZURE_DEVOPS_PROJECT")
        if not Config.AZURE_DEVOPS_PAT:
            missing_config.append("AZURE_DEVOPS_PAT")
        if not Config.OPENAI_API_KEY:
            missing_config.append("OPENAI_API_KEY")
        
        if missing_config:
            print("❌ Missing required configuration:")
            for config in missing_config:
                print(f"   - {config}")
            print("\nPlease create a .env file with the required values.")
            print("Copy env_example.txt to .env and fill in your actual values.")
            return False
        
        return True
    
    try:
        return handle_configuration_errors(_check_config)
    except Exception as e:
        log_error(e, "Configuration check")
        return False

def test_azure_devops_connection() -> bool:
    """Test the Azure DevOps connection"""
    print("🔍 Testing Azure DevOps connection...")
    
    def _test_connection():
        client = AzureDevOpsClient()
        pbis = client.get_open_pbis()
        print(f"✅ Successfully connected to Azure DevOps!")
        print(f"   Found {len(pbis)} work items in the project")
        return True
    
    try:
        return safe_execute(_test_connection) or False
    except Exception as e:
        log_error(e, "Azure DevOps connection test")
        print(f"❌ Failed to connect to Azure DevOps: {e}")
        return False

def run_interactive_workshop():
    """Run the interactive backlog refinement workshop"""
    print("🎯 Starting Interactive Backlog Refinement Workshop...")
    
    workshop = InteractiveWorkshop()
    success = workshop.start_workshop()
    
    if success:
        print("\n🎉 Workshop completed successfully!")
        print("Check your Azure DevOps backlog to see the created items.")
    else:
        print("\n❌ Workshop failed. Please check the error messages above.")
        sys.exit(1)

def run_test_case_generation():
    """Run test case generation for existing PBIs"""
    print("🧪 Starting Test Case Generation...")
    print("This feature is not yet implemented.")
    print("Please use the interactive workshop for now.")

def main():
    """Main entry point"""
    # Check system health first
    print("🔍 Checking system health...")
    health = check_system_health()
    health_issues = [k for k, v in health.items() if not v]
    if health_issues:
        print(f"⚠️  System health issues detected: {', '.join(health_issues)}")
        print("Continuing anyway, but some features may not work properly.")
    else:
        print("✅ System health check passed")
    print()
    
    parser = argparse.ArgumentParser(
        description="Azure DevOps Test Case Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --workshop          # Run interactive workshop
  python main.py --test-cases        # Generate test cases (not implemented yet)
  python main.py --test-connection   # Test Azure DevOps connection
        """
    )
    
    parser.add_argument(
        '--workshop', 
        action='store_true', 
        help='Run the interactive backlog refinement workshop'
    )
    parser.add_argument(
        '--test-cases', 
        action='store_true', 
        help='Generate test cases for existing PBIs (not implemented yet)'
    )
    parser.add_argument(
        '--test-connection', 
        action='store_true', 
        help='Test Azure DevOps connection'
    )
    
    args = parser.parse_args()
    
    # Check configuration first
    if not check_configuration():
        sys.exit(1)
    
    # If no arguments provided, show help
    if not any([args.workshop, args.test_cases, args.test_connection]):
        parser.print_help()
        print("\n💡 Quick Start:")
        print("1. Create a .env file with your Azure DevOps and OpenAI credentials")
        print("2. Run: python main.py --test-connection")
        print("3. Run: python main.py --workshop")
        return
    
    # Test connection if requested
    if args.test_connection:
        if test_azure_devops_connection():
            print("\n✅ Configuration is working correctly!")
        else:
            print("\n❌ Please check your Azure DevOps configuration.")
            sys.exit(1)
        return
    
    # Run workshop if requested
    if args.workshop:
        if not test_azure_devops_connection():
            print("\n❌ Cannot start workshop without a working Azure DevOps connection.")
            sys.exit(1)
        run_interactive_workshop()
        return
    
    # Generate test cases if requested
    if args.test_cases:
        run_test_case_generation()
        return

if __name__ == "__main__":
    main()
