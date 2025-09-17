import requests
import json
from typing import List, Dict, Optional
from config import Config

class AzureDevOpsClient:
    def __init__(self):
        self.org_url = Config.AZURE_DEVOPS_ORG_URL
        self.project = Config.AZURE_DEVOPS_PROJECT
        self.pat = Config.AZURE_DEVOPS_PAT
        self.headers = {
            'Authorization': f'Basic {self._encode_pat()}',
            'Content-Type': 'application/json'
        }
    
    def _encode_pat(self) -> str:
        """Encode PAT for Basic Authentication"""
        import base64
        credentials = f":{self.pat}"
        return base64.b64encode(credentials.encode()).decode()
    
    def get_current_iteration(self) -> Optional[Dict]:
        """Get the current iteration/iteration path"""
        url = f"{self.org_url}/{self.project}/_apis/work/teamsettings/iterations?api-version=7.0"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            iterations = response.json()['value']
            # Get the current iteration (you might need to adjust this logic based on your setup)
            current_iteration = None
            for iteration in iterations:
                if iteration.get('attributes', {}).get('timeFrame') == 'current':
                    current_iteration = iteration
                    break
            
            return current_iteration
        except requests.exceptions.RequestException as e:
            print(f"Error getting current iteration: {e}")
            return None
    
    def get_pbis_in_iteration(self, iteration_path: str) -> List[Dict]:
        """Get all PBIs in the specified iteration"""
        url = f"{self.org_url}/{self.project}/_apis/wit/wiql?api-version=7.0"
        
        # WIQL query to get PBIs in the current iteration
        query = {
            "query": f"""
                SELECT [System.Id], [System.Title], [System.Description], [Microsoft.VSTS.Common.AcceptanceCriteria]
                FROM WorkItems
                WHERE [System.TeamProject] = '{self.project}'
                AND [System.IterationPath] = '{iteration_path}'
                AND [System.WorkItemType] = 'Product Backlog Item'
                ORDER BY [System.Id]
            """
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=query)
            response.raise_for_status()
            
            work_items = response.json()['workItems']
            pbis = []
            
            for work_item in work_items:
                pbi_details = self.get_work_item_details(work_item['id'])
                if pbi_details:
                    pbis.append(pbi_details)
            
            return pbis
        except requests.exceptions.RequestException as e:
            print(f"Error getting PBIs: {e}")
            return []
    
    def get_work_items_batch(self, work_item_ids: List[int]) -> List[Dict]:
        """Get details for multiple work items in a single API call"""
        if not work_item_ids:
            return []
        
        # Azure DevOps supports batch retrieval
        ids_str = ','.join(map(str, work_item_ids))
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems?ids={ids_str}&api-version=7.0"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            work_items = response.json().get('value', [])
            pbis = []
            
            for work_item in work_items:
                pbi_data = {
                    'id': work_item['id'],
                    'title': work_item['fields'].get('System.Title', ''),
                    'description': work_item['fields'].get('System.Description', ''),
                    'acceptance_criteria': work_item['fields'].get('Microsoft.VSTS.Common.AcceptanceCriteria', ''),
                    'state': work_item['fields'].get('System.State', ''),
                    'assigned_to': work_item['fields'].get('System.AssignedTo', {}).get('displayName', ''),
                    'created_date': work_item['fields'].get('System.CreatedDate', ''),
                    'url': work_item['_links']['html']['href']
                }
                pbis.append(pbi_data)
            
            return pbis
        except requests.exceptions.RequestException as e:
            print(f"Error getting work items batch: {e}")
            return []

    def get_work_item_details(self, work_item_id: int) -> Optional[Dict]:
        """Get detailed information about a specific work item"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{work_item_id}?api-version=7.0"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            work_item = response.json()
            
            # Extract relevant fields
            pbi_data = {
                'id': work_item['id'],
                'title': work_item['fields'].get('System.Title', ''),
                'description': work_item['fields'].get('System.Description', ''),
                'acceptance_criteria': work_item['fields'].get('Microsoft.VSTS.Common.AcceptanceCriteria', ''),
                'state': work_item['fields'].get('System.State', ''),
                'assigned_to': work_item['fields'].get('System.AssignedTo', {}).get('displayName', ''),
                'created_date': work_item['fields'].get('System.CreatedDate', ''),
                'url': work_item['_links']['html']['href']
            }
            
            return pbi_data
        except requests.exceptions.RequestException as e:
            print(f"Error getting work item {work_item_id}: {e}")
            return None
    
    def create_test_case(self, test_case_data: Dict, pbi_id: int) -> Optional[Dict]:
        """Create a test case in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/$Test%20Case?api-version=7.0"
        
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
        
        # Prepare test case data with better error handling
        test_case_body = [
            {
                "op": "add",
                "path": "/fields/System.Title",
                "value": title[:255]  # Limit title length
            }
        ]
        
        # Add description if provided
        if description:
            test_case_body.append({
                "op": "add",
                "path": "/fields/System.Description",
                "value": description
            })
        
        # Add test steps using the correct field name and format
        try:
            formatted_steps = self._format_test_steps(steps, expected_results)
            
            # Use the correct field name for test steps according to Azure DevOps API
            test_case_body.append({
                "op": "add",
                "path": "/fields/Microsoft.VSTS.TCM.Steps",
                "value": formatted_steps
            })
            
            print(f"Debug: Adding test steps with length: {len(formatted_steps)}")
            print(f"Debug: Steps preview: {formatted_steps[:200]}...")
            
        except Exception as e:
            print(f"Error formatting test steps: {e}")
            return None
        
        # Add priority
        test_case_body.append({
            "op": "add",
            "path": "/fields/Microsoft.VSTS.Common.Priority",
            "value": self._map_priority(priority)
        })
        
        # Use correct content type for work item creation
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            response = requests.post(url, headers=headers, json=test_case_body)
            
            if response.status_code == 400:
                # Try to get more detailed error information
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            test_case = response.json()
            
            # Link the test case to the PBI
            self._link_test_case_to_pbi(test_case['id'], pbi_id)
            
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
    
    def _format_test_steps(self, steps: List[str], expected_results: List[str]) -> str:
        """Format test steps for Azure DevOps using the correct format"""
        try:
            # According to Azure DevOps API documentation, test steps should be in XML format
            # with specific structure for steps and expected results
            formatted_steps = "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<steps id=\"0\" last=\"0\">\n"
            
            for i, (step, expected) in enumerate(zip(steps, expected_results), 1):
                # Clean and validate step data
                step_text = str(step).strip() if step else ""
                expected_text = str(expected).strip() if expected else ""
                
                if not step_text:
                    print(f"Warning: Empty step {i}, skipping")
                    continue
                
                # Escape XML characters
                step_text = step_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")
                expected_text = expected_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")
                
                # Format according to Azure DevOps test step XML structure
                formatted_steps += f"  <step id=\"{i}\" type=\"ActionStep\">\n"
                formatted_steps += f"    <parameterizedString isformatted=\"true\">{step_text}</parameterizedString>\n"
                formatted_steps += f"    <parameterizedString isformatted=\"true\">{expected_text}</parameterizedString>\n"
                formatted_steps += f"  </step>\n"
            
            formatted_steps += "</steps>"
            
            if not formatted_steps or formatted_steps == "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<steps id=\"0\" last=\"0\">\n</steps>":
                raise ValueError("No valid steps found")
            
            return formatted_steps
        except Exception as e:
            print(f"Error in _format_test_steps: {e}")
            raise
    
    def _map_priority(self, priority: str) -> int:
        """Map priority string to Azure DevOps priority number"""
        priority_map = {
            'High': 1,
            'Medium': 2,
            'Low': 3
        }
        return priority_map.get(priority, 2)
    
    def _link_test_case_to_pbi(self, test_case_id: int, pbi_id: int):
        """Link a test case to a PBI"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{test_case_id}?api-version=7.0"
        
        link_body = [
            {
                "op": "add",
                "path": "/relations/-",
                "value": {
                    "rel": "Microsoft.VSTS.Common.TestedBy-Reverse",
                    "url": f"{self.org_url}/{self.project}/_apis/wit/workItems/{pbi_id}",
                    "attributes": {
                        "comment": "Linked test case"
                    }
                }
            }
        ]
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            response = requests.patch(url, headers=headers, json=link_body)
            response.raise_for_status()
            print(f"Successfully linked test case {test_case_id} to PBI {pbi_id}")
        except requests.exceptions.RequestException as e:
            print(f"Error linking test case to PBI: {e}")
    
    def get_open_pbis(self) -> List[Dict]:
        """Get all open PBIs in the project"""
        url = f"{self.org_url}/{self.project}/_apis/wit/wiql?api-version=7.0"
        
        # WIQL query to get all work items (let's see what types exist)
        query = {
            "query": f"""
                SELECT [System.Id], [System.Title], [System.Description], [Microsoft.VSTS.Common.AcceptanceCriteria], [System.State], [System.AssignedTo], [System.CreatedDate], [System.WorkItemType]
                FROM WorkItems
                WHERE [System.TeamProject] = '{self.project}'
                ORDER BY [System.Id]
            """
        }
        
        try:
            print(f"Debug: Making request to {url}")
            response = requests.post(url, headers=self.headers, json=query)
            print(f"Debug: Response status: {response.status_code}")
            
            if response.status_code != 200:
                print(f"Debug: Response text: {response.text}")
            
            response.raise_for_status()
            
            response_data = response.json()
            work_items = response_data.get('workItems', [])
            print(f"Debug: Found {len(work_items)} work items in query")
            
            # Instead of fetching details for all items, just return basic info
            # This prevents the hanging issue when there are many work items
            pbis = []
            for work_item in work_items:
                pbi_data = {
                    'id': work_item['id'],
                    'title': 'Work Item',  # We don't have the title from WIQL
                    'description': '',
                    'acceptance_criteria': '',
                    'state': 'Unknown',
                    'assigned_to': '',
                    'created_date': '',
                    'url': f"{self.org_url}/{self.project}/_workitems/edit/{work_item['id']}"
                }
                pbis.append(pbi_data)
            
            print(f"Debug: Successfully retrieved {len(pbis)} work items")
            return pbis
        except requests.exceptions.RequestException as e:
            print(f"Error getting open PBIs: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Error response: {e.response.text}")
            return []

    def update_pbi(self, pbi_id: int, title: str = None, description: str = None, acceptance_criteria: str = None) -> Optional[Dict]:
        """Update an existing PBI in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{pbi_id}?api-version=7.0"
        
        # Prepare the update data
        update_body = []
        
        if title:
            update_body.append({
                "op": "replace",
                "path": "/fields/System.Title",
                "value": title
            })
        
        if description:
            update_body.append({
                "op": "replace",
                "path": "/fields/System.Description",
                "value": description
            })
        
        if acceptance_criteria:
            update_body.append({
                "op": "replace",
                "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria",
                "value": acceptance_criteria
            })
        
        if not update_body:
            print("No fields to update")
            return None
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Updating PBI #{pbi_id}")
            
            response = requests.patch(url, headers=headers, json=update_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            updated_pbi = response.json()
            print(f"✅ Successfully updated PBI #{pbi_id}")
            
            return updated_pbi
        except requests.exceptions.RequestException as e:
            print(f"Error updating PBI: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def create_pbi(self, title: str, description: str = "", acceptance_criteria: str = "") -> Optional[Dict]:
        """Create a new PBI in Azure DevOps"""
        # First, let's find out what work item type to use by checking existing PBIs
        existing_pbis = self.get_open_pbis()
        work_item_type = "User Story"  # Default
        
        if existing_pbis:
            # Get the work item type from the first existing PBI
            first_pbi_id = existing_pbis[0]['id']
            pbi_details = self.get_work_item_details(first_pbi_id)
            if pbi_details:
                # We need to get the work item type from the raw work item data
                url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{first_pbi_id}?api-version=7.0"
                try:
                    response = requests.get(url, headers=self.headers)
                    response.raise_for_status()
                    work_item_data = response.json()
                    work_item_type = work_item_data['fields'].get('System.WorkItemType', 'User Story')
                except:
                    work_item_type = "User Story"
        
        # Create the new PBI
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/${work_item_type}?api-version=7.0"
        
        # Prepare the work item data
        work_item_body = [
            {
                "op": "add",
                "path": "/fields/System.Title",
                "value": title
            }
        ]
        
        if description:
            work_item_body.append({
                "op": "add",
                "path": "/fields/System.Description",
                "value": description
            })
        
        if acceptance_criteria:
            work_item_body.append({
                "op": "add",
                "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria",
                "value": acceptance_criteria
            })
        
        # Set state to New
        work_item_body.append({
            "op": "add",
            "path": "/fields/System.State",
            "value": "New"
        })
        
        # Use correct content type for work item creation
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Creating PBI with title: {title}")
            print(f"Using work item type: {work_item_type}")
            
            response = requests.post(url, headers=headers, json=work_item_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            created_pbi = response.json()
            print(f"✅ Successfully created PBI #{created_pbi['id']}: {title}")
            
            return created_pbi
        except requests.exceptions.RequestException as e:
            print(f"Error creating PBI: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def get_test_cases_for_pbi(self, pbi_id: int) -> List[Dict]:
        """Get all test cases linked to a specific PBI"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{pbi_id}?$expand=relations&api-version=7.0"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            work_item = response.json()
            test_cases = []
            
            if 'relations' in work_item:
                for relation in work_item['relations']:
                    if relation['rel'] == 'Microsoft.VSTS.Common.TestedBy-Reverse':
                        # Extract test case ID from URL
                        test_case_id = relation['url'].split('/')[-1]
                        test_case_details = self.get_work_item_details(int(test_case_id))
                        if test_case_details:
                            test_cases.append(test_case_details)
            
            return test_cases
        except requests.exceptions.RequestException as e:
            print(f"Error getting test cases for PBI {pbi_id}: {e}")
            return []

    def update_pbi_state(self, pbi_id: int, new_state: str) -> Optional[Dict]:
        """Update the state of a PBI in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{pbi_id}?api-version=7.0"
        
        # Prepare the update data
        update_body = [
            {
                "op": "replace",
                "path": "/fields/System.State",
                "value": new_state
            }
        ]
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Updating PBI #{pbi_id} state to '{new_state}'")
            
            response = requests.patch(url, headers=headers, json=update_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            updated_pbi = response.json()
            print(f"✅ Successfully updated PBI #{pbi_id} state to '{new_state}'")
            
            return updated_pbi
        except requests.exceptions.RequestException as e:
            print(f"Error updating PBI state: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def create_epic(self, title: str, description: str = "") -> Optional[Dict]:
        """Create a new Epic in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/$Epic?api-version=7.0"
        
        # Prepare the work item data
        work_item_body = [
            {
                "op": "add",
                "path": "/fields/System.Title",
                "value": title
            }
        ]
        
        if description:
            work_item_body.append({
                "op": "add",
                "path": "/fields/System.Description",
                "value": description
            })
        
        # Set state to New
        work_item_body.append({
            "op": "add",
            "path": "/fields/System.State",
            "value": "New"
        })
        
        # Use correct content type for work item creation
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Creating Epic with title: {title}")
            
            response = requests.post(url, headers=headers, json=work_item_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            created_epic = response.json()
            print(f"✅ Successfully created Epic #{created_epic['id']}: {title}")
            
            return created_epic
        except requests.exceptions.RequestException as e:
            print(f"Error creating Epic: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def create_user_story(self, title: str, description: str = "", acceptance_criteria: str = "", epic_id: int = None) -> Optional[Dict]:
        """Create a new User Story in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/$User%20Story?api-version=7.0"
        
        # Prepare the work item data
        work_item_body = [
            {
                "op": "add",
                "path": "/fields/System.Title",
                "value": title
            }
        ]
        
        if description:
            work_item_body.append({
                "op": "add",
                "path": "/fields/System.Description",
                "value": description
            })
        
        if acceptance_criteria:
            work_item_body.append({
                "op": "add",
                "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria",
                "value": acceptance_criteria
            })
        
        # Set state to New
        work_item_body.append({
            "op": "add",
            "path": "/fields/System.State",
            "value": "New"
        })
        
        # Use correct content type for work item creation
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Creating User Story with title: {title}")
            
            response = requests.post(url, headers=headers, json=work_item_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            created_story = response.json()
            print(f"✅ Successfully created User Story #{created_story['id']}: {title}")
            
            # Link to Epic if provided
            if epic_id:
                self._link_story_to_epic(created_story['id'], epic_id)
            
            return created_story
        except requests.exceptions.RequestException as e:
            print(f"Error creating User Story: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def create_task(self, title: str, description: str = "", story_id: int = None) -> Optional[Dict]:
        """Create a new Task in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/$Task?api-version=7.0"
        
        # Prepare the work item data
        work_item_body = [
            {
                "op": "add",
                "path": "/fields/System.Title",
                "value": title
            }
        ]
        
        if description:
            work_item_body.append({
                "op": "add",
                "path": "/fields/System.Description",
                "value": description
            })
        
        # Set state to New
        work_item_body.append({
            "op": "add",
            "path": "/fields/System.State",
            "value": "New"
        })
        
        # Use correct content type for work item creation
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Creating Task with title: {title}")
            
            response = requests.post(url, headers=headers, json=work_item_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            created_task = response.json()
            print(f"✅ Successfully created Task #{created_task['id']}: {title}")
            
            # Link to User Story if provided
            if story_id:
                self._link_task_to_story(created_task['id'], story_id)
            
            return created_task
        except requests.exceptions.RequestException as e:
            print(f"Error creating Task: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def _link_story_to_epic(self, story_id: int, epic_id: int):
        """Link a User Story to an Epic"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{story_id}?api-version=7.0"
        
        link_body = [
            {
                "op": "add",
                "path": "/relations/-",
                "value": {
                    "rel": "System.LinkTypes.Hierarchy-Reverse",
                    "url": f"{self.org_url}/{self.project}/_apis/wit/workItems/{epic_id}",
                    "attributes": {
                        "comment": "Linked to Epic"
                    }
                }
            }
        ]
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            response = requests.patch(url, headers=headers, json=link_body)
            response.raise_for_status()
            print(f"Successfully linked User Story {story_id} to Epic {epic_id}")
        except requests.exceptions.RequestException as e:
            print(f"Error linking User Story to Epic: {e}")

    def _link_task_to_story(self, task_id: int, story_id: int):
        """Link a Task to a User Story"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{task_id}?api-version=7.0"
        
        link_body = [
            {
                "op": "add",
                "path": "/relations/-",
                "value": {
                    "rel": "System.LinkTypes.Hierarchy-Reverse",
                    "url": f"{self.org_url}/{self.project}/_apis/wit/workItems/{story_id}",
                    "attributes": {
                        "comment": "Linked to User Story"
                    }
                }
            }
        ]
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            response = requests.patch(url, headers=headers, json=link_body)
            response.raise_for_status()
            print(f"Successfully linked Task {task_id} to User Story {story_id}")
        except requests.exceptions.RequestException as e:
            print(f"Error linking Task to User Story: {e}")

    def update_work_item_state(self, work_item_id: int, new_state: str) -> bool:
        """Update the state of any work item in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/workItems/{work_item_id}?api-version=7.0"
        
        # Prepare the update data
        update_body = [
            {
                "op": "replace",
                "path": "/fields/System.State",
                "value": new_state
            }
        ]
        
        # Use correct content type for work item updates
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json-patch+json'
        
        try:
            print(f"Updating work item #{work_item_id} state to '{new_state}'")
            
            response = requests.patch(url, headers=headers, json=update_body)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return False
            
            response.raise_for_status()
            
            print(f"✅ Successfully updated work item #{work_item_id} state to '{new_state}'")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error updating work item state: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return False

    def create_saved_query(self, query_name: str, query_description: str, wiql_query: str) -> Optional[Dict]:
        """Create a saved query in Azure DevOps"""
        url = f"{self.org_url}/{self.project}/_apis/wit/queries?api-version=7.0"
        
        # Prepare the query data
        query_data = {
            "name": query_name,
            "description": query_description,
            "wiql": wiql_query,
            "isPublic": True
        }
        
        try:
            print(f"Creating saved query: {query_name}")
            
            response = requests.post(url, headers=self.headers, json=query_data)
            
            if response.status_code == 400:
                error_details = response.json()
                print(f"Bad Request Error Details: {json.dumps(error_details, indent=2)}")
                return None
            
            response.raise_for_status()
            
            created_query = response.json()
            print(f"✅ Successfully created saved query: {query_name}")
            print(f"   Query ID: {created_query['id']}")
            print(f"   Query URL: {created_query.get('_links', {}).get('html', {}).get('href', '')}")
            
            return created_query
        except requests.exceptions.RequestException as e:
            print(f"Error creating saved query: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_details = e.response.json()
                    print(f"Error Details: {json.dumps(error_details, indent=2)}")
                except:
                    print(f"Response Text: {e.response.text}")
            return None

    def get_saved_queries(self) -> List[Dict]:
        """Get all saved queries in the project"""
        url = f"{self.org_url}/{self.project}/_apis/wit/queries?api-version=7.0"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            queries = response.json().get('value', [])
            return queries
        except requests.exceptions.RequestException as e:
            print(f"Error getting saved queries: {e}")
            return []

    def delete_saved_query(self, query_id: str) -> bool:
        """Delete a saved query"""
        url = f"{self.org_url}/{self.project}/_apis/wit/queries/{query_id}?api-version=7.0"
        
        try:
            print(f"Deleting saved query: {query_id}")
            
            response = requests.delete(url, headers=self.headers)
            response.raise_for_status()
            
            print(f"✅ Successfully deleted saved query: {query_id}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error deleting saved query: {e}")
            return False