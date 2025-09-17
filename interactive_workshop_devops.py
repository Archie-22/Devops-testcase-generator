#!/usr/bin/env python3
"""
Interactive Backlog Refinement Workshop with Azure DevOps Integration
==================================================================

This script facilitates a backlog refinement workshop where Epics and User Stories
are automatically created in Azure DevOps as they are refined and approved.
"""

import sys
from typing import Dict, List, Optional
from epic_story_manager import EpicStoryManager
from config import Config

class InteractiveWorkshop:
    def __init__(self):
        self.manager = EpicStoryManager()
        self.current_epic = None
        self.current_story = None
        
    def start_workshop(self):
        """Start the interactive backlog refinement workshop"""
        print("🎯 Azure DevOps Backlog Refinement Workshop")
        print("=" * 60)
        print("This workshop will create Epics and User Stories in Azure DevOps")
        print("as we refine them together.")
        print()
        
        # Check Azure DevOps connection
        if not self._check_azure_devops_connection():
            print("❌ Cannot connect to Azure DevOps. Please check your configuration.")
            return False
        
        print("✅ Connected to Azure DevOps successfully!")
        print(f"📋 Backlog URL: {self.manager.get_azure_devops_backlog_url()}")
        print()
        
        # Start the workshop flow
        self._workshop_flow()
        
        # Export session data
        self.manager.export_workshop_session()
        self.manager.print_workshop_summary()
        
        # Create saved queries for easy access
        self._create_saved_queries()
        
        return True
    
    def _check_azure_devops_connection(self) -> bool:
        """Check if we can connect to Azure DevOps"""
        try:
            # Try to get open PBIs as a connection test
            pbis = self.manager.azure_client.get_open_pbis()
            return True
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
    
    def _workshop_flow(self):
        """Main workshop flow"""
        print("Let's start by creating our first Epic...")
        
        # Create Online Shopper Experience Epic
        epic_data = self.manager.create_epic(
            "Online Shopper Experience",
            "Enable customers to efficiently browse, select, and purchase men's clothing and accessories that meet their style and fit preferences."
        )
        
        if not epic_data:
            print("❌ Failed to create Epic. Workshop cannot continue.")
            return
        
        self.current_epic = "Online Shopper Experience"
        print(f"✅ Epic created successfully! (ID: {epic_data['id']})")
        
        # Create User Stories
        self._create_user_stories()
        
        # Create Checkout Process Epic
        print("\n" + "="*60)
        print("Now let's create the Checkout Process Epic...")
        
        checkout_epic = self.manager.create_epic(
            "Checkout Process",
            "Provide a secure, streamlined checkout experience for all customers to complete their purchases."
        )
        
        if checkout_epic:
            self.current_epic = "Checkout Process"
            self._create_checkout_stories()
        
        print("\n🎉 Workshop completed successfully!")
    
    def _create_user_stories(self):
        """Create User Stories for Online Shopper Experience"""
        stories = [
            {
                "title": "Product Browsing",
                "description": "As an online shopper, I want to browse men's clothing categories and products so that I can find items that match my style and needs.",
                "acceptance_criteria": "Given I am on the men's category page, when I navigate through clothing subcategories, then I can filter and sort products by various criteria.",
                "tasks": [
                    "View men's category landing page",
                    "Navigate through clothing subcategories (shirts, pants, accessories)",
                    "Filter products by size, color, price range",
                    "Sort products by price, popularity, newest",
                    "View product grid/list layout options",
                    "Search for specific products by name or keywords"
                ]
            },
            {
                "title": "Product Details & Selection",
                "description": "As an online shopper, I want to view detailed product information and images so that I can make informed purchasing decisions.",
                "acceptance_criteria": "Given I am viewing a product, when I examine the details, then I can see all relevant information including images, descriptions, sizes, and reviews.",
                "tasks": [
                    "View high-quality product images from multiple angles",
                    "Read detailed product descriptions and specifications",
                    "Check available sizes and color options",
                    "View customer reviews and ratings",
                    "See related/recommended products",
                    "Check stock availability for selected size/color"
                ]
            },
            {
                "title": "Shopping Cart Management",
                "description": "As an online shopper, I want to add, modify, and manage items in my shopping cart so that I can review my selections before purchase.",
                "acceptance_criteria": "Given I have items in my cart, when I modify quantities or remove items, then the cart updates correctly and shows accurate totals.",
                "tasks": [
                    "Add products to cart with selected size/color",
                    "View cart contents and quantities",
                    "Update item quantities in cart",
                    "Remove items from cart",
                    "View cart total including taxes and shipping",
                    "Save cart for later (if logged in)"
                ]
            },
            {
                "title": "Gift Shopping Features",
                "description": "As an online shopper, I want to access gift-specific features when purchasing for others so that I can provide a personalized gifting experience.",
                "acceptance_criteria": "Given I am purchasing a gift, when I use gift features, then I can add personalization, gift wrapping, and special delivery options.",
                "tasks": [
                    "View gift-friendly product categories and collections",
                    "Access size guides and fit information for men's clothing",
                    "Browse curated gift sets and bundles",
                    "Filter products by occasion (birthday, holiday, casual)",
                    "View gift wrapping and personalization options",
                    "Add personalized gift messages during checkout",
                    "Select gift delivery timing (immediate vs. scheduled)",
                    "Choose gift receipt options"
                ]
            }
        ]
        
        for story in stories:
            print(f"\n📋 Creating User Story: {story['title']}")
            
            story_data = self.manager.create_user_story(
                epic_name=self.current_epic,
                story_title=story['title'],
                story_description=story['description'],
                acceptance_criteria=story['acceptance_criteria'],
                tasks=story['tasks']
            )
            
            if story_data:
                # Update status to Ready/Approved
                self.manager.update_story_status(
                    self.current_epic,
                    story['title'],
                    "Active"
                )
                print(f"✅ User Story '{story['title']}' created and approved!")
            else:
                print(f"❌ Failed to create User Story: {story['title']}")
    
    def _create_checkout_stories(self):
        """Create User Stories for Checkout Process"""
        stories = [
            {
                "title": "Checkout Process",
                "description": "As an online shopper, I want to complete my purchase securely so that I can receive my selected items.",
                "acceptance_criteria": "Given I have items in my cart, when I proceed through checkout, then I can complete payment securely and receive confirmation.",
                "tasks": [
                    "Enter shipping address information",
                    "Select shipping method and delivery options",
                    "Enter payment information securely",
                    "Review order summary before confirmation",
                    "Receive order confirmation and tracking information",
                    "Save payment methods for future purchases (optional)"
                ]
            }
        ]
        
        for story in stories:
            print(f"\n📋 Creating User Story: {story['title']}")
            
            story_data = self.manager.create_user_story(
                epic_name=self.current_epic,
                story_title=story['title'],
                story_description=story['description'],
                acceptance_criteria=story['acceptance_criteria'],
                tasks=story['tasks']
            )
            
            if story_data:
                # Update status to Ready/Approved
                self.manager.update_story_status(
                    self.current_epic,
                    story['title'],
                    "Active"
                )
                print(f"✅ User Story '{story['title']}' created and approved!")
            else:
                print(f"❌ Failed to create User Story: {story['title']}")

    def _create_saved_queries(self):
        """Create saved queries for the workshop-created items"""
        print("\n" + "="*60)
        print("📋 Creating Saved Queries for Easy Access...")
        
        session_id = self.manager.workshop_session['session_id']
        
        # Create the main workshop items query
        print("\n🔍 Creating 'Workshop Created Items' query...")
        items_query = self.manager.create_workshop_query(session_id)
        
        if items_query:
            print(f"   ✅ Query created successfully!")
            print(f"   📋 Query Name: {items_query['name']}")
            print(f"   🔗 Query URL: {items_query.get('_links', {}).get('html', {}).get('href', '')}")
        else:
            print(f"   ❌ Failed to create items query")
        
        # Create the hierarchical query
        print("\n🔍 Creating 'Workshop Hierarchy' query...")
        hierarchy_query = self.manager.create_hierarchical_query(session_id)
        
        if hierarchy_query:
            print(f"   ✅ Query created successfully!")
            print(f"   📋 Query Name: {hierarchy_query['name']}")
            print(f"   🔗 Query URL: {hierarchy_query.get('_links', {}).get('html', {}).get('href', '')}")
        else:
            print(f"   ❌ Failed to create hierarchy query")
        
        print("\n💡 You can now use these saved queries in Azure DevOps to:")
        print("   • View all items created during this workshop")
        print("   • Track progress on workshop items")
        print("   • Share the results with your team")
        print("   • Access the items anytime from the Queries section")

def main():
    """Main entry point"""
    print("Starting Interactive Backlog Refinement Workshop...")
    
    # Validate configuration
    if not Config.AZURE_DEVOPS_ORG_URL or not Config.AZURE_DEVOPS_PAT:
        print("❌ Error: Azure DevOps configuration missing.")
        print("Please set AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT environment variables.")
        sys.exit(1)
    
    # Start the workshop
    workshop = InteractiveWorkshop()
    success = workshop.start_workshop()
    
    if not success:
        sys.exit(1)
    
    print("\n🎯 Workshop completed! Check your Azure DevOps backlog to see the created items.")

if __name__ == "__main__":
    main()
