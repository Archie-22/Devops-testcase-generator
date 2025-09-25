# Test Case Generator & Enhanced Workshop

A comprehensive Python toolkit that automates the process of generating test cases from user stories using LLM analysis, plus an enhanced interactive workshop for backlog refinement. Originally designed for Azure DevOps, now adaptable for Jira and other issue tracking systems.

> **For Jira Integration**: See [README_JIRA.md](README_JIRA.md) for Jira-specific setup instructions and configuration questions.

## Features

### Core Test Case Generation
- **Retrieve User Stories**: Automatically fetches user stories from your issue tracking system
- **LLM Analysis**: Uses OpenAI to analyze story descriptions and acceptance criteria
- **Test Case Generation**: Creates comprehensive test cases covering happy path, edge cases, and error conditions
- **Auto-linking**: Automatically links generated test cases to their corresponding user stories
- **Validation**: Validates test cases before import to ensure quality
- **Export Options**: Export test cases to JSON or CSV format
- **Filtering**: Filter test cases by priority and type
- **Dry Run Mode**: Test the script without creating actual test cases

### Enhanced Interactive Workshop
- **Site Analysis**: Analyzes websites to identify functionality and personas
- **Interactive Backlog Refinement**: Step-by-step workshop with 13 confirmation questions
- **Epic & User Story Creation**: Creates structured work items with full user control
- **Task Breakdown**: Generates detailed tasks for each user story
- **Test Case Generation**: Creates comprehensive test cases for approved stories
- **Duplicate Prevention**: Advanced duplicate checking before work item creation
- **Real-time Approval**: Accept/Reject/Modify options at every step
- **Issue Tracking Integration**: Direct creation of work items in your configured system

### Duplicate Management
- **Comprehensive Duplicate Detection**: Checks all work item types (Epics, Stories, Tasks, Test Cases)
- **Multiple Comparison Methods**: Exact matches, fuzzy matching, and description similarity
- **Interactive Resolution**: Multiple options for handling duplicates (Skip, Merge, Replace, Proceed, Rename)
- **Pre-creation Validation**: Prevents duplicate work items before they're created
- **Batch Processing**: Efficient handling of large numbers of work items

## Prerequisites

- Python 3.7+
- Issue tracking system (Azure DevOps, Jira, etc.) with user stories
- OpenAI API key
- API access credentials for your issue tracking system

## Quick Start

### Option 1: Automated Setup (Recommended)

1. Clone this repository:
```bash
git clone https://github.com/robleekjr/azure-devops-test-case-generator.git
cd azure-devops-test-case-generator
```

2. Run the automated setup:
```bash
python setup_new_environment.py
```

3. Activate the virtual environment:
```bash
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

4. Edit the `.env` file with your actual values

5. Test the setup:
```bash
python test_new_environment.py
```

6. Run the script:
```bash
python main.py --dry-run
```

### Option 2: Manual Setup

1. Clone this repository
2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp env_example.txt .env
# Edit .env with your actual values
```

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

3. Set up environment variables by copying `env_example.txt` to `.env` and filling in your values:

```bash
cp env_example.txt .env
```

4. Edit the `.env` file with your actual values:

```env
# Azure DevOps Configuration
AZURE_DEVOPS_ORG_URL=https://dev.azure.com/your-organization
AZURE_DEVOPS_PROJECT=your-project-name
AZURE_DEVOPS_PAT=your-personal-access-token

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4
```

## Configuration

### Azure DevOps Setup

1. **Personal Access Token (PAT)**:
   - Go to Azure DevOps → User Settings → Personal Access Tokens
   - Create a new token with the following scopes:
     - Work Items (Read & Write)
     - Test Management (Read & Write)
     - Project and Team (Read)

2. **Organization URL**:
   - Format: `https://dev.azure.com/your-organization`
   - Replace `your-organization` with your actual organization name

3. **Project Name**:
   - Use the exact project name as it appears in Azure DevOps

### OpenAI Setup

1. **API Key**:
   - Sign up at [OpenAI](https://platform.openai.com/)
   - Generate an API key from your account settings
   - Add the key to your `.env` file

2. **Model Selection**:
   - Default: `gpt-4` (recommended for best results)
   - Alternative: `gpt-3.5-turbo` (faster, cheaper)

## Usage

### Enhanced Interactive Workshop (Recommended)

Run the enhanced workshop for complete backlog refinement with full interactive control:

```bash
python enhanced_workshop.py
```

This will guide you through:
1. **Site Analysis** - Identify functionality and personas
2. **Epic Creation** - Create high-level goals with approval
3. **User Story Development** - Generate stories with tasks
4. **Test Case Generation** - Create comprehensive test cases
5. **Duplicate Checking** - Prevent duplicate work items
6. **Azure DevOps Integration** - Create work items directly

### Core Test Case Generation

#### Basic Usage
Run the script to generate test cases for all PBIs in the current iteration:

```bash
python main.py
```

#### Dry Run (Preview Only)
Test the script without creating actual test cases in Azure DevOps:

```bash
python main.py --dry-run
```

#### Filter by PBI State
Generate test cases only for PBIs in specific states:

```bash
python main.py --filter-state "New"
python main.py --filter-state "Approved"
python main.py --filter-state "In Development"
```

Available states: `New`, `Approved`, `Review`, `Committed`, `In Development`, `Ready for Test Deployment`, `Ready for Testing`, `Testing`, `Done`, `Removed`

#### Export Test Cases
Export generated test cases to files:

```bash
python main.py --export-json
python main.py --export-csv
```

#### Combine Options
```bash
python main.py --dry-run --filter-state "New" --export-json
```

### Duplicate Management

#### Check for Duplicates
Run the duplicate checker to identify existing duplicate work items:

```bash
python simple_duplicate_check.py
```

This will:
- Check all work item types for duplicates
- Provide interactive resolution options
- Filter out "Removed" state items
- Handle timeouts and connection issues gracefully

#### Interactive Workshop
Run the original interactive workshop:

```bash
python interactive_workshop_devops.py
```

## File Structure

```
azure-devops-test-case-generator/
├── main.py                      # Main test case generation script
├── enhanced_workshop.py         # Enhanced interactive workshop (NEW)
├── simple_duplicate_check.py    # Duplicate checking utility (NEW)
├── workshop_prompt.md           # Enhanced workshop prompt (NEW)
├── config.py                    # Configuration settings
├── azure_devops_client.py       # Azure DevOps API client
├── epic_story_manager.py        # Epic and story management
├── interactive_workshop_devops.py # Original interactive workshop
├── llm_analyzer.py              # OpenAI LLM integration
├── test_case_manager.py         # Test case management
├── setup_new_environment.py     # Automated setup script
├── test_new_environment.py      # Environment test script
├── requirements.txt             # Python dependencies
├── env_example.txt             # Environment variables template
├── .gitignore                  # Git ignore file
└── README.md                   # This file
```

## Enhanced Workshop Features

### Interactive Workflow
The enhanced workshop provides a structured, step-by-step approach with 13 confirmation questions:

1. **Site Functionality Confirmation** - Verify identified features
2. **Persona Validation** - Confirm user personas
3. **Persona Selection** - Choose which persona to refine first
4. **Epic Approval** - Approve/Reject/Modify proposed epics
5. **User Story Approval** - Approve/Reject/Modify user stories
6. **Task Approval** - Approve/Reject/Modify tasks
7. **Continuation Control** - Choose to continue or move to next persona
8. **Backlog Review** - Final approval of consolidated backlog
9. **Test Case Approval** - Approve/Reject/Modify test cases
10. **Test Case Continuation** - Choose to continue or move to next story
11. **Duplicate Check Confirmation** - Confirm duplicate resolution
12. **Azure DevOps Creation** - Proceed with work item creation
13. **Work Item Creation** - Confirm each work item creation

### Duplicate Management
- **Pre-creation Validation**: Checks for duplicates before creating new work items
- **Multiple Resolution Options**: Skip, Merge, Replace, Proceed, or Rename
- **Comprehensive Filtering**: Excludes "Removed" state items
- **Batch Processing**: Efficient handling of large work item sets
- **Timeout Handling**: Robust error handling with retry logic

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure you're in the virtual environment and dependencies are installed
2. **Authentication Errors**: Check your Azure DevOps PAT and OpenAI API key
3. **Permission Errors**: Ensure your PAT has the required scopes
4. **Test Steps Not Appearing**: The script uses the correct Azure DevOps API format for test steps
5. **Workshop Script Hanging**: The enhanced workshop includes timeout handling and retry logic
6. **Duplicate Check Issues**: Ensure "Removed" state items are properly filtered

### Testing

Test individual components:

```bash
python test_example.py
```

Test the environment setup:

```bash
python test_new_environment.py
```

Test duplicate checking:

```bash
python simple_duplicate_check.py
```

Test the enhanced workshop:

```bash
python enhanced_workshop.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request


