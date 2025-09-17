#!/usr/bin/env python3
"""
Debug Test - Find the hanging issue
"""

print("Step 1: Basic Python working")

try:
    print("Step 2: Testing imports...")
    import os
    print("  ✓ os imported")
    
    import sys
    print("  ✓ sys imported")
    
    print("Step 3: Testing dotenv...")
    from dotenv import load_dotenv
    print("  ✓ dotenv imported")
    
    print("Step 4: Loading .env...")
    load_dotenv()
    print("  ✓ .env loaded")
    
    print("Step 5: Testing config...")
    org_url = os.getenv('AZURE_DEVOPS_ORG_URL')
    project = os.getenv('AZURE_DEVOPS_PROJECT')
    pat = os.getenv('AZURE_DEVOPS_PAT')
    
    print(f"  ✓ Org URL: {org_url[:20]}..." if org_url else "  ❌ No org URL")
    print(f"  ✓ Project: {project}" if project else "  ❌ No project")
    print(f"  ✓ PAT: {'Set' if pat else 'Not set'}")
    
    print("Step 6: Testing requests...")
    import requests
    print("  ✓ requests imported")
    
    print("✅ All basic imports successful!")
    
except Exception as e:
    print(f"❌ Error at step: {e}")
    import traceback
    traceback.print_exc()

