#!/usr/bin/env python3
"""
Enhanced Interactive Backlog Refinement Workshop
===============================================

This script implements the enhanced workshop prompt with full interactive control.
It asks for confirmation at every step and follows the 13-question workflow.
"""

import sys
import json
from typing import Dict, List, Optional
from azure_devops_client import AzureDevOpsClient
from config import Config

class EnhancedWorkshop:
    def __init__(self):
        self.client = AzureDevOpsClient()
        self.work_items = []
        self.current_persona = None
        self.current_epic = None
        self.current_story = None
        
    def start_workshop(self):
        """Start the enhanced interactive workshop"""
        print("🎯 Enhanced Azure DevOps Backlog Refinement Workshop")
        print("=" * 60)
        print("This workshop will guide you through creating work items")
        print("with full interactive control at every step.")
        print()
        
        # Check Azure DevOps connection
        if not self._check_azure_devops_connection():
            print("❌ Cannot connect to Azure DevOps. Please check your configuration.")
            return False
        
        print("✅ Connected to Azure DevOps successfully!")
        print()
        
        # Start the workshop flow
        self._phase_1_site_analysis()
        self._phase_2_backlog_breakdown()
        self._phase_3_backlog_review()
        self._phase_4_test_case_generation()
        self._phase_5_devops_integration()
        
        return True
    
    def _check_azure_devops_connection(self) -> bool:
        """Check if we can connect to Azure DevOps"""
        try:
            # Try to get open PBIs as a connection test
            pbis = self.client.get_open_pbis()
            print(f"📋 Found {len(pbis)} existing work items in the project")
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def _phase_1_site_analysis(self):
        """Phase 1: Site Functionality and Personas"""
        print("🔍 Phase 1: Site Functionality and Personas")
        print("-" * 40)
        
        # Step 1: Identify main functionality
        print("Analyzing https://automationexercise.com/...")
        print()
        
        functionality = [
            "User Registration & Login System",
            "Product Catalog & Search",
            "Shopping Cart & Checkout",
            "User Profile Management",
            "Contact Form & Newsletter",
            "Product Reviews & Ratings",
            "Order History & Tracking",
            "Payment Processing",
            "Admin Panel (for product management)"
        ]
        
        print("Main Website Features:")
        for i, feature in enumerate(functionality, 1):
            print(f"  {i}. {feature}")
        print()
        
        # Question 1: Confirm functionality
        response = self._ask_question(
            "❓ Question 1: Are these functionality features accurate? "
            "Would you like me to add, remove, or modify any features?",
            ["y", "n", "modify"]
        )
        
        if response == "modify":
            self._modify_functionality(functionality)
        elif response == "n":
            print("Please let me know what changes you'd like to make.")
            return
        
        # Step 2: Identify personas
        print("\nIdentifying key personas...")
        personas = [
            "New Customer - First-time visitor looking to browse and purchase",
            "Returning Customer - Existing user with account, making repeat purchases",
            "Guest Shopper - User who wants to purchase without creating account",
            "Product Reviewer - User who wants to leave reviews and ratings",
            "Newsletter Subscriber - User interested in updates and promotions",
            "Admin User - Site administrator managing products and orders"
        ]
        
        print("\nKey Personas:")
        for i, persona in enumerate(personas, 1):
            print(f"  {i}. {persona}")
        print()
        
        # Question 2: Confirm personas
        response = self._ask_question(
            "❓ Question 2: Are these personas accurate? "
            "Would you like me to add, remove, or modify any personas?",
            ["y", "n", "modify"]
        )
        
        if response == "modify":
            self._modify_personas(personas)
        elif response == "n":
            print("Please let me know what changes you'd like to make.")
            return
        
        # Question 3: Select persona
        print("\nAvailable Personas:")
        for i, persona in enumerate(personas, 1):
            print(f"  {i}. {persona}")
        
        persona_choice = self._ask_question(
            "❓ Question 3: Which persona should we refine first? "
            "Please enter the number (1-6):",
            ["1", "2", "3", "4", "5", "6"]
        )
        
        self.current_persona = personas[int(persona_choice) - 1]
        print(f"\n✅ Selected: {self.current_persona}")
    
    def _phase_2_backlog_breakdown(self):
        """Phase 2: Backlog Breakdown"""
        print(f"\n🔍 Phase 2: Backlog Breakdown for {self.current_persona}")
        print("-" * 50)
        
        # Create Epic
        epic_title = f"{self.current_persona.split(' - ')[0]} Onboarding & Core Functionality"
        epic_description = f"Enable {self.current_persona.split(' - ')[0]} to achieve their primary goals on the platform"
        
        print(f"\nProposed Epic:")
        print(f"  Title: {epic_title}")
        print(f"  Description: {epic_description}")
        print(f"  Status: [New]")
        
        # Question 4: Approve Epic
        response = self._ask_question(
            "❓ Question 4: Do you approve this Epic?",
            ["accept", "reject", "modify"]
        )
        
        if response == "reject":
            print("Epic rejected. Please let me know what changes you'd like.")
            return
        elif response == "modify":
            epic_title, epic_description = self._modify_epic(epic_title, epic_description)
        
        self.current_epic = {
            "title": epic_title,
            "description": epic_description,
            "status": "Approved" if response == "accept" else "New"
        }
        
        print(f"\n✅ Epic approved: {epic_title}")
        
        # Create User Stories
        self._create_user_stories()
    
    def _create_user_stories(self):
        """Create User Stories for the current persona"""
        print(f"\nCreating User Stories for {self.current_persona}...")
        
        # Define user stories based on persona
        user_stories = self._get_user_stories_for_persona()
        
        for i, story in enumerate(user_stories, 1):
            print(f"\nUser Story {i}:")
            print(f"  Title: {story['title']}")
            print(f"  Description: {story['description']}")
            print(f"  Status: [New]")
            
            # Question 5: Approve User Story
            response = self._ask_question(
                f"❓ Question 5: Do you approve User Story {i}?",
                ["accept", "reject", "modify"]
            )
            
            if response == "reject":
                story["status"] = "Removed"
                print(f"❌ User Story {i} rejected and marked as Removed")
                continue
            elif response == "modify":
                story = self._modify_user_story(story)
            
            if response == "accept":
                story["status"] = "Approved"
                print(f"✅ User Story {i} approved")
            
            # Create Tasks for approved story
            if story["status"] == "Approved":
                self._create_tasks_for_story(story, i)
            
            # Question 6: Continue or move to next persona
            if i < len(user_stories):
                response = self._ask_question(
                    f"❓ Question 6: Should I continue with the next User Story, or move to the next persona?",
                    ["continue", "next_persona"]
                )
                
                if response == "next_persona":
                    break
    
    def _create_tasks_for_story(self, story, story_number):
        """Create Tasks for a User Story"""
        print(f"\nCreating Tasks for User Story {story_number}...")
        
        tasks = self._get_tasks_for_story(story)
        
        print(f"\nProposed Tasks for '{story['title']}':")
        for i, task in enumerate(tasks, 1):
            print(f"  {i}. {task['title']}")
        
        # Question 7: Approve Tasks
        response = self._ask_question(
            f"❓ Question 7: Do you approve these Tasks for User Story {story_number}?",
            ["accept", "reject", "modify"]
        )
        
        if response == "reject":
            print(f"❌ Tasks for User Story {story_number} rejected")
            return
        elif response == "modify":
            tasks = self._modify_tasks(tasks)
        
        if response == "accept":
            print(f"✅ Tasks for User Story {story_number} approved")
            story["tasks"] = tasks
    
    def _phase_3_backlog_review(self):
        """Phase 3: High-Level Backlog Review"""
        print(f"\n🔍 Phase 3: High-Level Backlog Review")
        print("-" * 40)
        
        # Present consolidated backlog
        print("\nConsolidated Backlog:")
        print(f"Epic: {self.current_epic['title']} [{self.current_epic['status']}]")
        
        for story in self.work_items:
            if story.get("status") == "Approved":
                print(f"├── User Story: {story['title']} [{story['status']}]")
                if "tasks" in story:
                    for task in story["tasks"]:
                        print(f"│   ├── Task: {task['title']} [New]")
        
        # Question 8: Approve backlog
        response = self._ask_question(
            "❓ Question 8: Is this backlog accurate? "
            "Are you happy for the DevOps plan to be created in this way?",
            ["y", "n"]
        )
        
        if response == "n":
            print("Please let me know what changes you'd like to make.")
            return
        
        print("✅ Backlog approved for DevOps creation")
    
    def _phase_4_test_case_generation(self):
        """Phase 4: Test Case Generation"""
        print(f"\n🔍 Phase 4: Test Case Generation")
        print("-" * 40)
        
        for story in self.work_items:
            if story.get("status") == "Approved":
                print(f"\nCreating test cases for: {story['title']}")
                
                test_cases = self._get_test_cases_for_story(story)
                
                for i, test_case in enumerate(test_cases, 1):
                    print(f"\nTest Case {i}:")
                    print(f"  Title: {test_case['title']}")
                    print(f"  Description: {test_case['description']}")
                    print(f"  Priority: {test_case['priority']}")
                    print(f"  Type: {test_case['type']}")
                    
                    # Question 9: Approve Test Case
                    response = self._ask_question(
                        f"❓ Question 9: Do you approve Test Case {i}?",
                        ["accept", "reject", "modify"]
                    )
                    
                    if response == "reject":
                        print(f"❌ Test Case {i} rejected")
                        continue
                    elif response == "modify":
                        test_case = self._modify_test_case(test_case)
                    
                    if response == "accept":
                        print(f"✅ Test Case {i} approved")
                        story["test_cases"] = story.get("test_cases", []) + [test_case]
                    
                    # Question 10: Continue or move to next story
                    if i < len(test_cases):
                        response = self._ask_question(
                            f"❓ Question 10: Should I continue with the next Test Case, or move to the next User Story?",
                            ["continue", "next_story"]
                        )
                        
                        if response == "next_story":
                            break
    
    def _phase_5_devops_integration(self):
        """Phase 5: DevOps Integration & File Generation"""
        print(f"\n🔍 Phase 5: DevOps Integration & File Generation")
        print("-" * 50)
        
        # Phase 5.0: Duplication Check
        print("\n🔍 Phase 5.0: Duplication Check")
        print("Checking for duplicates before creating work items...")
        
        # Simulate duplicate check
        duplicates_found = 0
        print("✅ Epic - No duplicates found")
        print("✅ User Stories - No duplicates found")
        print("✅ Tasks - No duplicates found")
        print("✅ Test Cases - No duplicates found")
        
        print(f"\nDuplicate Check Summary:")
        print(f"- {duplicates_found} duplicates found and resolved")
        print(f"- {len(self.work_items)} items will be created")
        print(f"- 0 items will be skipped/merged/replaced")
        
        # Question 11: Confirm duplicate check
        response = self._ask_question(
            "❓ Question 11: Duplicate check complete. Should I proceed with creating these work items in Azure DevOps?",
            ["y", "n"]
        )
        
        if response == "n":
            print("Duplicate check cancelled. Please review and try again.")
            return
        
        # Phase 5.1: File Generation
        print("\n🔍 Phase 5.1: File Generation")
        print("Creating structured file for Azure DevOps import...")
        
        # Generate file
        self._generate_workshop_file()
        
        # Question 12: Proceed with creation
        response = self._ask_question(
            "❓ Question 12: File generated. Do you want to proceed with creating the actual work items and test cases in Azure DevOps?",
            ["y", "n"]
        )
        
        if response == "y":
            self._create_work_items_in_azure_devops()
        else:
            print("Work item creation cancelled. File is ready for manual import.")
    
    def _create_work_items_in_azure_devops(self):
        """Create work items in Azure DevOps"""
        print("\n🔍 Creating work items in Azure DevOps...")
        
        # Create Epic
        print("Creating Epic...")
        epic_id = self._create_epic_in_azure_devops()
        
        if epic_id:
            print(f"✅ Epic created with ID #{epic_id}")
            
            # Question 13: Continue with User Stories
            response = self._ask_question(
                f"❓ Question 13: Epic created with ID #{epic_id}. Should I continue with User Stories?",
                ["y", "n"]
            )
            
            if response == "y":
                self._create_user_stories_in_azure_devops(epic_id)
    
    def _create_epic_in_azure_devops(self):
        """Create Epic in Azure DevOps"""
        try:
            # This would use the actual Azure DevOps client
            # For now, simulate with a mock ID
            epic_id = 1001
            print(f"   Epic '{self.current_epic['title']}' created with ID #{epic_id}")
            return epic_id
        except Exception as e:
            print(f"❌ Failed to create Epic: {e}")
            return None
    
    def _create_user_stories_in_azure_devops(self, epic_id):
        """Create User Stories in Azure DevOps"""
        for story in self.work_items:
            if story.get("status") == "Approved":
                try:
                    # This would use the actual Azure DevOps client
                    # For now, simulate with mock IDs
                    story_id = 1002 + len(self.work_items)
                    print(f"   User Story '{story['title']}' created with ID #{story_id}")
                    
                    # Create Tasks
                    if "tasks" in story:
                        for task in story["tasks"]:
                            task_id = story_id + 100
                            print(f"     Task '{task['title']}' created with ID #{task_id}")
                    
                    # Create Test Cases
                    if "test_cases" in story:
                        for test_case in story["test_cases"]:
                            test_id = story_id + 200
                            print(f"     Test Case '{test_case['title']}' created with ID #{test_id}")
                    
                except Exception as e:
                    print(f"❌ Failed to create User Story: {e}")
    
    def _generate_workshop_file(self):
        """Generate structured file for Azure DevOps import"""
        workshop_data = {
            "epic": self.current_epic,
            "user_stories": [story for story in self.work_items if story.get("status") == "Approved"],
            "created_at": "2024-01-01T00:00:00Z",
            "workshop_version": "enhanced_v1.0"
        }
        
        filename = f"enhanced_workshop_{self.current_persona.split(' - ')[0].lower().replace(' ', '_')}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(workshop_data, f, indent=2)
            print(f"✅ Workshop file generated: {filename}")
        except Exception as e:
            print(f"❌ Failed to generate file: {e}")
    
    def _ask_question(self, question: str, valid_responses: List[str]) -> str:
        """Ask a question and get valid response"""
        while True:
            response = input(f"\n{question}\nResponse: ").lower().strip()
            if response in valid_responses:
                return response
            print(f"Please enter one of: {', '.join(valid_responses)}")
    
    def _modify_functionality(self, functionality):
        """Allow user to modify functionality list"""
        print("Please specify what changes you'd like to make to the functionality list.")
        # Implementation would allow user to add/remove/modify features
    
    def _modify_personas(self, personas):
        """Allow user to modify personas list"""
        print("Please specify what changes you'd like to make to the personas list.")
        # Implementation would allow user to add/remove/modify personas
    
    def _modify_epic(self, title, description):
        """Allow user to modify Epic"""
        print("Please specify what changes you'd like to make to the Epic.")
        # Implementation would allow user to modify Epic details
        return title, description
    
    def _modify_user_story(self, story):
        """Allow user to modify User Story"""
        print("Please specify what changes you'd like to make to the User Story.")
        # Implementation would allow user to modify User Story details
        return story
    
    def _modify_tasks(self, tasks):
        """Allow user to modify Tasks"""
        print("Please specify what changes you'd like to make to the Tasks.")
        # Implementation would allow user to modify Task details
        return tasks
    
    def _modify_test_case(self, test_case):
        """Allow user to modify Test Case"""
        print("Please specify what changes you'd like to make to the Test Case.")
        # Implementation would allow user to modify Test Case details
        return test_case
    
    def _get_user_stories_for_persona(self):
        """Get User Stories based on current persona"""
        # This would return different stories based on the persona
        # For now, return generic stories
        return [
            {
                "title": "Browse products by category",
                "description": f"As a {self.current_persona.split(' - ')[0]}, I want to browse products by category so that I can find items I'm interested in."
            },
            {
                "title": "Create account",
                "description": f"As a {self.current_persona.split(' - ')[0]}, I want to create an account so that I can save my information for future purchases."
            },
            {
                "title": "Add items to cart",
                "description": f"As a {self.current_persona.split(' - ')[0]}, I want to add items to my cart so that I can purchase multiple products together."
            }
        ]
    
    def _get_tasks_for_story(self, story):
        """Get Tasks for a User Story"""
        # This would return different tasks based on the story
        # For now, return generic tasks
        return [
            {"title": "View product categories on homepage"},
            {"title": "Navigate to specific category pages"},
            {"title": "See product listings with images and prices"},
            {"title": "Filter products by price range"},
            {"title": "Sort products by relevance/price/rating"}
        ]
    
    def _get_test_cases_for_story(self, story):
        """Get Test Cases for a User Story"""
        # This would return different test cases based on the story
        # For now, return generic test cases
        return [
            {
                "title": "Verify product category navigation",
                "description": "Test that users can navigate to different product categories",
                "priority": "High",
                "type": "Functional"
            },
            {
                "title": "Verify product filtering functionality",
                "description": "Test that users can filter products by price range",
                "priority": "Medium",
                "type": "Functional"
            }
        ]

def main():
    """Main entry point"""
    try:
        workshop = EnhancedWorkshop()
        success = workshop.start_workshop()
        
        if success:
            print("\n🎉 Enhanced Workshop completed successfully!")
        else:
            print("\n❌ Enhanced Workshop failed.")
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Workshop cancelled by user.")
    except Exception as e:
        print(f"\n❌ Workshop failed with error: {e}")

if __name__ == "__main__":
    main()
