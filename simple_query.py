#!/usr/bin/env python3
"""
Simple Query for Created Items
==============================

This script directly queries Azure DevOps for the items created by our script.
"""

import sys
import requests
from azure_devops_client import AzureDevOpsClient
from config import Config

def get_work_item_details(client, work_item_id):
    """Get detailed information about a specific work item"""
    url = f"{client.org_url}/{client.project}/_apis/wit/workItems/{work_item_id}?$expand=relations&api-version=7.0"
    
    try:
        response = requests.get(url, headers=client.headers)
        response.raise_for_status()
        
        work_item = response.json()
        
        # Extract relevant fields
        item_data = {
            'id': work_item['id'],
            'title': work_item['fields'].get('System.Title', ''),
            'work_item_type': work_item['fields'].get('System.WorkItemType', ''),
            'state': work_item['fields'].get('System.State', ''),
            'url': work_item.get('_links', {}).get('html', {}).get('href', ''),
            'relations': work_item.get('relations', [])
        }
        
        return item_data
    except Exception as e:
        print(f"Error getting work item {work_item_id}: {e}")
        return None

def query_recent_items():
    """Query for items created by our script (IDs 375+)"""
    print("🔍 Querying Azure DevOps for items created by our script...")
    
    client = AzureDevOpsClient()
    
    # Query for items with IDs 375 and above (our script started from there)
    print("\n📋 Getting work items created by our script...")
    
    # Get items in batches to avoid timeouts
    all_items = []
    start_id = 375
    end_id = 500  # Reasonable upper limit
    
    print(f"🔍 Querying work items from ID {start_id} to {end_id}...")
    
    for work_item_id in range(start_id, end_id + 1):
        item = get_work_item_details(client, work_item_id)
        if item:
            all_items.append(item)
            print(f"   Found: [{item['id']}] {item['title']} ({item['work_item_type']})")
    
    print(f"\n📊 Found {len(all_items)} items created by our script")
    
    # Categorize items
    epics = [item for item in all_items if item['work_item_type'] == 'Epic']
    user_stories = [item for item in all_items if item['work_item_type'] == 'User Story']
    tasks = [item for item in all_items if item['work_item_type'] == 'Task']
    
    # Display hierarchy
    print_hierarchy(epics, user_stories, tasks)
    
    return epics, user_stories, tasks

def print_hierarchy(epics, user_stories, tasks):
    """Print the hierarchical structure"""
    print("\n" + "="*80)
    print("📊 HIERARCHICAL STRUCTURE OF CREATED ITEMS")
    print("="*80)
    
    print(f"\n🏗️  EPICS ({len(epics)} items):")
    for epic in epics:
        print(f"   [{epic['id']}] {epic['title']}")
        print(f"       State: {epic['state']}")
        print(f"       URL: {epic['url']}")
        
        # Find user stories linked to this epic
        epic_stories = []
        for story in user_stories:
            for relation in story['relations']:
                if relation['rel'] == 'System.LinkTypes.Hierarchy-Reverse':
                    related_id = int(relation['url'].split('/')[-1])
                    if related_id == epic['id']:
                        epic_stories.append(story)
                        break
        
        print(f"       📋 User Stories ({len(epic_stories)} items):")
        for story in epic_stories:
            print(f"           [{story['id']}] {story['title']}")
            print(f"               State: {story['state']}")
            print(f"               URL: {story['url']}")
            
            # Find tasks linked to this story
            story_tasks = []
            for task in tasks:
                for relation in task['relations']:
                    if relation['rel'] == 'System.LinkTypes.Hierarchy-Reverse':
                        related_id = int(relation['url'].split('/')[-1])
                        if related_id == story['id']:
                            story_tasks.append(task)
                            break
            
            print(f"               📝 Tasks ({len(story_tasks)} items):")
            for task in story_tasks:
                print(f"                   [{task['id']}] {task['title']}")
                print(f"                       State: {task['state']}")
                print(f"                       URL: {task['url']}")
        
        print()
    
    # Summary
    print("\n📈 SUMMARY:")
    print(f"   Total Epics: {len(epics)}")
    print(f"   Total User Stories: {len(user_stories)}")
    print(f"   Total Tasks: {len(tasks)}")
    print(f"   Total Items: {len(epics) + len(user_stories) + len(tasks)}")

def main():
    """Main entry point"""
    print("🎯 Azure DevOps Created Items Query")
    print("="*50)
    
    # Check configuration
    if not Config.AZURE_DEVOPS_ORG_URL or not Config.AZURE_DEVOPS_PAT:
        print("❌ Error: Azure DevOps configuration missing.")
        print("Please set AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT environment variables.")
        sys.exit(1)
    
    try:
        epics, user_stories, tasks = query_recent_items()
        print("\n✅ Query completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during query: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
