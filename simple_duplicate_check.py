#!/usr/bin/env python3
"""
Simple Duplicate Checker for Azure DevOps
Non-interactive version that just reports duplicates

This checks all existing work items (epics, user stories, tasks, test cases) for duplicates. 
It will list them in a simple list at the end of the duplication identification process. 
The user will then be asked one by one the work item and whether they agree it is a duplicate 
and should be marked removed
"""

import requests
import time
from collections import defaultdict
from azure_devops_client import AzureDevOpsClient

def make_request_with_retry(session, url, headers, json_data=None, method='GET', max_retries=3, timeout=30):
    """Make HTTP request with retry logic and exponential backoff"""
    response = None
    for attempt in range(max_retries + 1):
        try:
            print(f"   Attempt {attempt + 1}/{max_retries + 1} (timeout: {timeout}s)...")
            
            if method.upper() == 'POST':
                response = session.post(url, headers=headers, json=json_data, timeout=timeout)
            else:
                response = session.get(url, headers=headers, timeout=timeout)
            
            response.raise_for_status()
            return response
            
        except requests.exceptions.Timeout:
            if response:
                response.close()  # Close the connection
            if attempt < max_retries:
                wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                print(f"   ⏰ Timeout after {timeout}s, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"   ❌ Request timed out after {max_retries + 1} attempts")
                raise
        except requests.exceptions.RequestException as e:
            if response:
                response.close()  # Close the connection
            if attempt < max_retries:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"   ⚠️  Request failed: {e}, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"   ❌ Request failed after {max_retries + 1} attempts: {e}")
                raise
        finally:
            # Ensure response is closed
            if response:
                response.close()

def handle_api_stall():
    """Handle API connection stalls with helpful guidance"""
    print("\n⚠️  Azure DevOps API connection appears to be stalled...")
    print("   This can happen due to:")
    print("   - Network connectivity issues")
    print("   - Azure DevOps service delays")
    print("   - Authentication token expiration")
    print("   - Rate limiting")
    
    print("\n🔄 Suggested actions:")
    print("1. Check your internet connection")
    print("2. Verify Azure DevOps service status")
    print("3. Check if your PAT token is still valid")
    print("4. Try again in a few minutes")
    
    print("\n💡 Alternative approaches:")
    print("1. Run duplicate check manually in Azure DevOps web interface")
    print("2. Export work items to CSV and check for duplicates offline")
    print("3. Use Azure DevOps REST API directly with tools like Postman")
    print("4. Try the script again later when connectivity improves")
    
    return False  # Indicate failure to continue

def main():
    print("🔍 Simple Azure DevOps Duplicate Checker")
    print("=" * 50)
    
    # Create a session for proper connection management
    session = requests.Session()
    
    try:
        print("🔌 Connecting to Azure DevOps...")
        print("   Initializing client (this may take a moment)...")
        
        # CONNECTION PHASE: Initialize Azure DevOps client and verify connection
        # This phase establishes the connection to Azure DevOps using your configured
        # credentials (PAT token, org URL, project name) and tests the connection
        # before proceeding to fetch work item data. Timeout handling ensures the
        # script doesn't hang indefinitely if there are network or authentication issues.
        start_time = time.time()
        
        # Simple timeout check - if it takes more than 30 seconds, something's wrong
        print("   Checking initialization progress...")
        
        client = None
        try:
            client = AzureDevOpsClient()
        except Exception as e:
            print(f"❌ Client initialization failed: {e}")
            return handle_api_stall()
        
        init_time = time.time() - start_time
        
        if init_time > 30:
            print(f"⚠️  Client initialization took {init_time:.2f}s (longer than expected)")
        else:
            print(f"✅ Connected to Azure DevOps (took {init_time:.2f}s)")
        
        print(f"   Org URL: {client.org_url}")
        print(f"   Project: {client.project}")
        
        # DATA FETCHING PHASE: Retrieve all work items from Azure DevOps
        # This phase uses WIQL (Work Item Query Language) to get all work item IDs,
        # then fetches detailed information for each work item in batches. The timeout
        # handling with retries ensures reliable data retrieval even with large datasets
        # or network interruptions. Each batch request has a 30-second timeout with
        # up to 3 retries before giving up. We use a comprehensive filter to exclude
        # ALL work items where State <> 'Removed' at the database level.
        print("📋 Getting work item list...")
        print("   Filter: Work Item = Any, State <> 'Removed'")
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
        
        print("📋 Getting work item list...")
        response = make_request_with_retry(session, url, client.headers, json_data=query, method='POST')
        
        work_item_ids = [item['id'] for item in response.json().get('workItems', [])]
        print(f"✅ Found {len(work_item_ids)} work items")
        
        if not work_item_ids:
            print("No work items found.")
            return
        
        # Since we're already filtering at the WIQL level, we can use the work items directly
        # The WIQL query already excludes all items where State <> 'Removed'
        print("🔍 Processing work items (already filtered for State <> 'Removed')...")
        work_items = []
        
        # The WIQL response already contains the basic fields we need
        wiql_work_items = response.json().get('workItems', [])
        print(f"   Found {len(wiql_work_items)} work items with State <> 'Removed'")
        
        # If we need more detailed fields, we can fetch them in batches
        if len(wiql_work_items) > 0:
            print("🔍 Fetching additional work item details...")
            batch_size = 200
            work_item_ids = [item['id'] for item in wiql_work_items]
            
            for i in range(0, len(work_item_ids), batch_size):
                batch_ids = work_item_ids[i:i + batch_size]
                ids_param = ','.join(map(str, batch_ids))
                
                details_url = f"{client.org_url}/{client.project}/_apis/wit/workitems?ids={ids_param}&api-version=7.0"
                print(f"   Fetching batch {i//batch_size + 1} (items {i+1}-{min(i+batch_size, len(work_item_ids))})...")
                
                details_response = make_request_with_retry(session, details_url, client.headers, method='GET')
                
                batch_details = details_response.json().get('value', [])
                work_items.extend(batch_details)
        
        print(f"✅ Fetched details for {len(work_items)} work items")
        
        # Group by title and work item type
        # Note: All work items are already filtered for State <> 'Removed' at the WIQL level
        print("🔍 Analyzing for duplicates...")
        print("   All work items already filtered for State <> 'Removed'")
        groups = defaultdict(list)
        
        for item in work_items:
            fields = item.get('fields', {})
            title = fields.get('System.Title', '').strip()
            work_item_type = fields.get('System.WorkItemType', '').strip()
            state = fields.get('System.State', '').strip()
            
            if title and work_item_type:
                key = (work_item_type, title)
                groups[key].append({
                    'id': item['id'],
                    'title': title,
                    'type': work_item_type,
                    'state': state
                })
                # Debug: Show what we're grouping
                print(f"   📝 Grouping: ID {item['id']} - Type: '{work_item_type}' - Title: '{title}' - State: '{state}'")
        
        # Find duplicates
        duplicates = {key: items for key, items in groups.items() if len(items) > 1}
        
        if duplicates:
            print(f"\n⚠️  Found {len(duplicates)} groups of duplicates:")
            total_duplicates = 0
            
            for (work_item_type, title), items in duplicates.items():
                print(f"\n📋 {work_item_type}: '{title}'")
                print(f"   Count: {len(items)} items")
                total_duplicates += len(items)
                
                # Show details
                for i, item in enumerate(items, 1):
                    print(f"   {i}. ID {item['id']} - State: {item['state']}")
            
            print(f"\n📊 Summary:")
            print(f"   Total duplicate items: {total_duplicates}")
            print(f"   Groups with duplicates: {len(duplicates)}")
            print(f"   Items to keep: {len(duplicates)}")
            print(f"   Items to mark as Removed: {total_duplicates - len(duplicates)}")
            
            # Show the specific duplicates you mentioned
            product_browsing_duplicates = []
            for (work_item_type, title), items in duplicates.items():
                if title == "Product Browsing":
                    product_browsing_duplicates.extend(items)
            
            if product_browsing_duplicates:
                print(f"\n🎯 Your specific duplicates (Product Browsing):")
                for item in product_browsing_duplicates:
                    print(f"   ID {item['id']} - {item['type']} - State: {item['state']}")
            
            # Output complete list of duplicates
            print(f"\n📋 COMPLETE LIST OF DUPLICATES:")
            print("=" * 60)
            for i, ((work_item_type, title), items) in enumerate(duplicates.items(), 1):
                print(f"\n{i}. {work_item_type}: '{title}' ({len(items)} items)")
                for j, item in enumerate(items, 1):
                    print(f"   {j}. ID {item['id']} - State: {item['state']}")
            
            # Ask user one by one if they should be marked as removed
            print(f"\n🗑️  MARKING DUPLICATES AS 'REMOVED':")
            print("=" * 60)
            print("For each duplicate group, I'll keep the newest item and ask if you want to mark the others as 'Removed'.")
            print("Press Enter to skip a group, or type 'y' to mark duplicates as 'Removed'.\n")
            
            # For dry run, automatically choose option 3 (just show duplicates)
            print("🔍 DRY RUN MODE: Showing duplicates without making any changes")
            print("📋 Duplicate analysis complete. No changes made.")
            return
            
            marked_count = 0
            total_items_processed = 0
            
            # Flatten all duplicate items into a single list for one-by-one processing
            all_duplicate_items = []
            for (work_item_type, title), items in duplicates.items():
                # Sort by ID (assuming higher ID = newer, so keep the newest)
                sorted_items = sorted(items, key=lambda x: x['id'], reverse=True)
                keep_item = sorted_items[0]  # Keep newest (highest ID)
                remove_items = sorted_items[1:]  # Remove older items
                
                # Add the items to be reviewed (excluding the one we're keeping)
                for item in remove_items:
                    all_duplicate_items.append({
                        'item': item,
                        'type': work_item_type,
                        'title': title,
                        'keep_item': keep_item
                    })
            
            print(f"\n🔍 Processing {len(all_duplicate_items)} potential duplicate work items one by one...")
            print("=" * 60)
            
            for i, duplicate_info in enumerate(all_duplicate_items, 1):
                item = duplicate_info['item']
                work_item_type = duplicate_info['type']
                title = duplicate_info['title']
                keep_item = duplicate_info['keep_item']
                
                # Double-check that the item is not in "Removed" state
                if item['state'] and item['state'].lower() == 'removed':
                    print(f"\n📋 Item {i}/{len(all_duplicate_items)}")
                    print(f"   ⏭️  Skipping work item #{item['id']} - found to be in 'Removed' state")
                    continue
                
                print(f"\n📋 Item {i}/{len(all_duplicate_items)}")
                print(f"   🔍 Work item #{item['id']} has been identified as a duplicate.")
                print(f"      Type: {work_item_type}")
                print(f"      Title: '{title}'")
                print(f"      State: {item['state']}")
                print(f"      (Keeping: ID {keep_item['id']} as the newest)")
                
                if auto_mode:
                    is_duplicate = 'y'  # Automatically confirm as duplicate
                    print(f"      🚀 Auto-mode: Confirming as duplicate")
                else:
                    is_duplicate = input(f"      Is this a duplicate? (y/n): ").strip().lower()
                
                if is_duplicate == 'y':
                    if auto_mode:
                        mark_removed = 'y'  # Automatically mark as removed
                        print(f"      🚀 Auto-mode: Marking as 'Removed'")
                    else:
                        mark_removed = input(f"      Can work item #{item['id']} be marked as 'Removed' state? (y/n): ").strip().lower()
                    
                    if mark_removed == 'y':
                        print(f"      🗑️  Marking ID {item['id']} as 'Removed'...")
                        try:
                            success = client.update_work_item_state(item['id'], "Removed")
                            if success:
                                marked_count += 1
                                print(f"      ✅ Successfully marked ID {item['id']} as 'Removed'")
                            else:
                                print(f"      ❌ Failed to mark ID {item['id']} as 'Removed'")
                        except Exception as e:
                            print(f"      ❌ Error marking ID {item['id']}: {e}")
                    else:
                        print(f"      ❌ Work item #{item['id']} will not be marked as 'Removed'")
                else:
                    print(f"      ❌ Work item #{item['id']} is not considered a duplicate")
                
                total_items_processed += 1
            
            print(f"\n✅ SUMMARY:")
            print(f"   Total duplicate groups processed: {len(duplicates)}")
            print(f"   Items successfully marked as 'Removed': {marked_count}")
            print(f"   Items kept: {len(duplicates)}")
            
        else:
            print("\n✅ No duplicates found! Your Azure DevOps project is clean.")
            
    except requests.exceptions.Timeout:
        print("⏰ Connection timeout - Azure DevOps may be experiencing delays")
        return handle_api_stall()
    except requests.exceptions.RequestException as e:
        print(f"🌐 Network error: {e}")
        return handle_api_stall()
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return handle_api_stall()
    finally:
        # Always close the session to clean up connections
        print("🧹 Cleaning up connections...")
        session.close()
        print("✅ Connection cleanup complete")

if __name__ == "__main__":
    main()
