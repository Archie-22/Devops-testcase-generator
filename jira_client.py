import requests
import json
from typing import List, Dict, Optional
from config import Config
from error_handler import handle_network_request, handle_file_operations, log_error, safe_execute

class JiraClient:
    def __init__(self):
        self.base_url = Config.JIRA_BASE_URL
        self.username = Config.JIRA_USERNAME
        self.api_token = Config.JIRA_API_TOKEN
        self.project_key = Config.JIRA_PROJECT_KEY
        self.headers = {
            'Authorization': f'Basic {self._encode_credentials()}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def _encode_credentials(self) -> str:
        """Encode username and API token for Basic Authentication"""
        import base64
        credentials = f"{self.username}:{self.api_token}"
        return base64.b64encode(credentials.encode()).decode()
    
    def test_connection(self) -> bool:
        """Test connection to Jira instance"""
        url = f"{self.base_url}/rest/api/3/myself"
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers))
            response.raise_for_status()
            
            user_info = response.json()
            print(f"✅ Successfully connected to Jira as: {user_info.get('displayName', 'Unknown')}")
            print(f"   Account ID: {user_info.get('accountId', 'Unknown')}")
            print(f"   Email: {user_info.get('emailAddress', 'Unknown')}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to connect to Jira: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"   Response: {e.response.text}")
            return False
    
    def get_project_info(self) -> Optional[Dict]:
        """Get information about the configured project"""
        url = f"{self.base_url}/rest/api/3/project/{self.project_key}"
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers))
            response.raise_for_status()
            
            project_info = response.json()
            print(f"✅ Project found: {project_info.get('name', 'Unknown')}")
            print(f"   Key: {project_info.get('key', 'Unknown')}")
            print(f"   Project Type: {project_info.get('projectTypeKey', 'Unknown')}")
            return project_info
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to get project info: {e}")
            return None
    
    def get_issue_types(self) -> List[Dict]:
        """Get available issue types for the project"""
        url = f"{self.base_url}/rest/api/3/project/{self.project_key}"
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers))
            response.raise_for_status()
            
            project_info = response.json()
            issue_types = project_info.get('issueTypes', [])
            
            print(f"Available issue types for project {self.project_key}:")
            for issue_type in issue_types:
                print(f"  - {issue_type.get('name', 'Unknown')} (ID: {issue_type.get('id', 'Unknown')})")
            
            return issue_types
        except requests.exceptions.RequestException as e:
            print(f"Error getting issue types: {e}")
            return []
    
    def get_stories_in_sprint(self, sprint_id: Optional[str] = None) -> List[Dict]:
        """Get all user stories in the current sprint or specified sprint"""
        # JQL query to get user stories
        jql = f"project = {self.project_key} AND issuetype = Story"
        
        if sprint_id:
            jql += f" AND Sprint = {sprint_id}"
        else:
            # Get current sprint stories
            jql += " AND Sprint in openSprints()"
        
        url = f"{self.base_url}/rest/api/3/search"
        params = {
            'jql': jql,
            'fields': 'id,key,summary,description,status,assignee,created,issuetype,priority',
            'maxResults': 100
        }
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers, params=params))
            response.raise_for_status()
            
            search_results = response.json()
            stories = []
            
            for issue in search_results.get('issues', []):
                story_data = {
                    'id': issue['id'],
                    'key': issue['key'],
                    'title': issue['fields'].get('summary', ''),
                    'description': issue['fields'].get('description', ''),
                    'status': issue['fields'].get('status', {}).get('name', ''),
                    'assignee': issue['fields'].get('assignee', {}).get('displayName', ''),
                    'created_date': issue['fields'].get('created', ''),
                    'priority': issue['fields'].get('priority', {}).get('name', ''),
                    'url': f"{self.base_url}/browse/{issue['key']}"
                }
                stories.append(story_data)
            
            print(f"Found {len(stories)} user stories")
            return stories
        except requests.exceptions.RequestException as e:
            print(f"Error getting user stories: {e}")
            return []
    
    def get_all_stories(self) -> List[Dict]:
        """Get all user stories in the project"""
        jql = f"project = {self.project_key} AND issuetype = Story"
        
        url = f"{self.base_url}/rest/api/3/search"
        params = {
            'jql': jql,
            'fields': 'id,key,summary,description,status,assignee,created,issuetype,priority',
            'maxResults': 1000
        }
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers, params=params))
            response.raise_for_status()
            
            search_results = response.json()
            stories = []
            
            for issue in search_results.get('issues', []):
                story_data = {
                    'id': issue['id'],
                    'key': issue['key'],
                    'title': issue['fields'].get('summary', ''),
                    'description': issue['fields'].get('description', ''),
                    'status': issue['fields'].get('status', {}).get('name', ''),
                    'assignee': issue['fields'].get('assignee', {}).get('displayName', ''),
                    'created_date': issue['fields'].get('created', ''),
                    'priority': issue['fields'].get('priority', {}).get('name', ''),
                    'url': f"{self.base_url}/browse/{issue['key']}"
                }
                stories.append(story_data)
            
            print(f"Found {len(stories)} user stories in project")
            return stories
        except requests.exceptions.RequestException as e:
            print(f"Error getting all user stories: {e}")
            return []
    
    def create_test_case(self, test_case_data: Dict, story_key: str) -> Optional[Dict]:
        """Create a test case in Jira"""
        url = f"{self.base_url}/rest/api/3/issue"
        
        # Clean and validate test case data
        title = test_case_data.get('title', '').strip()
        description = test_case_data.get('description', '').strip()
        steps = test_case_data.get('steps', [])
        expected_results = test_case_data.get('expected_results', [])
        priority = test_case_data.get('priority', 'Medium')
        
        # Validate required fields
        if not title:
            print("Error: Test case title is required")
            return None
        
        if not steps or not expected_results:
            print("Error: Test case must have steps and expected results")
            return None
        
        # Format description with test steps
        formatted_description = self._format_test_description(description, steps, expected_results)
        
        # Prepare issue data
        issue_data = {
            "fields": {
                "project": {
                    "key": self.project_key
                },
                "summary": title[:255],  # Limit title length
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": formatted_description
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {
                    "name": "Test Case"  # This might need to be adjusted based on your Jira setup
                },
                "priority": {
                    "name": priority
                }
            }
        }
        
        try:
            response = handle_network_request(lambda: requests.post(url, headers=self.headers, json=issue_data))
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            test_case = response.json()
            
            # Link the test case to the user story
            self._link_test_case_to_story(test_case['key'], story_key)
            
            print(f"✅ Successfully created test case: {test_case['key']}")
            return test_case
        except requests.exceptions.RequestException as e:
            print(f"Error creating test case: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None
    
    def _format_test_description(self, description: str, steps: List[str], expected_results: List[str]) -> str:
        """Format test description with steps and expected results"""
        formatted_text = description + "\n\n" if description else ""
        formatted_text += "**Test Steps:**\n"
        
        for i, (step, expected) in enumerate(zip(steps, expected_results), 1):
            formatted_text += f"{i}. {step}\n"
            formatted_text += f"   Expected: {expected}\n\n"
        
        return formatted_text
    
    def _link_test_case_to_story(self, test_case_key: str, story_key: str):
        """Link a test case to a user story using Jira's link API"""
        url = f"{self.base_url}/rest/api/3/issueLink"
        
        link_data = {
            "type": {
                "name": "Tests"  # This might need to be adjusted based on your Jira setup
            },
            "inwardIssue": {
                "key": test_case_key
            },
            "outwardIssue": {
                "key": story_key
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=link_data)
            response.raise_for_status()
            print(f"Successfully linked test case {test_case_key} to story {story_key}")
        except requests.exceptions.RequestException as e:
            print(f"Error linking test case to story: {e}")
    
    def create_epic(self, title: str, description: str = "") -> Optional[Dict]:
        """Create a new Epic in Jira"""
        url = f"{self.base_url}/rest/api/3/issue"
        
        issue_data = {
            "fields": {
                "project": {
                    "key": self.project_key
                },
                "summary": title,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": description
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {
                    "name": "Epic"
                }
            }
        }
        
        try:
            response = handle_network_request(lambda: requests.post(url, headers=self.headers, json=issue_data))
            response.raise_for_status()
            
            epic = response.json()
            print(f"✅ Successfully created Epic: {epic['key']}")
            return epic
        except requests.exceptions.RequestException as e:
            print(f"Error creating Epic: {e}")
            return None
    
    def create_user_story(self, title: str, description: str = "", epic_key: str = None) -> Optional[Dict]:
        """Create a new User Story in Jira"""
        url = f"{self.base_url}/rest/api/3/issue"
        
        issue_data = {
            "fields": {
                "project": {
                    "key": self.project_key
                },
                "summary": title,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": description
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {
                    "name": "Story"
                }
            }
        }
        
        # Add epic link if provided
        if epic_key:
            issue_data["fields"]["parent"] = {
                "key": epic_key
            }
        
        try:
            response = handle_network_request(lambda: requests.post(url, headers=self.headers, json=issue_data))
            response.raise_for_status()
            
            story = response.json()
            print(f"✅ Successfully created User Story: {story['key']}")
            return story
        except requests.exceptions.RequestException as e:
            print(f"Error creating User Story: {e}")
            return None
    
    def create_task(self, title: str, description: str = "", story_key: str = None) -> Optional[Dict]:
        """Create a new Task in Jira"""
        url = f"{self.base_url}/rest/api/3/issue"
        
        issue_data = {
            "fields": {
                "project": {
                    "key": self.project_key
                },
                "summary": title,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": description
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {
                    "name": "Task"
                }
            }
        }
        
        # Add parent story if provided
        if story_key:
            issue_data["fields"]["parent"] = {
                "key": story_key
            }
        
        try:
            response = handle_network_request(lambda: requests.post(url, headers=self.headers, json=issue_data))
            response.raise_for_status()
            
            task = response.json()
            print(f"✅ Successfully created Task: {task['key']}")
            return task
        except requests.exceptions.RequestException as e:
            print(f"Error creating Task: {e}")
            return None
    
    def get_issue_details(self, issue_key: str) -> Optional[Dict]:
        """Get detailed information about a specific issue"""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers))
            response.raise_for_status()
            
            issue = response.json()
            
            # Extract relevant fields
            issue_data = {
                'id': issue['id'],
                'key': issue['key'],
                'title': issue['fields'].get('summary', ''),
                'description': issue['fields'].get('description', ''),
                'status': issue['fields'].get('status', {}).get('name', ''),
                'assignee': issue['fields'].get('assignee', {}).get('displayName', ''),
                'created_date': issue['fields'].get('created', ''),
                'issue_type': issue['fields'].get('issuetype', {}).get('name', ''),
                'priority': issue['fields'].get('priority', {}).get('name', ''),
                'url': f"{self.base_url}/browse/{issue['key']}"
            }
            
            return issue_data
        except requests.exceptions.RequestException as e:
            print(f"Error getting issue {issue_key}: {e}")
            return None
    
    def check_issue_exists(self, title: str, issue_type: str) -> Optional[Dict]:
        """Check if an issue with the given title and type already exists"""
        jql = f'project = {self.project_key} AND summary ~ "{title}" AND issuetype = "{issue_type}"'
        
        url = f"{self.base_url}/rest/api/3/search"
        params = {
            'jql': jql,
            'fields': 'id,key,summary,status',
            'maxResults': 1
        }
        
        try:
            response = handle_network_request(lambda: requests.get(url, headers=self.headers, params=params))
            response.raise_for_status()
            
            search_results = response.json()
            issues = search_results.get('issues', [])
            
            if issues:
                issue = issues[0]
                return {
                    'id': issue['id'],
                    'key': issue['key'],
                    'title': issue['fields'].get('summary', ''),
                    'status': issue['fields'].get('status', {}).get('name', ''),
                    'url': f"{self.base_url}/browse/{issue['key']}"
                }
            
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error checking for existing issue: {e}")
            return None
    
    def update_issue_status(self, issue_key: str, new_status: str) -> bool:
        """Update the status of an issue"""
        # First, get available transitions for this issue
        transitions_url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        
        try:
            response = handle_network_request(lambda: requests.get(transitions_url, headers=self.headers))
            response.raise_for_status()
            
            transitions = response.json().get('transitions', [])
            
            # Find the transition that matches the new status
            target_transition = None
            for transition in transitions:
                if transition['to']['name'].lower() == new_status.lower():
                    target_transition = transition
                    break
            
            if not target_transition:
                print(f"Available transitions for {issue_key}:")
                for transition in transitions:
                    print(f"  - {transition['to']['name']}")
                print(f"Status '{new_status}' not found in available transitions")
                return False
            
            # Execute the transition
            transition_url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
            transition_data = {
                "transition": {
                    "id": target_transition['id']
                }
            }
            
            response = requests.post(transition_url, headers=self.headers, json=transition_data)
            response.raise_for_status()
            
            print(f"✅ Successfully updated {issue_key} status to '{new_status}'")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error updating issue status: {e}")
            return False
