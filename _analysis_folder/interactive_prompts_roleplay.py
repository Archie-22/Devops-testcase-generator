"""
Azure DevOps PBI Generator Configuration
This module contains configuration settings and prompt templates for generating
Product Backlog Items (PBIs) with acceptance criteria in Azure DevOps.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Azure DevOps Configuration
    AZURE_DEVOPS_ORG_URL = os.getenv('AZURE_DEVOPS_ORG_URL')
    AZURE_DEVOPS_PROJECT = os.getenv('AZURE_DEVOPS_PROJECT')
    AZURE_DEVOPS_PAT = os.getenv('AZURE_DEVOPS_PAT')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    
    # PBI Configuration
    PBI_TEMPLATE = {
        "title": "",
        "description": "",
        "acceptance_criteria": [],
        "priority": "Medium",
        "story_points": 0,
        "work_item_type": "Product Backlog Item"
    }
    
    # LLM Analysis Configuration
    ANALYSIS_PROMPT_TEMPLATE = """
    You are an expert Product Owner and Business Analyst. Analyze the following requirements or feature request and create a comprehensive Product Backlog Item (PBI) with detailed acceptance criteria.
    
    Feature/Requirement Title: {title}
    Feature/Requirement Description: {description}
    Additional Context: {additional_context}
    
    IMPORTANT: Create a single, well-structured PBI with comprehensive acceptance criteria that clearly define what "done" means.
    
    Create a PBI that includes:
    1. **Clear title** - Concise, user-focused title that describes the value
    2. **Detailed description** - Comprehensive explanation of the feature and its business value
    3. **Acceptance criteria** - Specific, testable conditions that must be met
    4. **Story points** - Effort estimation (1, 2, 3, 5, 8, 13, 21)
    5. **Priority** - Business priority level
    
    For the PBI, provide:
    - Title (clear, user-focused, and value-oriented)
    - Description (comprehensive explanation including user story format, business value, and technical considerations)
    - Acceptance criteria (specific, measurable, and testable conditions)
    - Story points (effort estimation using Fibonacci sequence)
    - Priority (High/Medium/Low based on business impact)
    - Work item type (Product Backlog Item)
    
    Guidelines for acceptance criteria:
    - Use "Given-When-Then" format when appropriate
    - Make criteria specific and measurable
    - Include both positive and negative scenarios
    - Cover edge cases and error conditions
    - Ensure criteria are testable by developers and QA
    - Focus on user behavior and business outcomes
    - Include data validation and error handling requirements
    - Consider integration points and dependencies
    
    Return the response in JSON format with the following structure:
    {{
        "pbi": {{
            "title": "As a [user type], I want [functionality] so that [business value]",
            "description": "Detailed description including user story, business value, technical considerations, and any relevant context",
            "acceptance_criteria": [
                "Given [context], when [action], then [expected outcome]",
                "The system should [specific behavior]",
                "Error handling: [specific error scenario and expected response]",
                ...
            ],
            "story_points": 5,
            "priority": "High|Medium|Low",
            "work_item_type": "Product Backlog Item"
        }}
    }}
    
    Remember: Create a single, comprehensive PBI with clear acceptance criteria that define exactly what needs to be delivered.
    """


# RolePlay interaction prompt  
# Act as a Senior Business Analyst facilitating a discovery workshop with me.

# Begin by walking me through the homepage navigation of https://automationexercise.com

# For each main navigation section, describe what it likely contains and its purpose.

# After each section, pause and ask me to confirm, reject, or refine the description before moving on to the next section.

# Continue this process until all primary sections have been reviewed.

# After reviewing all sections, offer to help me generate user stories and acceptance criteria for any section I choose.