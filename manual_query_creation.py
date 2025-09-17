#!/usr/bin/env python3
"""
Manual Query Creation
====================

Create a simple WIQL query manually for the workshop items.
This bypasses the complex Azure DevOps client to avoid hanging issues.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_wiql_queries():
    """Create WIQL queries for manual use in Azure DevOps"""
    
    org_url = os.getenv('AZURE_DEVOPS_ORG_URL')
    project = os.getenv('AZURE_DEVOPS_PROJECT')
    
    if not org_url or not project:
        print("❌ Missing Azure DevOps configuration in .env file")
        return
    
    print("🎯 Manual Query Creation for Workshop Items")
    print("="*60)
    
    # Query 1: All workshop-created items
    query1 = f"""
-- Workshop Created Items Query
-- Copy this query into Azure DevOps > Boards > Queries > New Query

SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
FROM WorkItems
WHERE [System.TeamProject] = '{project}'
AND [System.Id] >= 375
AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
ORDER BY [System.Id]
"""
    
    # Query 2: Hierarchical view
    query2 = f"""
-- Workshop Hierarchy Query
-- Copy this query into Azure DevOps > Boards > Queries > New Query

SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
FROM WorkItems
WHERE [System.TeamProject] = '{project}'
AND [System.Id] >= 375
AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
ORDER BY [System.WorkItemType], [System.Id]
"""
    
    # Query 3: Recent items (last 7 days)
    query3 = f"""
-- Recent Workshop Items Query
-- Copy this query into Azure DevOps > Boards > Queries > New Query

SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
FROM WorkItems
WHERE [System.TeamProject] = '{project}'
AND [System.Id] >= 375
AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
AND [System.CreatedDate] >= @Today - 7
ORDER BY [System.CreatedDate] DESC, [System.Id]
"""
    
    print("\n📋 QUERY 1: Workshop Created Items")
    print("-" * 50)
    print(query1)
    
    print("\n📋 QUERY 2: Workshop Hierarchy")
    print("-" * 50)
    print(query2)
    
    print("\n📋 QUERY 3: Recent Workshop Items")
    print("-" * 50)
    print(query3)
    
    print("\n💡 HOW TO USE THESE QUERIES:")
    print("1. Go to Azure DevOps: " + org_url)
    print("2. Navigate to: Boards > Queries")
    print("3. Click 'New Query'")
    print("4. Switch to 'WIQL' tab")
    print("5. Copy and paste one of the queries above")
    print("6. Click 'Save' and give it a descriptive name")
    
    print("\n🔗 DIRECT LINKS:")
    print(f"   • Project: {org_url}/{project}")
    print(f"   • Queries: {org_url}/{project}/_queries")
    print(f"   • Backlog: {org_url}/{project}/_backlogs/backlog/{project}%20Team/Backlog%20items")
    
    # Save queries to files
    with open("workshop_query_1_items.wiql", "w") as f:
        f.write(query1)
    
    with open("workshop_query_2_hierarchy.wiql", "w") as f:
        f.write(query2)
    
    with open("workshop_query_3_recent.wiql", "w") as f:
        f.write(query3)
    
    print("\n✅ Queries saved to files:")
    print("   • workshop_query_1_items.wiql")
    print("   • workshop_query_2_hierarchy.wiql") 
    print("   • workshop_query_3_recent.wiql")

if __name__ == "__main__":
    create_wiql_queries()
