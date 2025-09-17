#!/usr/bin/env python3
"""
Query Azure DevOps for Created Items
===================================

This script queries Azure DevOps to get the parent and child items
that were created by the workshop script.
"""

import sys
import requests
from azure_devops_client import AzureDevOpsClient
from config import Config

def query_created_items():
    """Query Azure DevOps for the items created by our script"""
    print("🔍 Querying Azure DevOps for created items...")
    
    # Initialize the client
    client = AzureDevOpsClient()
    
    # Get all work items
    print("\n📋 Getting all work items...")
    all_items = client.get_open_pbis()
    
    # Filter for items created by our script (Epics, User Stories, Tasks)
    # We'll look for items with IDs that match our recent creation pattern
    epics = []
    user_stories = []
    tasks = []
    
    print(f"\n🔍 Found {len(all_items)} total work items")
    
    # Get detailed information for recent items (IDs 375+ from our sessions)
    recent_ids = []
    for item in all_items:
        if item['id'] >= 375:  # Our script started creating items from ID 375
            recent_ids.append(item['id'])
    
    if recent_ids:
        print(f"📊 Getting details for {len(recent_ids)} recent items...")
        detailed_items = client.get_work_items_batch(recent_ids)
        
        # Categorize items by type
        for item in detailed_items:
            # Get work item type from the raw data
            work_item_type = get_work_item_type(client, item['id'])
            
            if work_item_type == 'Epic':
                epics.append(item)
            elif work_item_type == 'User Story':
                user_stories.append(item)
            elif work_item_type == 'Task':
                tasks.append(item)
    
    # Display results
    print_hierarchy(epics, user_stories, tasks, client)
    
    return epics, user_stories, tasks

def get_work_item_type(client, work_item_id):
    """Get the work item type for a specific item"""
    try:
        url = f"{client.org_url}/{client.project}/_apis/wit/workItems/{work_item_id}?api-version=7.0"
        response = requests.get(url, headers=client.headers)
        response.raise_for_status()
        
        work_item = response.json()
        return work_item['fields'].get('System.WorkItemType', 'Unknown')
    except Exception as e:
        print(f"Error getting work item type for {work_item_id}: {e}")
        return 'Unknown'

def get_work_item_relations(client, work_item_id):
    """Get the relations for a work item"""
    try:
        url = f"{client.org_url}/{client.project}/_apis/wit/workItems/{work_item_id}?$expand=relations&api-version=7.0"
        response = requests.get(url, headers=client.headers)
        response.raise_for_status()
        
        work_item = response.json()
        return work_item.get('relations', [])
    except Exception as e:
        print(f"Error getting relations for {work_item_id}: {e}")
        return []

def print_hierarchy(epics, user_stories, tasks, client):
    """Print the hierarchical structure of created items"""
    print("\n" + "="*80)
    print("📊 HIERARCHICAL STRUCTURE OF CREATED ITEMS")
    print("="*80)
    
    print(f"\n🏗️  EPICS ({len(epics)} items):")
    for epic in epics:
        print(f"   [{epic['id']}] {epic['title']}")
        print(f"       State: {epic['state']}")
        print(f"       URL: {epic['url']}")
        
        # Find related user stories
        epic_stories = []
        for story in user_stories:
            relations = get_work_item_relations(client, story['id'])
            for relation in relations:
                if relation['rel'] == 'System.LinkTypes.Hierarchy-Reverse':
                    # Check if this story is linked to our epic
                    related_id = int(relation['url'].split('/')[-1])
                    if related_id == epic['id']:
                        epic_stories.append(story)
                        break
        
        print(f"       📋 User Stories ({len(epic_stories)} items):")
        for story in epic_stories:
            print(f"           [{story['id']}] {story['title']}")
            print(f"               State: {story['state']}")
            print(f"               URL: {story['url']}")
            
            # Find related tasks
            story_tasks = []
            for task in tasks:
                relations = get_work_item_relations(client, task['id'])
                for relation in relations:
                    if relation['rel'] == 'System.LinkTypes.Hierarchy-Reverse':
                        # Check if this task is linked to our story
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
        epics, user_stories, tasks = query_created_items()
        print("\n✅ Query completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during query: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
