# Test Case Generator for Jira

A Python application that generates comprehensive test cases for user stories in Jira using AI-powered analysis. This tool helps streamline your testing process by automatically creating detailed test cases based on user story descriptions and acceptance criteria.

## Features

* **AI-Powered Test Case Generation**: Uses OpenAI to analyze user stories and create comprehensive test cases
* **Jira Integration**: Direct integration with Jira REST API for seamless workflow
* **Interactive Workshop**: Step-by-step workshop for backlog refinement and test case creation
* **Multiple Issue Types**: Support for Epics, User Stories, Tasks, and Test Cases
* **Duplicate Prevention**: Advanced duplicate checking before work item creation
* **Flexible Configuration**: Adaptable to different Jira setups and project structures

## Prerequisites

* Python 3.7+
* Jira instance with API access
* OpenAI API key
* Jira API token or OAuth credentials

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd test-case-generator-jira
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file and configure your settings:

```bash
cp env_example.txt .env
```

Edit the `.env` file with your actual values:

```env
# Jira Configuration
JIRA_BASE_URL=https://yourcompany.atlassian.net
JIRA_USERNAME=your.email@company.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=PROJ

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4
```

### 3. Test Connection

```bash
python test_jira_connection.py
```

## Configuration Questions

Before using this tool, please answer the following questions about your Jira setup:

### 1. **Test Case Management**
- [ ] Do you have the **Zephyr for Jira** plugin installed?
- [ ] Do you use a different test management plugin? (Please specify)
- [ ] If no test management plugin, would you prefer to create test cases as regular **Jira issues** with a specific issue type?
- [ ] Or would you prefer to store test cases as **sub-tasks** linked to user stories?

### 2. **Issue Types Available**
What issue types are available in your Jira project?
- [ ] Story
- [ ] Task
- [ ] Bug
- [ ] Epic
- [ ] Test Case
- [ ] Custom issue types: ________________

### 3. **Project Structure**
- [ ] Do you use **Epics** to group user stories?
- [ ] Do you use **Sprints** for iteration management?
- [ ] What's your typical hierarchy? (Epic → Story → Task → Test Case?)

### 4. **Test Case Format**
- [ ] How do you currently structure test cases in Jira?
- [ ] Do you use custom fields for test steps and expected results?
- [ ] Or do you put everything in the description field?
- [ ] Do you have specific test case templates?

### 5. **Authentication**
- [ ] Will you be using **API tokens** for authentication?
- [ ] Do you have admin access to create API tokens?
- [ ] Or do you prefer **OAuth** authentication?

### 6. **Jira Instance Type**
- [ ] **Jira Cloud** (atlassian.net)
- [ ] **Jira Server/Data Center**
- [ ] Base URL format: ________________

### 7. **Additional Requirements**
- [ ] Do you need integration with specific Jira plugins?
- [ ] Are there any custom fields that need to be populated?
- [ ] Do you have specific naming conventions for test cases?
- [ ] Any specific linking requirements between issues?

## Usage

### Basic Test Case Generation

```bash
python jira_test_case_generator.py
```

### Interactive Workshop

```bash
python enhanced_workshop.py
```

### Test Connection

```bash
python test_jira_connection.py
```

## File Structure

```
test-case-generator-jira/
├── jira_client.py              # Jira API client
├── config.py                   # Configuration settings
├── test_jira_connection.py     # Connection testing script
├── enhanced_workshop.py        # Interactive workshop
├── requirements.txt            # Python dependencies
├── env_example.txt            # Environment variables template
├── .env                       # Your environment variables (create this)
└── README_JIRA.md            # This file
```

## Jira Setup

### API Token Creation

1. Go to [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click "Create API token"
3. Give it a descriptive name
4. Copy the token and add it to your `.env` file

### Required Permissions

Your Jira user account needs the following permissions:
- **Browse Projects**: To read project information
- **Create Issues**: To create new work items
- **Edit Issues**: To update existing work items
- **Link Issues**: To create relationships between issues

## Troubleshooting

### Common Issues

1. **Authentication Errors**: Verify your API token and username
2. **Permission Errors**: Ensure your user has the required permissions
3. **Project Not Found**: Check your project key is correct
4. **Issue Type Errors**: Verify the issue types exist in your project

### Testing Individual Components

```bash
# Test Jira connection
python test_jira_connection.py

# Test with dry run (no actual creation)
python jira_test_case_generator.py --dry-run
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly with your Jira instance
5. Submit a pull request

## Support

If you encounter issues or need help configuring the tool for your specific Jira setup, please:

1. Check the troubleshooting section above
2. Verify your Jira configuration answers
3. Test the connection script
4. Create an issue with your specific configuration details

## License

This project is licensed under the MIT License.
