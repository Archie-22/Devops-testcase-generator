#!/usr/bin/env python3
"""
Create Workshop Items in Azure DevOps
====================================

This script creates all work items from the complete backlog workshop output
in Azure DevOps, including Epics, User Stories, Tasks, and Test Cases.
"""

import json
from epic_story_manager import EpicStoryManager

def main():
    print("🚀 Creating Workshop Items in Azure DevOps")
    print("=" * 50)
    
    # Load the complete workshop output
    try:
        with open('complete_backlog_workshop_output.json', 'r') as f:
            workshop_data = json.load(f)
        print("✅ Loaded workshop data successfully")
    except FileNotFoundError:
        print("❌ Error: complete_backlog_workshop_output.json not found")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing JSON: {e}")
        return False
    
    # Initialize the manager
    manager = EpicStoryManager()
    
    # Create the Epic
    epic_data = workshop_data['epic']
    print(f"\n🏗️  Creating Epic: {epic_data['title']}")
    
    created_epic = manager.create_epic(
        epic_data['title'],
        epic_data['description']
    )
    
    if not created_epic:
        print("❌ Failed to create Epic. Cannot continue.")
        return False
    
    epic_id = created_epic['id']
    print(f"✅ Epic created successfully (ID: {epic_id})")
    
    # Create User Stories and their Tasks
    total_stories = len(workshop_data['user_stories'])
    total_tasks = 0
    total_test_cases = 0
    
    for i, story_data in enumerate(workshop_data['user_stories'], 1):
        print(f"\n📋 Creating User Story {i}/{total_stories}: {story_data['title']}")
        
        # Create User Story
        created_story = manager.create_user_story(
            epic_name=epic_data['title'],
            story_title=story_data['title'],
            story_description=story_data['description'],
            acceptance_criteria=story_data['acceptance_criteria'],
            tasks=[task['title'] for task in story_data['tasks']]
        )
        
        if not created_story:
            print(f"❌ Failed to create User Story: {story_data['title']}")
            continue
        
        story_id = created_story['id']
        print(f"✅ User Story created (ID: {story_id})")
        
        # Update status to Approved
        manager.update_story_status(
            epic_data['title'],
            story_data['title'],
            "Approved"
        )
        
        # Count tasks
        total_tasks += len(story_data['tasks'])
        
        # Create Test Cases
        if 'test_cases' in story_data:
            print(f"   🧪 Creating {len(story_data['test_cases'])} test cases...")
            
            for j, test_case in enumerate(story_data['test_cases'], 1):
                test_case_data = {
                    'title': test_case['title'],
                    'description': test_case['description'],
                    'steps': test_case['test_steps'],
                    'expected_results': test_case['expected_results'],
                    'priority': test_case['priority']
                }
                
                created_test_case = manager.azure_client.create_test_case(
                    test_case_data,
                    story_id
                )
                
                if created_test_case:
                    total_test_cases += 1
                    print(f"      ✅ Test Case {j} created (ID: {created_test_case['id']})")
                else:
                    print(f"      ❌ Failed to create Test Case {j}")
    
    # Print final summary
    print(f"\n🎉 Workshop Items Creation Complete!")
    print("=" * 50)
    print(f"📊 Summary:")
    print(f"  Epics Created: 1")
    print(f"  User Stories Created: {total_stories}")
    print(f"  Tasks Created: {total_tasks}")
    print(f"  Test Cases Created: {total_test_cases}")
    print(f"  Total Work Items: {1 + total_stories + total_tasks + total_test_cases}")
    
    # Export final session
    manager.export_workshop_session("final_workshop_session.json")
    manager.print_workshop_summary()
    
    print(f"\n🔗 View your backlog at:")
    print(f"   {manager.get_azure_devops_backlog_url()}")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        exit(1)

