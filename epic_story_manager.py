#!/usr/bin/env python3
"""
Epic and User Story Manager for Backlog Refinement Workshop
==========================================================

This module manages the creation and tracking of Epics and User Stories
during backlog refinement workshops, automatically syncing with Azure DevOps.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json
from azure_devops_client import AzureDevOpsClient

class EpicStoryManager:
    def __init__(self):
        self.azure_client = AzureDevOpsClient()
        self.created_epics = {}  # Track created epics by name
        self.created_stories = {}  # Track created stories by epic and story title
        self.workshop_session = {
            'session_id': f"workshop_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'start_time': datetime.now().isoformat(),
            'epics': [],
            'stories': [],
            'tasks': []
        }
    
    def create_epic(self, epic_name: str, epic_description: str = "") -> Optional[Dict]:
        """Create an Epic in Azure DevOps and track it locally"""
        print(f"\n🏗️  Creating Epic: {epic_name}")
        
        # Check if epic already exists
        if epic_name in self.created_epics:
            print(f"   Epic '{epic_name}' already exists (ID: {self.created_epics[epic_name]['id']})")
            return self.created_epics[epic_name]
        
        # Create epic in Azure DevOps
        epic_data = self.azure_client.create_epic(epic_name, epic_description)
        
        if epic_data:
            # Track locally
            self.created_epics[epic_name] = {
                'id': epic_data['id'],
                'title': epic_name,
                'description': epic_description,
                'url': epic_data.get('_links', {}).get('html', {}).get('href', ''),
                'created_at': datetime.now().isoformat()
            }
            
            # Add to workshop session
            self.workshop_session['epics'].append(self.created_epics[epic_name])
            
            print(f"   ✅ Epic created successfully (ID: {epic_data['id']})")
            return epic_data
        else:
            print(f"   ❌ Failed to create Epic: {epic_name}")
            return None
    
    def create_user_story(self, epic_name: str, story_title: str, story_description: str = "", 
                         acceptance_criteria: str = "", tasks: List[str] = None) -> Optional[Dict]:
        """Create a User Story in Azure DevOps under the specified Epic"""
        print(f"\n📋 Creating User Story: {story_title}")
        
        # Get epic ID
        if epic_name not in self.created_epics:
            print(f"   ❌ Epic '{epic_name}' not found. Please create the Epic first.")
            return None
        
        epic_id = self.created_epics[epic_name]['id']
        
        # Check if story already exists
        story_key = f"{epic_name}:{story_title}"
        if story_key in self.created_stories:
            print(f"   User Story '{story_title}' already exists (ID: {self.created_stories[story_key]['id']})")
            return self.created_stories[story_key]
        
        # Create user story in Azure DevOps
        story_data = self.azure_client.create_user_story(
            story_title, 
            story_description, 
            acceptance_criteria,
            epic_id
        )
        
        if story_data:
            # Track locally
            self.created_stories[story_key] = {
                'id': story_data['id'],
                'title': story_title,
                'description': story_description,
                'acceptance_criteria': acceptance_criteria,
                'epic_id': epic_id,
                'epic_name': epic_name,
                'url': story_data.get('_links', {}).get('html', {}).get('href', ''),
                'created_at': datetime.now().isoformat(),
                'tasks': tasks or []
            }
            
            # Add to workshop session
            self.workshop_session['stories'].append(self.created_stories[story_key])
            
            print(f"   ✅ User Story created successfully (ID: {story_data['id']})")
            
            # Create tasks if provided
            if tasks:
                self.create_tasks_for_story(story_data['id'], tasks)
            
            return story_data
        else:
            print(f"   ❌ Failed to create User Story: {story_title}")
            return None
    
    def create_tasks_for_story(self, story_id: int, tasks: List[str]) -> List[Dict]:
        """Create Tasks in Azure DevOps under the specified User Story"""
        print(f"   📝 Creating {len(tasks)} tasks for User Story {story_id}")
        
        created_tasks = []
        for i, task_description in enumerate(tasks, 1):
            task_data = self.azure_client.create_task(
                f"Task {i}: {task_description}",
                task_description,
                story_id
            )
            
            if task_data:
                created_tasks.append(task_data)
                print(f"      ✅ Task {i} created (ID: {task_data['id']})")
            else:
                print(f"      ❌ Failed to create Task {i}")
        
        return created_tasks
    
    def update_story_status(self, epic_name: str, story_title: str, new_status: str) -> bool:
        """Update the status of a User Story"""
        story_key = f"{epic_name}:{story_title}"
        
        if story_key not in self.created_stories:
            print(f"   ❌ User Story '{story_title}' not found")
            return False
        
        story_id = self.created_stories[story_key]['id']
        success = self.azure_client.update_work_item_state(story_id, new_status)
        
        if success:
            self.created_stories[story_key]['status'] = new_status
            print(f"   ✅ Updated User Story '{story_title}' status to '{new_status}'")
        else:
            print(f"   ❌ Failed to update User Story '{story_title}' status")
        
        return success
    
    def get_epic_id(self, epic_name: str) -> Optional[int]:
        """Get the Azure DevOps ID for an Epic"""
        if epic_name in self.created_epics:
            return self.created_epics[epic_name]['id']
        return None
    
    def get_story_id(self, epic_name: str, story_title: str) -> Optional[int]:
        """Get the Azure DevOps ID for a User Story"""
        story_key = f"{epic_name}:{story_title}"
        if story_key in self.created_stories:
            return self.created_stories[story_key]['id']
        return None
    
    def export_workshop_session(self, filename: str = None) -> str:
        """Export the workshop session data to JSON"""
        if not filename:
            filename = f"workshop_session_{self.workshop_session['session_id']}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.workshop_session, f, indent=2)
        
        print(f"\n📄 Workshop session exported to: {filename}")
        return filename
    
    def print_workshop_summary(self):
        """Print a summary of the workshop session"""
        print(f"\n📊 Workshop Session Summary")
        print(f"=" * 50)
        print(f"Session ID: {self.workshop_session['session_id']}")
        print(f"Start Time: {self.workshop_session['start_time']}")
        print(f"Epics Created: {len(self.workshop_session['epics'])}")
        print(f"User Stories Created: {len(self.workshop_session['stories'])}")
        
        print(f"\nEpics:")
        for epic in self.workshop_session['epics']:
            print(f"  [{epic['id']}] {epic['title']}")
        
        print(f"\nUser Stories:")
        for story in self.workshop_session['stories']:
            print(f"  [{story['id']}] {story['title']} (Epic: {story['epic_name']})")
    
    def get_azure_devops_backlog_url(self) -> str:
        """Get the Azure DevOps backlog URL for the project"""
        org_url = self.azure_client.org_url
        project = self.azure_client.project
        return f"{org_url}/{project}/_backlogs/backlog/{project}%20Team/Backlog%20items"
    
    def create_workshop_query(self, session_id: str) -> Optional[Dict]:
        """Create a saved query for the workshop-created items"""
        query_name = f"Workshop Created Items - {session_id}"
        query_description = f"Items created during the backlog refinement workshop session {session_id}. Includes Epics, User Stories, and Tasks created by the automated workshop script."
        
        # WIQL query to find items created by our script (IDs 375+)
        wiql_query = f"""
            SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
            FROM WorkItems
            WHERE [System.TeamProject] = '{self.azure_client.project}'
            AND [System.Id] >= 375
            AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
            ORDER BY [System.Id]
        """
        
        return self.azure_client.create_saved_query(query_name, query_description, wiql_query)
    
    def create_hierarchical_query(self, session_id: str) -> Optional[Dict]:
        """Create a saved query showing the hierarchical structure of workshop items"""
        query_name = f"Workshop Hierarchy - {session_id}"
        query_description = f"Hierarchical view of items created during workshop session {session_id}. Shows Epics with their related User Stories and Tasks."
        
        # WIQL query to find items with their relationships
        wiql_query = f"""
            SELECT [System.Id], [System.Title], [System.WorkItemType], [System.State], [System.AssignedTo], [System.CreatedDate]
            FROM WorkItems
            WHERE [System.TeamProject] = '{self.azure_client.project}'
            AND [System.Id] >= 375
            AND [System.WorkItemType] IN ('Epic', 'User Story', 'Task')
            ORDER BY [System.WorkItemType], [System.Id]
        """
        
        return self.azure_client.create_saved_query(query_name, query_description, wiql_query)