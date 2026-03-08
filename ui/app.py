"""
Streamlit UI for Defect and Failure Analysis Application.
"""
import streamlit as st
import asyncio
import logging
from pathlib import Path
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.analyzer import DefectAnalyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Smart Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Professional Clean Design
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: #f8f9fa;
    }
    
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Header Styles */
    .main-header {
        font-size: 2.25rem;
        font-weight: 700;
        color: #1a1a1a;
        text-align: center;
        margin-bottom: 0.25rem;
        font-family: 'Inter', sans-serif;
    }
    
    .main-subheader {
        font-size: 0.95rem;
        color: #6c757d;
        text-align: center;
        margin-bottom: 1.5rem;
        font-weight: 400;
    }
    
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 1rem;
        margin-bottom: 0.75rem;
        font-family: 'Inter', sans-serif;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid #e9ecef;
    }
    
    /* Risk Level Badges */
    .risk-critical {
        background: #dc3545;
        color: white;
        padding: 0.5rem 1.25rem;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        font-size: 0.95rem;
        display: inline-block;
    }
    
    .risk-high {
        background: #fd7e14;
        color: white;
        padding: 0.5rem 1.25rem;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        font-size: 0.95rem;
        display: inline-block;
    }
    
    .risk-medium {
        background: #ffc107;
        color: #1a1a1a;
        padding: 0.5rem 1.25rem;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        font-size: 0.95rem;
        display: inline-block;
    }
    
    .risk-low {
        background: #28a745;
        color: white;
        padding: 0.5rem 1.25rem;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        font-size: 0.95rem;
        display: inline-block;
    }
    
    /* Confidence Score */
    .confidence-score {
        font-size: 1.1rem;
        font-weight: 600;
        color: #495057;
        font-family: 'Inter', sans-serif;
        margin-top: 0.5rem;
    }
    
    /* Card Styles */
    .stExpander {
        background: white;
        border-radius: 8px;
        border: 1px solid #dee2e6;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        margin-bottom: 1rem;
    }
    
    /* Button Styles */
    .stButton > button {
        background: #0d6efd;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.625rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease;
        width: 100%;
        height: 3rem;
    }
    
    .stButton > button:hover {
        background: #0b5ed7;
        box-shadow: 0 2px 8px rgba(13, 110, 253, 0.3);
    }
    
    .stButton > button:active {
        background: #0a58ca;
    }
    
    /* File Uploader */
    .stFileUploader {
        background: white;
        border-radius: 8px;
        padding: 1.5rem;
        border: 2px dashed #ced4da;
    }
    
    .stFileUploader:hover {
        border-color: #0d6efd;
    }
    
    /* Text Area */
    .stTextArea textarea {
        border-radius: 8px;
        border: 1px solid #ced4da;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        padding: 0.75rem;
    }
    
    .stTextArea textarea:focus {
        border-color: #0d6efd;
        box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
    }
    
    /* Text Input */
    .stTextInput input {
        border-radius: 8px;
        border: 1px solid #ced4da;
        padding: 0.625rem 0.75rem;
        font-size: 0.95rem;
    }
    
    .stTextInput input:focus {
        border-color: #0d6efd;
        box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
    }
    
    /* Select Box */
    .stSelectbox > div > div {
        border-radius: 8px;
        border: 1px solid #ced4da;
    }
    
    /* Info/Alert Boxes */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid #0d6efd;
        background: #e7f3ff;
        padding: 1rem;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #dee2e6;
    }
    
    section[data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }
    
    /* Sidebar Headers */
    section[data-testid="stSidebar"] h2 {
        color: #2c3e50;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    section[data-testid="stSidebar"] h3 {
        color: #495057;
        font-size: 1rem;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }
    
    /* Metrics */
    .stMetric {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #dee2e6;
    }
    
    .stMetric label {
        color: #6c757d;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: #1a1a1a;
        font-size: 1.5rem;
        font-weight: 600;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background: #d1e7dd;
        color: #0f5132;
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid #28a745;
    }
    
    .stError {
        background: #f8d7da;
        color: #842029;
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid #dc3545;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-color: #0d6efd !important;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 1px solid #dee2e6;
    }
    
    /* Code blocks */
    code {
        background: #f8f9fa;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
        font-size: 0.875rem;
        color: #e83e8c;
    }
    
    pre {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = None
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'server_healthy' not in st.session_state:
        st.session_state.server_healthy = False


def create_analyzer(llm_provider: str, llm_model: str, openai_key: str | None = None) -> DefectAnalyzer:
    """
    Create DefectAnalyzer instance.
    
    Args:
        llm_provider: LLM provider name
        llm_model: Model name
        openai_key: OpenAI API key
        
    Returns:
        DefectAnalyzer instance
    """
    return DefectAnalyzer(
        mcp_base_url="http://localhost:8000",
        llm_provider=llm_provider,
        llm_model=llm_model,
        openai_api_key=openai_key
    )


async def check_server_health(analyzer: DefectAnalyzer) -> bool:
    """Check MCP server health."""
    try:
        return await analyzer.check_server_health()
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return False


async def perform_analysis(
    analyzer: DefectAnalyzer,
    new_log_content: str | None = None,
    new_config_content: str | None = None,
    issue_description: str | None = None,
    previous_log_content: str | None = None,
    previous_config_content: str | None = None,
    previous_defect_details: str | None = None,
    historical_folder_path: str | None = None
):
    """Perform defect analysis."""
    try:
        result = await analyzer.analyze_defect(
            new_log_content=new_log_content,
            new_config_content=new_config_content,
            issue_description=issue_description,
            previous_log_content=previous_log_content,
            previous_config_content=previous_config_content,
            previous_defect_details=previous_defect_details,
            historical_folder_path=historical_folder_path
        )
        return result
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise


def display_analysis_results(result: dict):
    """Display analysis results in structured format."""
    
    # Header with risk level
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### 📊 Analysis Results")
    
    with col2:
        risk_level = result.get('risk_level', 'Unknown').upper()
        risk_class = f"risk-{risk_level.lower()}"
        st.markdown(f'<div class="{risk_class}">Risk: {risk_level}</div>', unsafe_allow_html=True)
    
    # Confidence Score
    confidence = result.get('confidence_score', 0.0)
    st.markdown(f'<div class="confidence-score">Confidence Score: {confidence:.1%}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Root Cause
    with st.expander("🎯 Root Cause Analysis", expanded=True):
        st.write(result.get('root_cause', 'N/A'))
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Issue Category", result.get('issue_category', 'N/A'))
        with col2:
            is_repeated = result.get('is_repeated_issue', False)
            st.metric("Repeated Issue", "Yes" if is_repeated else "No")
    
    # Differences Summary
    if result.get('differences_summary'):
        diff_summary = result.get('differences_summary', 'N/A')
        # Check if it's an informational message, error, or actual diff
        is_no_comparison = 'No configuration comparison available' in diff_summary
        is_na = diff_summary == 'N/A'
        
        if not is_no_comparison and not is_na:
            # Show the expander for actual diffs
            if diff_summary.startswith('---') or diff_summary.startswith('+++') or diff_summary.startswith('@@'):
                with st.expander("📝 Configuration Differences", expanded=True):
                    st.code(diff_summary, language='diff')
            else:
                with st.expander("📝 Differences Summary"):
                    st.write(diff_summary)
        elif is_no_comparison:
            # Show as info message, not in expander
            st.info("ℹ️ " + diff_summary)
    
    # Impact Assessment
    if result.get('impact_assessment'):
        with st.expander("⚠️ Impact Assessment"):
            st.write(result.get('impact_assessment', 'N/A'))
    
    # Suggested Fixes
    with st.expander("🔧 Suggested Fixes", expanded=True):
        fixes = result.get('suggested_fixes', [])
        if fixes:
            for i, fix in enumerate(fixes, 1):
                st.markdown(f"**{i}.** {fix}")
        else:
            st.write("No fixes suggested")
    
    # Preventive Actions
    with st.expander("🛡️ Preventive Actions"):
        actions = result.get('preventive_actions', [])
        if actions:
            for i, action in enumerate(actions, 1):
                st.markdown(f"**{i}.** {action}")
        else:
            st.write("No preventive actions suggested")
    
    # Historical References
    if result.get('historical_reference'):
        with st.expander("📚 Historical References"):
            refs = result.get('historical_reference', [])
            for ref in refs:
                st.write(f"- {ref}")
    
    # Metadata
    with st.expander("ℹ️ Analysis Metadata"):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Provider:** {result.get('provider', 'N/A')}")
        with col2:
            st.write(f"**Model:** {result.get('model', 'N/A')}")
        with col3:
            st.write(f"**Defect ID:** {result.get('defect_id', 'N/A')}")


def main():
    """Main application function."""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">🔍 Smart Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-subheader">Intelligent root cause analysis powered by AI</div>', unsafe_allow_html=True)
    
    # Sidebar Configuration
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # LLM Provider Selection
        llm_provider = st.selectbox(
            "LLM Provider",
            ["ollama", "openai"],
            index=0,
            help="Select the LLM provider to use for analysis"
        )
        
        # Model Selection
        if llm_provider == "ollama":
            llm_model = st.text_input(
                "Ollama Model",
                value="llama2:latest",
                help="Enter the Ollama model name (e.g., llama2:latest, mistral, codellama)"
            )
            openai_key = None
        else:
            llm_model = st.selectbox(
                "OpenAI Model",
                ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
                help="Select the OpenAI model to use"
            )
            openai_key = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key"
            )
        
        # Historical Defect Folder
        st.markdown("---")
        historical_folder = st.text_input(
            "Historical Defect Folder",
            value="./defect_repository",
            help="Path to folder containing historical defect data"
        )
        
        # Server Status
        st.markdown("---")
        st.markdown("### 🖥️ Server Status")
        
        if st.button("🔍 Check MCP Server", use_container_width=True):
            try:
                analyzer = create_analyzer(llm_provider, llm_model, openai_key)
                with st.spinner("Checking MCP server..."):
                    st.session_state.server_healthy = asyncio.run(check_server_health(analyzer))
                
                if st.session_state.server_healthy:
                    st.success("✅ MCP Server is healthy")
                else:
                    st.error("❌ MCP Server is not responding")
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.session_state.server_healthy = False
        
        if llm_provider == "ollama":
            if st.button("🤖 Check Ollama", use_container_width=True):
                try:
                    analyzer = create_analyzer(llm_provider, llm_model, openai_key)
                    
                    # Verify the method exists before calling
                    if not hasattr(analyzer, 'check_ollama_connection'):
                        st.error("❌ DefectAnalyzer missing check_ollama_connection method. Please restart the application.")
                    else:
                        with st.spinner("Checking Ollama connection..."):
                            is_connected, message = asyncio.run(analyzer.check_ollama_connection())
                        
                        if is_connected:
                            st.success(message)
                        else:
                            st.error(message)
                            with st.expander("📋 View Troubleshooting Steps"):
                                st.markdown(message)
                except AttributeError as e:
                    st.error(f"❌ Method not found: {str(e)}. Please restart the Streamlit application and clear Python cache.")
                    st.info("Try running: `python -m py_compile defect_analysis_app/client/analyzer.py`")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Main Content Area
    
    # Current Defect Information
    st.markdown('<div class="section-header">📤 Current Defect Information</div>', unsafe_allow_html=True)
    
    new_issue_files = st.file_uploader(
        "Upload Files for New Issue (Logs, Configs, etc.)",
        type=['log', 'txt', 'json', 'yaml', 'yml', 'xml', 'conf'],
        key="new_issue_files",
        accept_multiple_files=True,
        help="Upload one or more files related to the new defect (log files, configuration files, or any other relevant files)"
    )
    
    issue_description = st.text_area(
        "Describe the Issue",
        height=100,
        placeholder="Provide a detailed description of the defect or failure...",
        help="Describe what went wrong, when it happened, and any relevant context"
    )
    
    # Historical Comparison (Optional)
    st.markdown('<div class="section-header">🔄 Historical Comparison (Optional)</div>', unsafe_allow_html=True)
    st.info("💡 Upload files from a previous similar defect to identify recurring issues and compare differences.")
    
    with st.expander("📂 Upload Previous Defect Files (Optional)", expanded=False):
        prev_issue_files = st.file_uploader(
            "Upload Files for Previous/Historical Issue (Logs, Configs, etc.)",
            type=['log', 'txt', 'json', 'yaml', 'yml', 'xml', 'conf'],
            key="prev_issue_files",
            accept_multiple_files=True,
            help="Optional: Upload one or more files related to previous defects for comparison (log files, configuration files, or any other relevant files)"
        )
        
        prev_defect_details = st.text_area(
            "Previous Defect Details (Optional)",
            height=100,
            placeholder="Optional: Enter previous defect ID or notes...",
            help="Optional: Provide details about a previous similar defect"
        )
    
    # Analyze Button
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        analyze_button = st.button(
            "🔍 Analyze Defect",
            type="primary",
            use_container_width=True
        )
    
    # Perform Analysis
    if analyze_button:
        # Validate inputs
        if not (new_issue_files or issue_description):
            st.error("⚠️ Please provide at least a file or issue description")
            return
        
        if llm_provider == "openai" and not openai_key:
            st.error("⚠️ Please provide OpenAI API key")
            return
        
        try:
            # Separate and process new issue files by type
            new_log_content = None
            new_config_content = None
            
            if new_issue_files:
                log_parts = []
                config_parts = []
                
                for i, file in enumerate(new_issue_files, 1):
                    content = file.read().decode('utf-8')
                    file_ext = file.name.split('.')[-1].lower()
                    
                    # Categorize by file extension
                    if file_ext in ['log', 'txt']:
                        log_parts.append(f"=== Log File {len(log_parts) + 1}: {file.name} ===\n{content}\n")
                    else:
                        config_parts.append(f"=== Config/Other File {len(config_parts) + 1}: {file.name} ===\n{content}\n")
                
                if log_parts:
                    new_log_content = "\n".join(log_parts)
                if config_parts:
                    new_config_content = "\n".join(config_parts)
            
            # Separate and process previous issue files by type
            prev_log_content = None
            prev_config_content = None
            
            if prev_issue_files:
                log_parts = []
                config_parts = []
                
                for i, file in enumerate(prev_issue_files, 1):
                    content = file.read().decode('utf-8')
                    file_ext = file.name.split('.')[-1].lower()
                    
                    # Categorize by file extension
                    if file_ext in ['log', 'txt']:
                        log_parts.append(f"=== Previous Log File {len(log_parts) + 1}: {file.name} ===\n{content}\n")
                    else:
                        config_parts.append(f"=== Previous Config/Other File {len(config_parts) + 1}: {file.name} ===\n{content}\n")
                
                if log_parts:
                    prev_log_content = "\n".join(log_parts)
                if config_parts:
                    prev_config_content = "\n".join(config_parts)
            
            # Create analyzer
            analyzer = create_analyzer(llm_provider, llm_model, openai_key)
            
            # Check Ollama connection if using Ollama
            if llm_provider == "ollama":
                with st.spinner("🔍 Checking Ollama connection..."):
                    is_connected, message = asyncio.run(analyzer.check_ollama_connection())
                    
                    if not is_connected:
                        st.error("❌ Cannot connect to Ollama")
                        with st.expander("📋 View Troubleshooting Steps", expanded=True):
                            st.markdown(message)
                            st.markdown("---")
                            st.markdown("### Quick Fix Options:")
                            st.markdown("1. **Run the setup helper:**")
                            st.code("python defect_analysis_app/start_ollama.py", language="bash")
                            st.markdown("2. **Or manually start Ollama:**")
                            if sys.platform == "win32":
                                st.markdown("   - Open Ollama from the Start menu")
                            else:
                                st.code("ollama serve", language="bash")
                            st.markdown("3. **Or switch to OpenAI provider** in the sidebar")
                        return
                    else:
                        st.success(message)
            
            # Perform analysis
            with st.spinner("🔄 Analyzing defect... This may take a minute..."):
                result = asyncio.run(perform_analysis(
                    analyzer,
                    new_log_content=new_log_content,
                    new_config_content=new_config_content,
                    issue_description=issue_description,
                    previous_log_content=prev_log_content,
                    previous_config_content=prev_config_content,
                    previous_defect_details=prev_defect_details,
                    historical_folder_path=historical_folder if historical_folder else None
                ))
                
                st.session_state.analysis_result = result
            
            st.success("✅ Analysis completed successfully!")
        
        except Exception as e:
            error_msg = str(e)
            st.error(f"❌ Analysis failed: {error_msg}")
            
            # Provide helpful guidance based on error type
            if "connect" in error_msg.lower() or "ollama" in error_msg.lower():
                with st.expander("💡 Connection Issue - Click for Help", expanded=True):
                    st.markdown("### Ollama Connection Problem")
                    st.markdown("It looks like there's an issue connecting to Ollama.")
                    st.markdown("**Try these solutions:**")
                    st.markdown("1. Run the setup helper:")
                    st.code("python defect_analysis_app/start_ollama.py", language="bash")
                    st.markdown("2. Check if Ollama is running:")
                    st.code("ollama list", language="bash")
                    st.markdown("3. Start Ollama manually:")
                    if sys.platform == "win32":
                        st.markdown("   - Open Ollama from the Start menu")
                    else:
                        st.code("ollama serve", language="bash")
                    st.markdown("4. Or switch to OpenAI provider in the sidebar")
            
            logger.error(f"Analysis error: {e}", exc_info=True)
    
    # Display Results
    if st.session_state.analysis_result:
        st.markdown("---")
        display_analysis_results(st.session_state.analysis_result)


if __name__ == "__main__":
    main()


