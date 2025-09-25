# Implementation Guide

## 🎯 Overview

This guide provides step-by-step instructions for implementing Jira-specific features based on user requirements. The foundation is complete - this guide shows how to customize it for specific Jira setups.

## 📋 Prerequisites

- [x] Jira client implementation complete
- [x] Configuration system ready
- [x] Error handling in place
- [x] Documentation complete
- [ ] User configuration answers (from `README_JIRA.md`)

## 🚀 Implementation Steps

### Step 1: Gather User Requirements

**Action**: Review user answers to configuration questions in `README_JIRA.md`

**Key Questions to Address**:
1. **Test Case Management Approach**
   - Zephyr plugin available?
   - Custom issue types for test cases?
   - Sub-tasks approach?

2. **Jira Instance Details**
   - Cloud vs Server/Data Center
   - Available issue types
   - Custom fields
   - Project structure

3. **Authentication Method**
   - API tokens (preferred)
   - OAuth (if required)

### Step 2: Customize Jira Client

**File**: `jira_client.py`

**Customizations Needed**:

#### A. Issue Type Discovery
```python
def get_available_issue_types(self) -> List[Dict]:
    """Get available issue types and their IDs"""
    # Implementation already exists
    # May need to filter for test case types
```

#### B. Test Case Creation Method
```python
def create_test_case(self, test_case_data: Dict, story_key: str) -> Optional[Dict]:
    """Create test case based on user's preferred approach"""
    
    # Option 1: Zephyr plugin
    if self.use_zephyr:
        return self._create_zephyr_test_case(test_case_data, story_key)
    
    # Option 2: Custom issue type
    elif self.test_case_issue_type:
        return self._create_custom_test_case(test_case_data, story_key)
    
    # Option 3: Sub-task approach
    else:
        return self._create_test_case_subtask(test_case_data, story_key)
```

#### C. Custom Field Handling
```python
def _format_test_steps_for_custom_fields(self, steps: List[str], expected_results: List[str]) -> Dict:
    """Format test steps for custom fields if available"""
    # Implementation depends on user's custom field setup
```

### Step 3: Update Configuration

**File**: `config.py`

**Add Jira-specific settings**:
```python
class Config:
    # Existing Jira config...
    
    # Jira-specific customizations
    JIRA_USE_ZEPHYR = os.getenv('JIRA_USE_ZEPHYR', 'false').lower() == 'true'
    JIRA_TEST_CASE_ISSUE_TYPE = os.getenv('JIRA_TEST_CASE_ISSUE_TYPE', 'Test Case')
    JIRA_CUSTOM_FIELDS = {
        'test_steps': os.getenv('JIRA_TEST_STEPS_FIELD'),
        'expected_results': os.getenv('JIRA_EXPECTED_RESULTS_FIELD'),
        'test_type': os.getenv('JIRA_TEST_TYPE_FIELD')
    }
```

### Step 4: Create Jira-Specific Test Case Generator

**File**: `jira_test_case_generator.py`

**Implementation**:
```python
#!/usr/bin/env python3
"""
Jira Test Case Generator

Generates test cases for user stories in Jira using AI analysis.
"""

import sys
import os
from typing import List, Dict, Optional

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from jira_client import JiraClient
from config import Config
from llm_analyzer import LLMAnalyzer  # Reuse existing AI integration

class JiraTestCaseGenerator:
    def __init__(self):
        self.jira_client = JiraClient()
        self.llm_analyzer = LLMAnalyzer()
    
    def generate_test_cases_for_stories(self, dry_run: bool = False) -> List[Dict]:
        """Generate test cases for all user stories"""
        
        # Get user stories
        stories = self.jira_client.get_all_stories()
        if not stories:
            print("No user stories found")
            return []
        
        generated_test_cases = []
        
        for story in stories:
            print(f"\nProcessing story: {story['key']} - {story['title']}")
            
            # Generate test cases using AI
            test_cases = self.llm_analyzer.generate_test_cases(
                title=story['title'],
                description=story['description'],
                acceptance_criteria=""  # May need to extract from custom fields
            )
            
            for test_case in test_cases:
                if not dry_run:
                    # Create test case in Jira
                    created_test_case = self.jira_client.create_test_case(
                        test_case, story['key']
                    )
                    if created_test_case:
                        generated_test_cases.append(created_test_case)
                        print(f"✅ Created test case: {created_test_case['key']}")
                else:
                    print(f"🔍 Would create test case: {test_case['title']}")
                    generated_test_cases.append(test_case)
        
        return generated_test_cases

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate test cases for Jira user stories')
    parser.add_argument('--dry-run', action='store_true', help='Preview without creating test cases')
    args = parser.parse_args()
    
    generator = JiraTestCaseGenerator()
    test_cases = generator.generate_test_cases_for_stories(dry_run=args.dry_run)
    
    print(f"\n🎉 Generated {len(test_cases)} test cases")
    if args.dry_run:
        print("Run without --dry-run to create actual test cases")

if __name__ == "__main__":
    main()
```

### Step 5: Update Environment Configuration

**File**: `env_example.txt`

**Add Jira-specific variables**:
```env
# Jira Custom Configuration
JIRA_USE_ZEPHYR=false
JIRA_TEST_CASE_ISSUE_TYPE=Test Case
JIRA_TEST_STEPS_FIELD=
JIRA_EXPECTED_RESULTS_FIELD=
JIRA_TEST_TYPE_FIELD=
```

### Step 6: Create Jira-Specific Workshop

**File**: `jira_workshop.py`

**Implementation**: Adapt `enhanced_workshop.py` for Jira:
- Replace Azure DevOps client with Jira client
- Update issue creation methods
- Modify linking logic for Jira relationships

### Step 7: Testing Strategy

#### A. Connection Testing
```bash
python test_jira_connection.py
```

#### B. Issue Type Discovery
```python
# Add to test_jira_connection.py
def test_issue_types():
    jira_client = JiraClient()
    issue_types = jira_client.get_issue_types()
    
    # Look for test case related types
    test_case_types = [it for it in issue_types if 'test' in it['name'].lower()]
    print(f"Test case related issue types: {test_case_types}")
```

#### C. Test Case Creation Testing
```bash
python jira_test_case_generator.py --dry-run
```

### Step 8: Error Handling Customization

**Common Jira-Specific Errors**:
- Issue type not found
- Custom field not available
- Permission denied
- Invalid project key

**Implementation**:
```python
def handle_jira_error(self, error: Exception, operation: str) -> None:
    """Handle Jira-specific errors"""
    if "issuetype" in str(error).lower():
        print("❌ Issue type not found. Check available issue types.")
    elif "permission" in str(error).lower():
        print("❌ Permission denied. Check user permissions.")
    elif "project" in str(error).lower():
        print("❌ Project not found. Check project key.")
    else:
        print(f"❌ Jira error during {operation}: {error}")
```

## 🔧 Implementation Patterns

### Pattern 1: Zephyr Plugin Integration
```python
def _create_zephyr_test_case(self, test_case_data: Dict, story_key: str) -> Optional[Dict]:
    """Create test case using Zephyr plugin"""
    # Use Zephyr-specific API endpoints
    # Format test steps according to Zephyr requirements
    pass
```

### Pattern 2: Custom Issue Type
```python
def _create_custom_test_case(self, test_case_data: Dict, story_key: str) -> Optional[Dict]:
    """Create test case using custom issue type"""
    # Use standard Jira issue creation
    # Map test case data to custom fields
    pass
```

### Pattern 3: Sub-task Approach
```python
def _create_test_case_subtask(self, test_case_data: Dict, story_key: str) -> Optional[Dict]:
    """Create test case as sub-task of user story"""
    # Create sub-task linked to parent story
    # Use description field for test steps
    pass
```

## 📊 Success Metrics

- [ ] Connection test passes
- [ ] Issue types discovered correctly
- [ ] Test cases created successfully
- [ ] Linking works properly
- [ ] Error handling covers edge cases
- [ ] Dry-run mode works
- [ ] Workshop integration complete

## 🚨 Common Pitfalls

1. **Issue Type Names**: Case-sensitive and may vary by Jira instance
2. **Custom Fields**: May not be available or have different names
3. **Permissions**: User may not have create/edit permissions
4. **Project Structure**: Epic/Story hierarchy may not exist
5. **API Limits**: Jira may have rate limiting

## 🎯 Next Steps After Implementation

1. **User Testing**: Test with real user stories
2. **Performance Optimization**: Handle large numbers of stories
3. **Error Recovery**: Implement retry logic
4. **Logging**: Add comprehensive logging
5. **Documentation**: Update user documentation

## 📞 Support

- Review `HANDOVER.md` for project context
- Check `DECISION_LOG.md` for technical decisions
- See `NEXT_STEPS.md` for priorities
- Use `test_jira_connection.py` for debugging
