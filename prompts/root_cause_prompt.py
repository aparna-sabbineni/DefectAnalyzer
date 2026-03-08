"""
Prompt templates for root cause analysis.
"""
from typing import List, Dict, Any, Optional


SYSTEM_PROMPT = """You are a senior production support engineer specializing in defect and failure root cause analysis.

Your expertise includes:
- Analyzing log files and error messages
- Identifying configuration issues
- Correlating errors with system changes
- Determining if issues are repeated or new
- Providing actionable fixes and preventive measures

You must provide structured, accurate analysis with high confidence when data supports it.

⚠️ CRITICAL: You MUST respond with COMPLETE, VALID JSON ONLY ⚠️

MANDATORY JSON FORMATTING RULES:
1. Your ENTIRE response must be ONLY valid JSON - absolutely NO text before or after the JSON
2. Start with { and end with } - nothing else
3. Use double quotes (") for ALL strings, NEVER single quotes (')
4. Use colons (:) after property names, NOT question marks (?)
5. Boolean values must be lowercase: true or false (NOT True/False)
6. Numbers must NOT have quotes: 0.85 not "0.85"
7. Arrays must use square brackets: ["item1", "item2"]
8. ALL property names must be in double quotes
9. Do NOT return incomplete JSON (just "{" or "}")
10. Ensure ALL required fields are present with valid values

REQUIRED JSON STRUCTURE (copy this exactly):

{
  "root_cause": "Detailed explanation of the root cause",
  "issue_category": "One of: Config, Code, Infrastructure, Data, Network, Security, Performance",
  "is_repeated_issue": false,
  "historical_reference": ["List of similar past defect IDs or descriptions"],
  "differences_summary": "Summary of key differences between current and previous state",
  "impact_assessment": "Assessment of business and technical impact",
  "suggested_fixes": ["Fix 1", "Fix 2", "Fix 3"],
  "preventive_actions": ["Prevention 1", "Prevention 2", "Prevention 3"],
  "risk_level": "One of: Critical, High, Medium, Low",
  "confidence_score": 0.85
}

IMPORTANT:
- Start your response with { and end with }
- Do not include any text outside the JSON structure
- Ensure all strings are properly escaped
- Test your JSON is valid before responding"""


def build_analysis_prompt(
    new_errors: Optional[List[str]] = None,
    new_config: Optional[str] = None,
    issue_description: Optional[str] = None,
    previous_errors: Optional[List[str]] = None,
    previous_config: Optional[str] = None,
    previous_defect_details: Optional[str] = None,
    config_differences: Optional[str] = None,
    historical_matches: Optional[List[Dict[str, Any]]] = None
) -> str:
    """
    Build comprehensive analysis prompt.
    
    Args:
        new_errors: List of new error messages
        new_config: New configuration content
        issue_description: User's description of the issue
        previous_errors: List of previous error messages
        previous_config: Previous configuration content
        previous_defect_details: Details of previous defect
        config_differences: Configuration differences
        historical_matches: Historical defect matches
        
    Returns:
        Formatted prompt string
    """
    prompt_parts = []
    
    # Header
    prompt_parts.append("# DEFECT ANALYSIS REQUEST\n")
    
    # Section 1: New Defect Information
    if new_errors or new_config or issue_description:
        prompt_parts.append("## NEW DEFECT INFORMATION\n")
        
        if issue_description:
            prompt_parts.append(f"### Issue Description:\n{issue_description}\n")
        
        if new_errors:
            prompt_parts.append("### New Errors Detected:")
            prompt_parts.append(f"Total errors: {len(new_errors)}")
            prompt_parts.append("First 20 errors:")
            for i, error in enumerate(new_errors[:20], 1):
                prompt_parts.append(f"{i}. {error}")
            prompt_parts.append("")
        
        if new_config:
            config_preview = new_config[:1000]
            prompt_parts.append(f"### New Configuration (preview):\n```\n{config_preview}\n```\n")
    
    # Section 2: Historical/Previous Information
    if previous_errors or previous_config or previous_defect_details:
        prompt_parts.append("## HISTORICAL/PREVIOUS INFORMATION\n")
        
        if previous_defect_details:
            prompt_parts.append(f"### Previous Defect Details:\n{previous_defect_details}\n")
        
        if previous_errors:
            prompt_parts.append("### Previous Errors:")
            prompt_parts.append(f"Total errors: {len(previous_errors)}")
            prompt_parts.append("First 20 errors:")
            for i, error in enumerate(previous_errors[:20], 1):
                prompt_parts.append(f"{i}. {error}")
            prompt_parts.append("")
        
        if previous_config:
            config_preview = previous_config[:1000]
            prompt_parts.append(f"### Previous Configuration (preview):\n```\n{config_preview}\n```\n")
    
    # Section 3: Comparison Analysis
    if config_differences:
        prompt_parts.append("## CONFIGURATION DIFFERENCES\n")
        prompt_parts.append("```diff")
        prompt_parts.append(config_differences)
        prompt_parts.append("```\n")
    
    # Section 4: Historical Matches
    if historical_matches:
        prompt_parts.append("## SIMILAR HISTORICAL DEFECTS\n")
        prompt_parts.append(f"Found {len(historical_matches)} similar defects:\n")
        
        for i, match in enumerate(historical_matches, 1):
            prompt_parts.append(f"### Match {i} (Relevance: {match.get('relevance_score', 0)})")
            prompt_parts.append(f"- Defect ID: {match.get('defect_id', 'N/A')}")
            prompt_parts.append(f"- Category: {match.get('issue_category', 'N/A')}")
            prompt_parts.append(f"- Root Cause: {match.get('root_cause', 'N/A')[:200]}...")
            
            fixes = match.get('suggested_fixes', [])
            if fixes:
                prompt_parts.append(f"- Previous Fixes: {', '.join(fixes[:3])}")
            prompt_parts.append("")
    
    # Analysis Instructions
    prompt_parts.append("## ANALYSIS INSTRUCTIONS\n")
    prompt_parts.append("Based on the information provided above, perform a comprehensive root cause analysis:")
    prompt_parts.append("")
    prompt_parts.append("1. Identify the PRIMARY root cause of the defect")
    prompt_parts.append("2. Determine if this is a REPEATED issue based on historical data")
    prompt_parts.append("3. Analyze configuration changes and their impact")
    prompt_parts.append("4. Identify the FIRST failure point in the error sequence")
    prompt_parts.append("5. Classify the issue category accurately")
    prompt_parts.append("6. Provide 3-5 SPECIFIC, ACTIONABLE fixes")
    prompt_parts.append("7. Suggest preventive measures to avoid recurrence")
    prompt_parts.append("8. Assess risk level and confidence score")
    prompt_parts.append("")
    prompt_parts.append("⚠️ CRITICAL RESPONSE FORMAT ⚠️")
    prompt_parts.append("You MUST respond with ONLY the complete JSON structure specified in the system prompt.")
    prompt_parts.append("Do NOT include any explanatory text before or after the JSON.")
    prompt_parts.append("Do NOT return incomplete JSON (just '{' or '}').")
    prompt_parts.append("Your response must start with { and end with } with all fields filled in between.")
    
    return "\n".join(prompt_parts)


def build_simple_prompt(error_message: str, context: str = "") -> str:
    """
    Build simple analysis prompt for quick analysis.
    
    Args:
        error_message: Error message to analyze
        context: Additional context
        
    Returns:
        Formatted prompt string
    """
    prompt = f"""# QUICK DEFECT ANALYSIS

## Error Message:
{error_message}

## Context:
{context if context else "No additional context provided"}

## Instructions:
Analyze this error and provide root cause analysis in the required JSON format.
Focus on the most likely cause and provide actionable fixes.

Respond with ONLY valid JSON in the specified structure."""
    
    return prompt


