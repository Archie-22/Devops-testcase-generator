#!/usr/bin/env python3
"""
Duplicate Checker for Azure DevOps
Finds duplicate work items and marks them as "Removed"
"""

import os
import sys
import requests
from collections import defaultdict
from typing import Dict, List, Tuple
from azure_devops_client import AzureDevOpsClient
from config import Config

def find_duplicates_by_title(work_items: List[Dict]) -> Dict[str, List[Dict]]:
    """Group work items by title to find duplicates"""
    title_groups = defaultdict(list)
    
    for item in work_items:
        fields = item.get('fields', {})
        title = fields.get('System.Title', '').strip()
        if title:
            # Create a simplified item structure for consistency
            simplified_item = {
                'id': item['id'],
                'title': title,
                'workItemType': fields.get('System.WorkItemType', ''),
                'state': fields.get('System.State', ''),
                'createdDate': fields.get('System.CreatedDate', '')
            }
            title_groups[title].append(simplified_item)
    
    # Return only groups with more than one item (duplicates)
    return {title: items for title, items in title_groups.items() if len(items) > 1}

def find_duplicates_by_type_and_title(work_items: List[Dict]) -> Dict[Tuple[str, str], List[Dict]]:
    """Group work items by work item type and title to find duplicates"""
    type_title_groups = defaultdict(list)
    
    for item in work_items:
        fields = item.get('fields', {})
        work_item_type = fields.get('System.WorkItemType', '').strip()
        title = fields.get('System.Title', '').strip()
        if work_item_type and title:
            # Create a simplified item structure for consistency
            simplified_item = {
                'id': item['id'],
                'title': title,
                'workItemType': work_item_type,
                'state': fields.get('System.State', ''),
                'createdDate': fields.get('System.CreatedDate', '')
            }
            type_title_groups[(work_item_type, title)].append(simplified_item)
    
    # Return only groups with more than one item (duplicates)
    return {key: items for key, items in type_title_groups.items() if len(items) > 1}

def mark_duplicates_as_removed(client: AzureDevOpsClient, duplicates: Dict, keep_newest: bool = True) -> None:
    """Mark duplicate work items as 'Removed', keeping the newest one"""
    total_duplicates = 0
    marked_removed = 0
    
    for group_key, items in duplicates.items():
        if isinstance(group_key, tuple):
            work_item_type, title = group_key
            print(f"\n🔍 Found {len(items)} duplicate {work_item_type}s: '{title}'")
        else:
            print(f"\n🔍 Found {len(items)} duplicate items: '{group_key}'")
        
        total_duplicates += len(items)
        
        # Sort by creation date (newest first)
        sorted_items = sorted(items, key=lambda x: x.get('createdDate', ''), reverse=True)
        
        if keep_newest:
            # Keep the newest (first in sorted list)
            keep_item = sorted_items[0]
            remove_items = sorted_items[1:]
            print(f"   ✅ Keeping newest: ID {keep_item['id']} (Created: {keep_item.get('createdDate', 'Unknown')})")
        else:
            # Keep the oldest (last in sorted list)
            keep_item = sorted_items[-1]
            remove_items = sorted_items[:-1]
            print(f"   ✅ Keeping oldest: ID {keep_item['id']} (Created: {keep_item.get('createdDate', 'Unknown')})")
        
        # Mark the rest as "Removed"
        for item in remove_items:
            print(f"   🗑️  Marking as Removed: ID {item['id']} (Created: {item.get('createdDate', 'Unknown')})")
            
            success = client.update_work_item_state(item['id'], "Removed")
            if success:
                marked_removed += 1
            else:
                print(f"      ❌ Failed to mark ID {item['id']} as Removed")
    
    print(f"\n📊 Summary:")
    print(f"   Total duplicate items found: {total_duplicates}")
    print(f"   Successfully marked as Removed: {marked_removed}")
    print(f"   Items kept: {total_duplicates - marked_removed}")

def main():
    """Main function to check for and handle duplicates"""
    print("🔍 Azure DevOps Duplicate Checker")
    print("=" * 50)
    
    # Initialize client
    try:
        client = AzureDevOpsClient()
        print("✅ Connected to Azure DevOps")
    except Exception as e:
        print(f"❌ Failed to connect to Azure DevOps: {e}")
        return
    
    # Get all work items using WIQL (faster) then fetch details
    print("\n📋 Fetching all work items...")
    try:
        # First get work item IDs using WIQL
        url = f"{client.org_url}/{client.project}/_apis/wit/wiql?api-version=7.0"
        query = {
            "query": f"""
                SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State]
                FROM WorkItems
                WHERE [System.TeamProject] = '{client.project}'
                AND [System.State] <> 'Removed'
                ORDER BY [System.Id]
            """
        }
        
        response = requests.post(url, headers=client.headers, json=query)
        response.raise_for_status()
        
        work_item_ids = [item['id'] for item in response.json().get('workItems', [])]
        print(f"✅ Found {len(work_item_ids)} work items")
        
        if not work_item_ids:
            print("No work items found.")
            return
        
        # Fetch work item details in batches
        print("🔍 Fetching work item details...")
        batch_size = 200
        work_items = []
        
        for i in range(0, len(work_item_ids), batch_size):
            batch_ids = work_item_ids[i:i + batch_size]
            ids_param = ','.join(map(str, batch_ids))
            
            details_url = f"{client.org_url}/{client.project}/_apis/wit/workitems?ids={ids_param}&api-version=7.0"
            details_response = requests.get(details_url, headers=client.headers)
            details_response.raise_for_status()
            
            batch_details = details_response.json().get('value', [])
            work_items.extend(batch_details)
        
        print(f"✅ Fetched details for {len(work_items)} work items")
        
    except Exception as e:
        print(f"❌ Failed to fetch work items: {e}")
        return
    
    if not work_items:
        print("No work items found.")
        return
    
    # Find duplicates by title only
    print("\n🔍 Checking for duplicates by title...")
    title_duplicates = find_duplicates_by_title(work_items)
    
    if title_duplicates:
        print(f"Found {len(title_duplicates)} groups of duplicate titles:")
        for title, items in title_duplicates.items():
            print(f"  - '{title}': {len(items)} items")
    else:
        print("No duplicate titles found.")
    
    # Find duplicates by work item type and title
    print("\n🔍 Checking for duplicates by work item type and title...")
    type_title_duplicates = find_duplicates_by_type_and_title(work_items)
    
    if type_title_duplicates:
        print(f"Found {len(type_title_duplicates)} groups of duplicate type+title combinations:")
        for (work_item_type, title), items in type_title_duplicates.items():
            print(f"  - {work_item_type}: '{title}': {len(items)} items")
    else:
        print("No duplicate type+title combinations found.")
    
    # Ask user what to do
    if title_duplicates or type_title_duplicates:
        print(f"\n⚠️  Found duplicates! What would you like to do?")
        print("1. Mark duplicates as 'Removed' (keep newest)")
        print("2. Mark duplicates as 'Removed' (keep oldest)")
        print("3. Just show duplicates (don't modify)")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            print("\n🗑️  Marking duplicates as 'Removed' (keeping newest)...")
            if title_duplicates:
                mark_duplicates_as_removed(client, title_duplicates, keep_newest=True)
            if type_title_duplicates:
                mark_duplicates_as_removed(client, type_title_duplicates, keep_newest=True)
        elif choice == "2":
            print("\n🗑️  Marking duplicates as 'Removed' (keeping oldest)...")
            if title_duplicates:
                mark_duplicates_as_removed(client, title_duplicates, keep_newest=False)
            if type_title_duplicates:
                mark_duplicates_as_removed(client, type_title_duplicates, keep_newest=False)
        elif choice == "3":
            print("\n📋 Duplicate summary completed.")
        else:
            print("Exiting...")
    else:
        print("\n✅ No duplicates found! Your Azure DevOps project is clean.")

if __name__ == "__main__":
    main()

