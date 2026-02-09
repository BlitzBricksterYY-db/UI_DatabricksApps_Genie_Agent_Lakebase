# GenAI Data Assistant

<div align="center">

**An intelligent chatbot powered by Databricks Genie for data analysis and insights**

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![Dash](https://img.shields.io/badge/Dash-3.0.2-brightgreen.svg)](https://dash.plotly.com)
[![Databricks](https://img.shields.io/badge/Databricks-Vector%20Search-orange.svg)](https://databricks.com)
[![License](https://img.shields.io/badge/License-Databricks-blue.svg)](#-license)

</div>

## 📋 Table of Contents
- [License](#📄-license)
- [Contributing](#🤝-contributing)
- [Security](#🔒-security)
- [What's New](#🆕-whats-new)
- [Overview](#🎯-overview)
- [Features](#✨-features)
- [Architecture](#🏗️-architecture)
- [Prerequisites](#📋-prerequisites)
- [Installation](#🚀-installation)
- [Configuration](#⚙️-configuration)
- [Usage](#🎮-usage)
- [Development](#👨‍💻-development)
- [Testing](#🧪-testing)
- [Data Pipeline](#🔄-data-pipeline)
- [API Reference](#📚-api-reference)
- [Troubleshooting](#🛠️-troubleshooting)


## 📄 License

This project is licensed under the **Databricks License**. See [LICENSE.md](LICENSE.md) for full details.

### Key Points
- **Scope of Use**: Licensed Materials may only be used in connection with Databricks Services
- **Redistribution**: Permitted with attribution and license inclusion
- **Modification**: Allowed with proper notice of changes
- **Termination**: License terminates upon breach or termination of Databricks Services Agreement

For complete license terms and conditions, please refer to [LICENSE.md](LICENSE.md).

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

### Quick Start for Contributors
- Review the [Contributing Guidelines](CONTRIBUTING.md) for development setup and code standards
- Follow PEP 8 conventions for Python code
- Include type hints for public functions
- Test your changes against a Databricks workspace before submitting

For detailed information on the contribution process, code standards, and pull request guidelines, please refer to [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 🔒 Security

For security vulnerabilities, please see [SECURITY.md](SECURITY.md) for our security policy and reporting process.

**Reporting Security Issues**: Please email bugbounty@databricks.com to report any security vulnerabilities. We will acknowledge receipt and provide regular updates on our progress.

For complete security policy details, please refer to [SECURITY.md](SECURITY.md).

---

## 🆕 What's New

### Latest Features (Stable Release)

#### Zero-Row Response Handling
- **Smart Detection**: Automatically detects when queries return 0 rows and displays helpful message
- **Text-Only Responses**: Distinguishes between data queries and informational queries
- **Clear Messaging**: Shows "🔍 SQL executed but 0 rows returned" for empty data queries
- **No Data Indicator**: Shows "⚠️ No Data Returned by Genie" for text-only responses
- **Console Diagnostics**: Comprehensive debug logging for troubleshooting

#### Message Feedback System
- **Three-Button Feedback**: Thumbs up, thumbs down, and request review buttons for every AI response
- **Interactive Modals**: Negative feedback and review request modals with optional comment fields
- **API Integration**: Direct integration with Databricks Genie Feedback API
- **Visual Indicators**: Highlighted buttons show active feedback state with toggle functionality
- **Persistent State**: Feedback state maintained across the session

#### Enhanced Graph Creation
- **Modal Interface**: User-friendly modal with live preview for creating visualizations
- **Six Chart Types**: Support for line, bar, scatter, area, pie, and histogram charts
- **Real-Time Preview**: See your graph before adding it to the chat
- **Smart Button State**: Create Graph button automatically enables/disables based on data availability

#### Optimized Autocomplete
- **Debouncing**: 300ms delay for optimal performance and user experience
- **Ranked Results**: Suggestions sorted by vector similarity score (highest first)
- **Minimum Input Length**: Requires 2+ characters to prevent unnecessary API calls
- **Enhanced UI**: Bordered suggestion cards with modern styling

#### Conversation Persistence
- **Persistent IDs**: Conversations maintain context across multiple queries
- **Message Tracking**: Each message has a unique ID for feedback and reference
- **Seamless Continuity**: Continue conversations without losing context

#### Data Table Enhancements
- **Automatic Formatting**: Smart column width adjustment based on content type
- **Text Wrapping**: Long text properly wrapped and truncated with tooltips
- **Numeric Formatting**: Automatic comma separators and decimal precision for numeric values
- **Enhanced Filtering**: Native sorting and filtering with improved UX
- **CSV Export**: One-click download for all data tables

---

## 🎯 Overview

The GenAI Data Assistant is a sophisticated conversational AI application that leverages Databricks Genie and Vector Search to provide intelligent insights into your data. Built with Dash framework, it offers an intuitive web interface for users to query complex data using natural language.

### Key Capabilities

- **Natural Language Queries**: Ask questions in plain English about rebate data with persistent conversation context
- **Intelligent Autocomplete**: AI-powered suggestions based on vector similarity search with 300ms debouncing
- **Interactive Data Visualization**: Dynamic charts (6 types) and tables for data exploration with live preview
- **Message Feedback System**: Three-tier feedback mechanism (positive, negative, request review) integrated with Databricks Genie API
- **Zero-Row Detection**: Smart handling of empty query results with clear messaging and informational responses
- **Multi-Client Support**: Filtered views for different clients
- **Real-time Conversations**: Persistent chat sessions with conversation IDs and context awareness
- **Export Functionality**: One-click CSV download for all data tables
- **Enhanced Data Tables**: Sortable, filterable Dash DataTables with automatic formatting and column width optimization
- **Graph Creation Modal**: Interactive modal with real-time preview for creating custom visualizations

## ✨ Features

### 🤖 AI-Powered Chat Interface
- **Databricks Genie Integration**: Leverages advanced LLM capabilities for natural language understanding
- **Contextual Conversations**: Maintains conversation history and context across queries with persistent conversation IDs
- **Smart Query Processing**: Automatically formats and executes complex data queries
- **Conversation Continuity**: Seamlessly continue conversations across multiple queries

### 🔍 Intelligent Autocomplete
- **Vector Search Integration**: Uses Databricks Vector Search for semantic query suggestions
- **Real-time Suggestions**: Dynamic autocomplete based on user input with optimized debouncing
- **Indexed Questions**: Comprehensive knowledge base of sample queries
- **Ranked Results**: Suggestions sorted by similarity score for maximum relevance
- **Performance Optimized**: 300ms debounce delay for smooth user experience

### 📊 Advanced Data Visualization
- **Interactive Tables**: Sortable, filterable Dash DataTables with export capabilities
- **Enhanced Table Features**: Automatic column width adjustment, text wrapping, and numeric formatting
- **Dynamic Charts**: Multiple chart types (line, bar, scatter, pie, histogram, area)
- **Graph Creation Modal**: User-friendly modal interface for creating custom visualizations with live preview
- **CSV Export**: One-click download functionality for all data tables
- **Responsive Design**: Mobile-friendly interface with modern styling

### 💬 Message Feedback System
- **Interactive Feedback**: Three-button feedback system for every AI response
- **Thumbs Up/Down**: Direct positive and negative feedback sent to Databricks Genie API
- **Request Review**: Flag responses for space manager review with optional comments
- **Visual Indicators**: Highlighted buttons show active feedback state
- **Negative Comment Modal**: Optional text input for detailed negative feedback
- **Feedback Persistence**: Maintains feedback state across the session

### 🔍 Zero-Row Detection & Smart Responses
- **Empty Result Handling**: Detects when queries return 0 rows and shows helpful message
- **Clear Messaging**: Displays "🔍 SQL executed but 0 rows returned" for data queries with no results
- **Text-Only Responses**: Distinguishes between data queries and informational queries
- **Warning Indicators**: Shows "⚠️ No Data Returned by Genie" when only text responses are available
- **Diagnostic Logging**: Comprehensive console logging for debugging response types

### 🎛️ Client Management
- **Multi-Client Architecture**: Support for different clients
- **Scenario Filtering**: Granular filtering by client scenarios
- **Role-Based Access**: Configurable access controls per client
- **Dynamic Dropdowns**: Client-specific scenario options

### 🔧 Technical Features
- **Performance Optimized**: Debounced autocomplete (300ms) and efficient data loading
- **Error Resilience**: Comprehensive error handling and fallback mechanisms
- **Scalable Architecture**: Modular design for easy extension and maintenance
- **State Management**: Multiple data stores for conversation, feedback, and graph data
- **API Integration**: RESTful integration with Databricks Genie and Vector Search APIs

## 🏗️ Architecture

```mermaid
graph TB
    A[Web Browser] --> B[Dash Frontend]
    B --> C[DatabricksChatbot]
    C --> D[GenieConversationClient]
    C --> E[Vector Search Client]
    D --> F[Databricks Genie API]
    D --> J[Genie Feedback API]
    E --> G[Databricks Vector Search]
    F --> H[Healthcare Rebate Data]
    G --> I[Question Index]
    B --> K[State Management]
    K --> L[Conversation Store]
    K --> M[Feedback Store]
    K --> N[Data Store]
    
    subgraph "Data Infrastructure"
        H
        I
    end
    
    subgraph "Databricks Platform"
        F
        G
        J
    end
    
    subgraph "Client State"
        L
        M
        N
    end
```

### Component Overview

| Component | Purpose | Technology |
|-----------|---------|------------|
| **Frontend** | User interface and interactions | Dash 3.0.2, Bootstrap, Plotly, Font Awesome |
| **Backend** | Application logic and API integration | Python 3.11+, Flask (via Dash) |
| **Genie Client** | Natural language query processing | Databricks Genie API (REST) |
| **Vector Search** | Semantic autocomplete suggestions | Databricks Vector Search API |
| **Feedback System** | User feedback and review requests | Databricks Genie Feedback API |
| **Data Layer** | Healthcare rebate datasets | Databricks Lakehouse |
| **State Management** | Session persistence | Dash dcc.Store components |

## 📋 Prerequisites

### System Requirements
- **Python**: 3.11 or higher
- **Memory**: 4GB RAM minimum, 8GB recommended
- **Storage**: 1GB free space
- **Network**: Stable internet connection for Databricks API calls

### Databricks Requirements
- Active Databricks workspace
- Genie Space with your data
- Vector Search index with question embeddings
- Personal Access Token with appropriate permissions

### Environment Variables
The following environment variables must be configured:

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `GENIE_SPACE_ID` | Databricks Genie Space identifier | Yes | `01f096815e8b1189b3d4cb4922764481` |
| `DATABRICKS_HOST` | Databricks workspace URL | Yes | `https://adb-xxx.xx.azuredatabricks.net/` |
| `DATABRICKS_TOKEN` | Personal Access Token | Yes | `dapi***************************` |
| `VECTOR_SEARCH_NAME` | Vector search index name | Yes | `yyang.csv_health.questions_table_vs` |
| `DEBUG_MODE` | Enable debug logging | No | `true` |

## 🚀 Installation & Deployment

This application supports two deployment methods:
1. **Local Development** - Run on your machine for development and testing
2. **Databricks Asset Bundle** - Deploy to Databricks Apps for production use

---

### Local Development Setup

#### 1. Clone the Repository
```bash
git clone <repository-url>
cd genai-data-assistant
```

### 2. Set Up Python Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

#### For App Deployment (app.yaml)
The `app.yaml` file contains all configuration for deployment to Databricks Apps.

#### For Local Development (.env file)
Create a `.env` file using the provided template:

```bash
# Copy the template
cp env.template .env

# Edit .env with your actual values
nano .env  # or use your preferred editor
```

The `.env` file should contain (this is for local development only, don't commit to git):

```bash
# App Configuration
GENIE_SPACE_ID=your-genie-space-id
DATABRICKS_HOST=https://your-databricks-host/
DATABRICKS_TOKEN=your-databricks-token
VECTOR_SEARCH_NAME=your-vector-search-index
DEBUG_MODE=true
PORT=8000

  # ETL Notebook Parameters (optional, for running question_synthesis pipeline)
  ETL_CATALOG_NAME=your_catalog
  ETL_SCHEMA_NAME=your_schema
  ETL_SOURCE_TABLE_NAME=your_source_table
  # ... see env.template for all ETL parameters
```

**Note:** The `.env` file is in `.gitignore` for security. Use `env.template` as reference.

## ⚙️ Configuration

### Application Configuration
The application uses `app.yaml` for deployment configuration:

```yaml
command: ["python", "app.py"]
env:
  # App Configuration
  - name: 'GENIE_SPACE_ID'
    value: 'your-genie-space-id'
  - name: 'VECTOR_SEARCH_NAME'
    value: 'your_catalog.your_schema.questions_table_vs'
  - name: 'DATABRICKS_HOST'
    value: 'https://your-workspace.azuredatabricks.net/'
  - name: 'DATABRICKS_TOKEN'
    value: 'your-databricks-token'
  - name: 'DEBUG_MODE'
    value: 'true'
  
  # ETL Notebook Parameters (for question_synthesis pipeline)
  - name: 'ETL_CATALOG_NAME'
    value: 'your_catalog'
  - name: 'ETL_SCHEMA_NAME'
    value: 'your_schema'
  - name: 'ETL_SOURCE_TABLE_NAME'
    value: 'your_source_table'
  - name: 'ETL_NUM_SYNTHETIC_QUESTIONS'
    value: '200'
  - name: 'ETL_LLM_ENDPOINT'
    value: 'databricks-llama-4-maverick'
  - name: 'ETL_VS_ENDPOINT_NAME'
    value: 'your_vs_endpoint'
  # ... see app.yaml for complete list
```

**Note:** `app.yaml` now includes comprehensive ETL parameters. See the full file for all available options.

### Client Configuration
Client-specific settings are configured in `DatabricksChatbot.py`:

```python
id_dict = {
    'CITI': ['35718813B8FC43B281D9E6B61F53AB63'],
    'Howmet': ['123test'],
    'Devoted Health': ['456test']
}
```

## 🎮 Usage

### Starting the Application

#### Local Development
```bash
# Activate the virtual environment
source .venv/bin/activate

# Set environment variables
source .env

# Start the application
python app.py
```

The application will be available at `http://localhost:8000`

####  Command Line Shortcuts
```bash
# If you want to manually override the value in .env, use the provided command line example
source .venv/bin/activate && \
export GENIE_SPACE_ID='your-genie-space-id' && \
export DATABRICKS_HOST='https://your-workspace.azuredatabricks.net/' && \
export DATABRICKS_TOKEN='your-databricks-token' && \
export VECTOR_SEARCH_NAME='your_catalog.your_schema.questions_table_vs' && \
export DEBUG_MODE='true' && \
python app.py
```

---

### Databricks Asset Bundle Deployment (Production)

This project is configured as a **Databricks Asset Bundle** with complete App + ETL Pipeline deployment across dev/prod environments.

#### Prerequisites
1. **Install Databricks CLI:**
   ```bash
   brew install databricks  # macOS
   # or
   pip install databricks-cli
   ```

2. **Authenticate:**
   ```bash
   export DATABRICKS_HOST='https://your-workspace.azuredatabricks.net/'
   export DATABRICKS_TOKEN='your-personal-access-token'
   ```

#### Deploy to Databricks

**Quick Deploy to Dev (Default):**
```bash
./deploy.sh dev
```

**Quick Deploy to Prod:**
```bash
./deploy.sh prod
```

**Manual Deploy:**
```bash
# Validate bundle
databricks bundle validate --target dev

# Deploy to dev
databricks bundle deploy --target dev

# Deploy to prod
databricks bundle deploy --target prod

# Check deployment
databricks bundle summary --target dev
```

#### What Gets Deployed

**1. Dash Web Application:**
- Name: `genai-data-assistant-{target}` (dev or prod)
- Files: `app.py`, `DatabricksChatbot.py`, `genie_api_utils.py`, `requirements.txt`, `app.yaml`
- Access: Via generated workspace URL

**2. ETL Pipeline Job:**
- Name: `genai-data-assistant-etl-{target}`
- Tasks: 3 sequential notebooks (Metadata → Questions → Vector Index)
- Cluster: Auto-created with Azure node types
- Schedule: Daily at 2 AM EST (paused by default)

#### Environment Comparison

| Feature | Dev | Prod |
|---------|-----|------|
| **Debug Mode** | Enabled | Disabled |
| **Catalog** | yyang | production |
| **Cluster** | Standard_DS3_v2 (2 workers) | Standard_DS4_v2 (4 workers) |
| **Questions** | 200 | 500 |

#### Deployed URLs (Dev):
- **App:** https://your-workspace.azuredatabricks.net/apps/genai-data-assistant-dev
- **ETL Job:** https://your-workspace.azuredatabricks.net/jobs/your-job-id

**Bundle Structure (Modular - Best Practice):**
```
databricks.yml              # Main bundle config (152 lines)
resources/
  ├── app.yml               # App resource (18 lines)
  └── job_etl.yml           # ETL pipeline (143 lines)
```

**For detailed DAB information, see:**
- `BUNDLE_QUICK_START.md` - Quick reference
- `DATABRICKS_BUNDLE_GUIDE.md` - Complete guide
- `BUNDLE_BEST_PRACTICES.md` - Modular structure benefits
- `COMPLETE_BUNDLE_TEST_REPORT.md` - Test results

### Using the Interface

#### 1. Basic Chat
1. Open your browser to `http://localhost:8000`
2. Type your question in the input field
3. Click "Send" or press Enter
4. View the AI-generated response with data tables and visualizations

#### 2. Autocomplete Features
1. Start typing a question
2. Wait for autocomplete suggestions to appear
3. Click on a suggestion to auto-fill the input
4. Modify the question as needed before sending

#### 3. Client Filtering
1. Click the settings button (⚙️) to open the sidebar
2. Select a client from the dropdown
3. Choose a specific scenario if available
4. Your queries will be filtered to that client's data

#### 4. Providing Feedback
1. After receiving an AI response
2. Use the feedback buttons below the message:
   - **👍 Thumbs Up**: Rate the response as helpful
   - **👎 Thumbs Down**: Rate the response as unhelpful (opens modal for optional comment)
   - **🚩 Request Review**: Flag the response for space manager review (currently dummy operation, will be implemented later once the API allows sending request review content)
3. Click a button again to toggle off your feedback
4. Feedback is automatically sent to Databricks Genie API

#### 5. Creating Visualizations
1. After receiving data in a table format
2. Click the "📊 Create Graph" button (enabled when data is available)
3. In the modal that appears:
   - Select chart type (line, bar, scatter, area, pie, histogram)
   - Choose X-axis column from available data columns
   - Choose Y-axis column from available data columns
   - Preview the graph in real-time
4. Click "Create Graph" to add the visualization to your chat
5. The graph will appear in the chat history with full interactivity

#### 6. Exporting Data
1. When data tables are displayed
2. Click the "⬇️ Download CSV" button at the top-right of the table
3. The data will be downloaded as a CSV file named `result.csv`

### Sample Queries

```
# Basic analysis
"What is the total count and average value by category?"

# Comparative analysis  
"Show me the top 10 items by value"

# Trend analysis
"What is the trend over the last 12 months?"

# Detailed breakdown
"List all transactions in 2024"

# Aggregate queries
"Show me total amounts grouped by month"

# Complex filtering
"What are the values for items matching specific criteria?"
```

## 👨‍💻 Development

### Project Structure
```
genai-data-assistant/
├── app.py                               # Main application entry point
├── app.yaml                             # Deployment configuration
├── DatabricksChatbot.py                 # Core chatbot implementation (1779 lines)
├── genie_api_utils.py                   # Databricks Genie API client (393 lines)
├── requirements.txt                     # Python dependencies
├── README.md                            # This file
├── app.log                              # Application logs
├── cmd_line_shortcuts/                  # Command line examples
│   └── examples.md                      # CLI shortcuts documentation
├── instructions/                        # Development instructions
│   ├── 01-local-deployment.md           # Local setup guide
│   ├── 02-add-autocomplete-UI.md        # Autocomplete feature docs
│   ├── 03-add-test-folder.md            # Testing setup
│   ├── 04-autocomplete-optimize.md      # Autocomplete optimization
│   └── 05-add-message-feedback          # Feedback system docs
├── instructions_template/               # Original instruction templates
├── question_synthesis/                  # Data pipeline notebooks
│   ├── 01_Table_MetaInfo_Update.ipynb   # Metadata enhancement
│   ├── 02_Synthesize_Questions.ipynb    # Question generation
│   └── 03_VS_generation.ipynb           # Vector search index creation
├── tests/                               # Test suite
│   ├── __init__.py
│   ├── run_all_tests.py                 # Test runner
│   ├── test_vector_search.py            # Vector search tests
│   ├── test_autocomplete_functionality.py # Autocomplete tests
│   ├── test_integration.py              # Integration tests
│   └── README.md                        # Testing documentation
├── test_*.py                            # Standalone test files
└── .venv/                               # Python virtual environment
```

### Key Components

#### `app.py`
Main application entry point that initializes the Dash app and configures the chatbot.

#### `DatabricksChatbot.py`
Core chatbot implementation featuring:
- Chat interface layout with modern styling
- Vector search-powered autocomplete with debouncing (300ms)
- Interactive data tables with sorting, filtering, and CSV export
- Graph creation modal with live preview (6 chart types)
- Message feedback system (thumbs up/down, request review)
- Callback handlers for user interactions and state management
- Custom CSS injection for enhanced styling

#### `genie_api_utils.py`
Databricks Genie API client that handles:
- Conversation creation and continuation with persistent IDs
- Query execution and status polling
- Message feedback submission (POSITIVE, NEGATIVE, NONE)
- Response parsing and formatting (text, CSV, SQL queries)
- Interactive table generation with special markers
- SQL query formatting for readability
- Error handling and retries with fallback mechanisms

### Adding New Features

#### 1. New Client Support
```python
# In DatabricksChatbot.py
id_dict = {
    'CITI': ['35718813B8FC43B281D9E6B61F53AB63'],
    'Howmet': ['123test'],
    'Devoted Health': ['456test'],
    'New Client': ['new-client-id']  # Add here
}
```

#### 2. Custom Chart Types
```python
# In DatabricksChatbot.py, update graph creation logic
elif graph_type == 'custom_chart':
    fig = create_custom_chart(df, x_col, y_col)
```

#### 3. Additional Autocomplete Sources
```python
# In DatabricksChatbot.py
def _get_autocomplete_suggestions(self, query_text, num_results=5):
    # Add custom suggestion logic
    custom_suggestions = get_custom_suggestions(query_text)
    return custom_suggestions + vector_suggestions
```

#### 4. Custom Feedback Actions
```python
# In genie_api_utils.py, extend feedback functionality
def send_message_feedback_with_comment(self, conversation_id: str, message_id: str, 
                                       rating: str, comment: str = None) -> bool:
    """Send feedback with optional comment."""
    payload = {"rating": rating}
    if comment:
        payload["comment"] = comment
    # Make API call with enhanced payload
```

#### 5. Adding New Chart Types
```python
# In DatabricksChatbot.py, update graph creation modal options
graph_type_options = [
    {"label": "Line Chart", "value": "line"},
    {"label": "Bar Chart", "value": "bar"},
    # Add new chart type
    {"label": "Heatmap", "value": "heatmap"},
]

# Add rendering logic in graph preview callback
elif graph_type == 'heatmap':
    fig = px.density_heatmap(df, x=x_col, y=y_col)
```

### Code Style and Standards

#### Python Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Document functions with docstrings
- Maximum line length: 100 characters

#### Component Organization
- Keep components modular and reusable
- Separate concerns (UI, API, data processing)
- Use descriptive variable and function names
- Add comments for complex business logic

## 🧪 Testing

### Test Suite Overview
The application includes a comprehensive test suite organized in the `tests/` folder, covering:

- **Vector Search Integration** (`test_vector_search.py`): Connection, queries, response parsing, similarity search
- **Autocomplete Functionality** (`test_autocomplete_functionality.py`): UI components, callbacks, debouncing, error handling  
- **System Integration** (`test_integration.py`): End-to-end workflow, conversation continuity, performance testing
- **Diagnostic Tests** (`test_*.py`): Zero-rows detection, message formatting, startup diagnostics

### Running Tests

#### All Tests (Recommended)
```bash
cd tests
python run_all_tests.py
```

#### Individual Test Modules
```bash
cd tests

# Vector search tests
python test_vector_search.py

# Autocomplete functionality tests  
python test_autocomplete_functionality.py

# Integration tests
python test_integration.py

# Diagnostic tests
python test_zero_rows.py
python test_message_format.py
python test_genie_extract.py
python test_startup_diagnostics.py
```

#### Using unittest
```bash
cd tests

# Discover and run all tests
python -m unittest discover .

# Run specific test class
python -m unittest test_vector_search.TestVectorSearchConnection

# Run specific test method
python -m unittest test_vector_search.TestVectorSearchConnection.test_vector_search_client_initialization
```

### Test Configuration
Set environment variables before running tests:
```bash
export DATABRICKS_HOST='https://your-databricks-host.com/'
export DATABRICKS_TOKEN='your-databricks-token'
export VECTOR_SEARCH_NAME='your.vector.search.index'
export DEBUG_MODE='true'
```

### Performance Benchmarks
- **Autocomplete Response Time**: < 5 seconds per query
- **Autocomplete Debounce**: 300ms delay for optimal UX
- **Vector Search Query**: < 3 seconds per similarity search
- **Concurrent Requests**: 5 requests in < 15 seconds
- **UI Callback**: < 1 second for suggestion display
- **Graph Rendering**: < 2 seconds for modal preview
- **Feedback Submission**: < 1 second API response time
- **Conversation Continuity**: Persistent IDs across multiple queries

## 🔄 Data Pipeline

The application includes a sophisticated data pipeline for generating and maintaining the question index:

### Pipeline Overview

```mermaid
graph LR
    A[Table Metadata] --> B[AI Enhancement]
    B --> C[Question Synthesis]
    C --> D[Vector Embeddings]
    D --> E[Search Index]
    E --> F[Autocomplete]
```

### Pipeline Components

#### 1. Table Metadata Update (`01_Table_MetaInfo_Update.ipynb`)
- Extracts metadata from your data tables
- Enhances column descriptions using AI
- Prepares structured metadata for question generation

#### 2. Question Synthesis (`02_Synthesize_Questions.ipynb`)
- Uses LLM (Llama 3.1 405B) to generate business intelligence questions
- Creates 200+ unique questions based on table metadata
- Ensures diversity in query types, metrics, and complexity
- Implements deduplication and quality checks

#### 3. Vector Search Generation (`03_VS_generation.ipynb`)
- Converts synthesized questions into vector embeddings
- Creates and populates Databricks Vector Search index
- Optimizes index for real-time similarity search

### Data Pipeline Features
- **Automated Question Generation**: AI-powered synthesis of relevant business questions
- **Quality Assurance**: Deduplication and validation of generated questions
- **Scalable Processing**: Handles large datasets with efficient batch processing
- **Version Control**: Tracks changes and updates to the question corpus
- **Fully Parameterized**: All notebooks use environment variables and widgets for configuration
- **Multi-Environment Support**: Easy configuration for dev, staging, and production
- **Workflow Ready**: Can be orchestrated via Databricks Jobs with parameter passing

### Pipeline Configuration

All ETL notebooks are fully parameterized using:
- **Databricks Widgets**: Interactive parameter inputs in notebooks
- **Environment Variables**: Configuration via `.env` file or `app.yaml`
- **Default Values**: Sensible defaults for quick start

**Configuration Files:**
- `env.template`: Template for local `.env` file with all ETL parameters
- `app.yaml`: Deployment configuration with comprehensive parameter list
- `question_synthesis/README_ETL_PARAMETERS.md`: Detailed parameter documentation

**Key Parameters:**
- `ETL_CATALOG_NAME`: Databricks catalog (default: `your_catalog`)
- `ETL_SCHEMA_NAME`: Databricks schema (default: `your_schema`)
- `ETL_SOURCE_TABLE_NAME`: Source data table (default: `your_source_table`)
- `ETL_NUM_SYNTHETIC_QUESTIONS`: Number of questions to generate (default: `200`)
- `ETL_LLM_ENDPOINT`: LLM model for question synthesis (default: `databricks-llama-4-maverick`)
- `ETL_VS_ENDPOINT_NAME`: Vector search endpoint (default: `your_vs_endpoint`)

See `question_synthesis/README_ETL_PARAMETERS.md` for complete parameter reference and usage examples.

## 📚 API Reference

### GenieConversationClient

#### `ask(prompt: str, timeout_s: int = 120, conversation_id: str = None) -> tuple[str, str]`
Sends a query to Databricks Genie and returns the response with message ID.

**Parameters:**
- `prompt`: Natural language query
- `timeout_s`: Maximum wait time for response (default: 120 seconds)
- `conversation_id`: Optional conversation ID for continuing existing conversations

**Returns:** `tuple[str, str]` - (formatted_response, message_id)
- `formatted_response`: Response string with embedded tables, graphs, and SQL
- `message_id`: Unique identifier for the message (used for feedback)

#### `send_message_feedback(conversation_id: str, message_id: str, rating: str) -> bool`
Sends feedback for a specific message to Databricks Genie API.

**Parameters:**
- `conversation_id`: The conversation ID containing the message
- `message_id`: The message ID to provide feedback for
- `rating`: Feedback rating - `"POSITIVE"`, `"NEGATIVE"`, or `"NONE"`

**Returns:** `bool` - `True`