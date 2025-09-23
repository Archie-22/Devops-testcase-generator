#!/usr/bin/env python3
"""
Create Workshop Query
=====================

This script creates a saved query in Azure DevOps for the items
created by the workshop script.
"""

import sys
from datetime import datetime
from azure_devops_client import AzureDevOpsClient
from config import Config

def create_workshop_queries():
    """Create saved queries for workshop-created items"""
    print("🎯 Creating Saved Queries for Workshop Items")
    print("="*60)
    
    # Initialize the client
    client = AzureDevOpsClient()
    
    # Generate a session ID based on current date/time
    session_id = f"workshop_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Create the main workshop items query
    print("\n🔍 Creating 'Workshop Created Items' query...")
    items_query = create_workshop_items_query(client, session_id)
    
    if items_query:
        print(f"   ✅ Query created successfully!")
        print(f"   📋 Query Name: {items_query['name']}")
        print(f"   🔗 Query URL: {items_query.get('_links', {}).get('html', {}).get('href', '')}")
    else:
        print(f"   ❌ Failed to create items query")
    
    # Create the hierarchical query
    print("\n🔍 Creating 'Workshop Hierarchy' query...")
    hierarchy_query = create_hierarchical_query(client, session_id)
    
    if hierarchy_query:
        print(f"   ✅ Query created successfully!")
        print(f"   📋 Query Name: {hierarchy_query['name']}")
        print(f"   🔗 Query URL: {hierarchy_query.get('_links', {}).get('html', {}).get('href', '')}")
    else:
        print(f"   ❌ Failed to create hierarchy query")
    
    # Create a query for recent items (last 7 days)
    print("\n🔍 Creating 'Recent Workshop Items' query...")
    recent_query = create_recent_items_query(client, session_id)
    
    if recent_query:
        print(f"   ✅ Query created successfully!")
        print(f"   📋 Query Name: {recent_query['name']}")
        print(f"   🔗 Query URL: {recent_query.get('_links', {}).get('html', {}).get('href', '')}")
    else:
        print(f"   ❌ Failed to create recent items query")
    
    print("\n💡 You can now use these saved queries in Azure DevOps to:")
    print("   • View all items created during workshops")
    print("   • Track progress on workshop items")
    print("   • Share the results with your team")
    print("   • Access the items anytime from the Queries section")
    
    return items_query, hierarchy_query, recent_query

def create_workshop_items_query(client, session_id):
    """Create a query for all workshop-created items"""
    query_name = f"Workshop Created Items - {session_id}"
    query_description = f"All items created by the backlog refinement workshop script. Includes Epics, User Stories, and Tasks created during automated workshop sessions."
    
    wiql_query = f"""
        SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
        FROM WorkItems
        WHERE [System.TeamProject] = '{client.project}'
        AND [System.Id] >= 375
        AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
        ORDER BY [System.Id]
    """
    
    return client.create_saved_query(query_name, query_description, wiql_query)

def create_hierarchical_query(client, session_id):
    """Create a query showing hierarchical structure"""
    query_name = f"Workshop Hierarchy - {session_id}"
    query_description = f"Hierarchical view of workshop-created items. Shows Epics with their related User Stories and Tasks in a structured format."
    
    wiql_query = f"""
        SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
        FROM WorkItems
        WHERE [System.TeamProject] = '{client.project}'
        AND [System.Id] >= 375
        AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
        ORDER BY [System.WorkItemType], [System.Id]
    """
    
    return client.create_saved_query(query_name, query_description, wiql_query)

def create_recent_items_query(client, session_id):
    """Create a query for items created in the last 7 days"""
    query_name = f"Recent Workshop Items - {session_id}"
    query_description = f"Workshop-created items from the last 7 days. Useful for tracking recent workshop sessions and their outcomes."
    
    wiql_query = f"""
        SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
        FROM WorkItems
        WHERE [System.TeamProject] = '{client.project}'
        AND [System.Id] >= 375
        AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
        AND [System.CreatedDate] >= @Today - 7
        ORDER BY [System.CreatedDate] DESC, [System.Id]
    """
    
    return client.create_saved_query(query_name, query_description, wiql_query)

def list_existing_queries():
    """List all existing saved queries"""
    print("\n📋 Existing Saved Queries:")
    print("-" * 40)
    
    client = AzureDevOpsClient()
    queries = client.get_saved_queries()
    
    if not queries:
        print("   No saved queries found.")
        return
    
    for query in queries:
        print(f"   [{query['id']}] {query['name']}")
        print(f"       Description: {query.get('description', 'No description')}")
        print(f"       URL: {query.get('_links', {}).get('html', {}).get('href', '')}")
        print()

def main():
    """Main entry point"""
    parser = sys.argv[1] if len(sys.argv) > 1 else ""
    
    if parser == "--list":
        list_existing_queries()
        return
    
    # Check configuration
    if not Config.AZURE_DEVOPS_ORG_URL or not Config.AZURE_DEVOPS_PAT:
        print("❌ Error: Azure DevOps configuration missing.")
        print("Please set AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT environment variables.")
        sys.exit(1)
    
    try:
        create_workshop_queries()
        print("\n✅ Query creation completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during query creation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
