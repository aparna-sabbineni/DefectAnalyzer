# Defect & Failure Analysis Application

A production-ready Python application for comprehensive defect and failure analysis using MCP (Model Context Protocol) and LLM providers (Ollama/OpenAI).

## 🎯 Features

- **MCP Client-Server Architecture**: FastAPI-based MCP server for file operations and defect management
- **Dual Analysis Modes**:
  - New Defect Analysis
  - Historical/Repeated Defect Analysis
- **Multiple LLM Providers**:
  - Ollama (local, default)
  - OpenAI (GPT-4, GPT-3.5)
- **Comprehensive Analysis**:
  - Root cause identification
  - Configuration comparison
  - Error extraction and correlation
  - Historical defect matching
  - Risk assessment
  - Actionable fixes and preventive measures
- **Modern UI**: Streamlit-based interactive interface
- **Defect Repository**: Persistent storage and search of historical defects

## 📁 Project Structure

```
defect_analysis_app/
├── server/                 # MCP Server
│   ├── mcp_server.py      # FastAPI server implementation
│   ├── file_tools.py      # File operation tools
│   ├── defect_repository.py # Defect storage and retrieval
│   └── models.py          # Pydantic data models
├── client/                 # MCP Client
│   ├── mcp_client.py      # Client for server communication
│   └── analyzer.py        # Main analysis orchestrator
├── llm/                    # LLM Abstraction Layer
│   ├── base_llm.py        # Abstract base class
│   ├── ollama_provider.py # Ollama implementation
│   └── openai_provider.py # OpenAI implementation
├── ui/                     # User Interface
│   └── app.py             # Streamlit application
├── prompts/                # Prompt Templates
│   └── root_cause_prompt.py # Analysis prompt builder
├── utils/                  # Utilities
│   ├── diff_engine.py     # File comparison engine
│   └── log_parser.py      # Log parsing utilities
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.11 or higher
- Ollama (if using local LLM) - [Install Ollama](https://ollama.ai)
- OpenAI API key (if using OpenAI)

### Step 1: Clone and Setup

```bash
# Navigate to project directory
cd defect_analysis_app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
# For OpenAI: Add your OPENAI_API_KEY
# For Ollama: Verify OLLAMA_BASE_URL (default: http://localhost:11434)
```

### Step 3: Setup Ollama (Optional)

If using Ollama as your LLM provider:

#### Quick Setup with Helper Script

```bash
# Run the automated setup helper
python defect_analysis_app/start_ollama.py
```

This script will:
- Check if Ollama is installed
- Verify Ollama service is running
- List available models
- Offer to pull required models (e.g., llama2)
- Provide troubleshooting guidance

#### Manual Setup

```bash
# Install Ollama from https://ollama.ai

# Pull a model (e.g., llama2)
ollama pull llama2

# Or pull other models:
ollama pull mistral
ollama pull codellama

# Verify Ollama is running
curl http://localhost:11434/api/tags
```

## 🏃 Running the Application

### Start MCP Server

Open a terminal and run:

```bash
# From defect_analysis_app directory
python -m server.mcp_server
```

The server will start on `http://localhost:8000`

You can verify it's running by visiting: `http://localhost:8000/health`

### Start Streamlit UI

Open a **new terminal** and run:

```bash
# From defect_analysis_app directory
streamlit run ui/app.py
```

The UI will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Basic Workflow

1. **Configure LLM Provider**
   - In the sidebar, select your LLM provider (Ollama or OpenAI)
   - For Ollama: Enter model name (e.g., `llama2`, `mistral`)
   - For OpenAI: Enter API key and select model

2. **Check Server Health**
   - Click "Check Server Health" in sidebar
   - Ensure server is running and healthy

3. **New Defect Analysis**
   - Upload new log file (optional)
   - Upload new config file (optional)
   - Describe the issue in text area
   - At least one of these inputs is required

4. **Historical Analysis** (Optional)
   - Upload previous log file for comparison
   - Upload previous config file for comparison
   - Enter previous defect details
   - Specify historical defect folder path

5. **Analyze**
   - Click "Analyze Defect" button
   - Wait for analysis to complete (may take 30-60 seconds)
   - Review structured results

### Analysis Output

The system provides:

- **Root Cause**: Detailed explanation of the defect cause
- **Issue Category**: Config, Code, Infrastructure, Data, Network, Security, or Performance
- **Risk Level**: Critical, High, Medium, or Low
- **Confidence Score**: 0.0 to 1.0 indicating analysis confidence
- **Suggested Fixes**: 3-5 actionable fixes
- **Preventive Actions**: Measures to prevent recurrence
- **Differences Summary**: Key changes between current and previous state
- **Impact Assessment**: Business and technical impact
- **Historical References**: Similar past defects

## 🔧 Configuration

### Environment Variables

Edit `.env` file:

```bash
# OpenAI (if using)
OPENAI_API_KEY=sk-...

# MCP Server
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=8000

# Ollama (if using)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Defect Repository
DEFECT_REPOSITORY_PATH=./defect_repository

# Logging
LOG_LEVEL=INFO
```

### Ollama Models

Recommended models for defect analysis:

- `llama2` - Good general purpose (default)
- `mistral` - Fast and accurate
- `codellama` - Best for code-related defects
- `mixtral` - High quality, larger model

Pull models:
```bash
ollama pull llama2
ollama pull mistral
ollama pull codellama
```

### OpenAI Models

Supported models:
- `gpt-4` - Highest quality (recommended)
- `gpt-4-turbo` - Fast and cost-effective
- `gpt-3.5-turbo` - Budget option

## 🏗️ Architecture

### MCP Server (FastAPI)

Provides REST endpoints:
- `POST /api/read_file` - Read file contents
- `POST /api/list_directory` - List directory contents
- `POST /api/extract_errors` - Extract errors from logs
- `POST /api/compare_files` - Compare two files
- `POST /api/search_defects` - Search defect repository
- `GET /api/list_defects` - List all defects
- `POST /api/save_defect` - Save defect analysis

### LLM Abstraction

Abstract base class with two implementations:
- **OllamaProvider**: Local LLM via Ollama API
- **OpenAIProvider**: Cloud LLM via OpenAI API

Both providers:
- Generate structured JSON analysis
- Validate response format
- Retry on failure
- Provide fallback responses

### Analysis Flow

1. User submits defect information via UI
2. Streamlit app calls DefectAnalyzer
3. Analyzer extracts errors from logs
4. Analyzer compares configurations
5. Analyzer searches historical defects via MCP
6. Analyzer builds comprehensive prompt
7. LLM generates structured analysis
8. Results saved to defect repository
9. Results displayed in UI

## 🧪 Testing

### Test MCP Server

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test file read (example)
curl -X POST http://localhost:8000/api/read_file \
  -H "Content-Type: application/json" \
  -d '{"path": "test.log"}'
```

### Test with Sample Data

Create a test log file:

```bash
echo "2024-01-01 10:00:00 ERROR: Database connection failed
2024-01-01 10:00:01 Exception: ConnectionTimeout
2024-01-01 10:00:02 FATAL: Application crashed" > test.log
```

Upload this file in the UI and analyze.

## 📊 Defect Repository

Defects are automatically saved to `./defect_repository/` as JSON files.

Each defect includes:
- Unique defect ID
- Timestamp
- Complete analysis results
- Metadata (provider, model, confidence)

Search and retrieve historical defects for comparison.

## 🔒 Security

- Path validation prevents directory traversal
- File size limits (10MB default)
- API key stored in environment variables
- No hardcoded credentials
- Input sanitization

## 🐛 Troubleshooting

### AttributeError: 'DefectAnalyzer' object has no attribute 'check_ollama_connection'

This error occurs when Python's bytecode cache is out of sync with the source code.

**Solution:**

```bash
# Clear Python cache
python defect_analysis_app/clear_cache.py

# Or manually remove cache directories
find defect_analysis_app -type d -name "__pycache__" -exec rm -rf {} +
find defect_analysis_app -name "*.pyc" -delete

# Restart the Streamlit application
streamlit run defect_analysis_app/ui/app.py
```

**Alternative Solutions:**

1. **Force Python to ignore cache:**
   ```bash
   python -B -m streamlit run defect_analysis_app/ui/app.py
   ```

2. **Reinstall in development mode:**
   ```bash
   pip install -e .
   ```

3. **Verify imports:**
   ```python
   # Test in Python shell
   from defect_analysis_app.client.analyzer import DefectAnalyzer
   analyzer = DefectAnalyzer()
   print(hasattr(analyzer, 'check_ollama_connection'))  # Should print True
   ```

### Ollama Connection Failed

If you see the error: **"Failed to connect to Ollama: All connection attempts failed"**

#### 🚀 Quick Fix: Use the Setup Helper

The fastest way to diagnose and fix Ollama connection issues:

```bash
python defect_analysis_app/start_ollama.py
```

This automated script will:
- ✅ Check if Ollama is installed
- ✅ Verify Ollama service is running
- ✅ List available models
- ✅ Offer to start Ollama if not running
- ✅ Offer to pull required models
- ✅ Provide specific troubleshooting steps

#### Manual Troubleshooting Steps

##### Step 1: Check if Ollama is Installed

```bash
# Check Ollama version
ollama --version

# If not installed, download from:
# https://ollama.ai/download
```

**Windows Users**: After installation, Ollama should start automatically. Check the system tray for the Ollama icon.

**Linux/Mac Users**: You may need to start Ollama manually with `ollama serve`.

##### Step 2: Verify Ollama is Running

```bash
# Check if Ollama service is running
# On Windows: Check Task Manager for "ollama" process
# On Linux/Mac:
ps aux | grep ollama

# Start Ollama if not running
# On Windows: Open Ollama from Start menu
# On Linux/Mac:
ollama serve
```

##### Step 3: Test Ollama API

```bash
# Test if Ollama API is accessible
curl http://localhost:11434/api/tags

# Should return JSON with list of models
# If connection refused, Ollama is not running
```

##### Step 4: Check Available Models

```bash
# List installed models
ollama list

# If your model (e.g., llama2) is not listed, pull it:
ollama pull llama2

# Recommended models for defect analysis:
ollama pull mistral      # Fast and accurate
ollama pull codellama    # Best for code defects
```

**Note**: First-time model pulls can take several minutes depending on your internet speed.

##### Step 5: Verify Port Configuration

```bash
# Check if Ollama is running on default port 11434
# On Windows:
netstat -an | findstr :11434
# On Linux/Mac:
netstat -an | grep 11434

# If running on different port, update .env file:
# OLLAMA_BASE_URL=http://localhost:YOUR_PORT
```

##### Step 6: Use the UI Health Check

1. Open the Streamlit UI
2. In the sidebar, click **"Check Ollama"** button
3. Review the detailed error message and troubleshooting steps
4. The UI will show:
   - ✅ Connection status
   - 📋 Available models
   - ⚠️ Specific issues detected
   - 💡 Actionable solutions

##### Step 7: Check Firewall/Antivirus

Sometimes firewall or antivirus software blocks Ollama:

- **Windows Defender**: Add Ollama to allowed apps
- **Third-party Antivirus**: Whitelist Ollama executable
- **Corporate Firewall**: Contact IT to allow localhost:11434

#### 🔄 Alternative: Use OpenAI Instead

If Ollama issues persist or you prefer cloud-based LLM:

1. In the UI sidebar, select **"openai"** as LLM Provider
2. Enter your OpenAI API key (get one at https://platform.openai.com/api-keys)
3. Select a model:
   - `gpt-4` - Highest quality (recommended)
   - `gpt-4-turbo` - Fast and cost-effective
   - `gpt-3.5-turbo` - Budget option
4. Continue with analysis

#### Common Ollama Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `Connection refused` | Ollama not running | Start Ollama: `ollama serve` or open from Start menu |
| `Model not found` | Model not pulled | Pull model: `ollama pull llama2` |
| `Timeout` | Model loading | Wait 30s and retry (first run is slow) |
| `Port already in use` | Another service on 11434 | Change port in `.env` or stop conflicting service |
| `Out of memory` | Insufficient RAM | Use smaller model: `ollama pull mistral` |

### MCP Server Not Starting

```bash
# Check if port 8000 is in use
netstat -an | grep 8000

# Kill process using port 8000 (if needed)
# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# On Linux/Mac:
lsof -ti:8000 | xargs kill -9

# Try different port
uvicorn server.mcp_server:app --port 8001
```

### OpenAI API Errors

- Verify API key is correct in `.env`
- Check API quota and billing at https://platform.openai.com/account/usage
- Ensure model name is valid (gpt-4, gpt-4-turbo, gpt-3.5-turbo)
- Check for rate limiting errors
- Verify internet connectivity

### Analysis Takes Too Long

- **Use faster models**:
  - Ollama: `mistral` (faster than llama2)
  - OpenAI: `gpt-3.5-turbo` (faster than gpt-4)
- **Reduce input size**: Limit log files to relevant sections
- **Check system resources**: Ensure adequate RAM and CPU
- **Network issues**: Verify stable internet connection
- **Ollama performance**: Close other applications using GPU/CPU

### Common Error Messages

#### "Model not found"
```bash
# Pull the required model
ollama pull llama2
```

#### "Connection timeout"
```bash
# Increase timeout or check network
# Ollama may be loading model into memory (first run is slow)
```

#### "Out of memory"
```bash
# Use smaller model or reduce input size
ollama pull mistral  # Smaller than llama2
```

### Getting Help

1. **Check Logs**: Review terminal output for detailed error messages
2. **Test Components**: Use health check buttons in UI sidebar
3. **Verify Setup**: Ensure all prerequisites are installed
4. **Review Configuration**: Check `.env` file settings
5. **Restart Services**: Stop and restart both MCP server and Ollama

## 📝 Best Practices

1. **Log Files**: Provide complete logs with timestamps
2. **Config Files**: Include both current and previous configs
3. **Issue Description**: Be specific and detailed
4. **Historical Data**: Maintain organized defect repository
5. **Model Selection**: Use appropriate model for task complexity

## 🔄 Updates and Maintenance

### Update Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Update Ollama Models

```bash
ollama pull llama2
```

### Backup Defect Repository

```bash
cp -r defect_repository defect_repository_backup_$(date +%Y%m%d)
```

## 📄 License

This project is provided as-is for production use.

## 🤝 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in terminal
3. Verify all prerequisites are installed
4. Ensure MCP server is running

## 🎓 Additional Resources

- [Ollama Documentation](https://ollama.ai/docs)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Streamlit Documentation](https://docs.streamlit.io)

---

**Version**: 1.0.0  
**Last Updated**: 2024