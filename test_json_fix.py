"""
Test script to verify JSON parsing fixes
"""
import json
import re
import sys
from llm.base_llm import BaseLLM

# Fix Windows console encoding for emoji support
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


class TestLLM(BaseLLM):
    """Test implementation of BaseLLM for testing"""
    
    async def generate_analysis(
        self,
        prompt: str,
        system_prompt=None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        config_differences=None
    ):
        return {}
    
    def validate_response(self, response: str):
        return True, {}


def test_json_fixes():
    """Test the JSON fixing logic"""
    
    llm = TestLLM("test-model")
    
    # Test case 1: Question marks instead of colons
    malformed_1 = '''
    {
      "Repeated Issue"? true,
      "First Failure Point"? "Production Environment",
      "Root Cause"? {
        "Unknown"? true
      }
    }
    '''
    
    print("Test 1: Question marks instead of colons")
    print("Original:", malformed_1[:100])
    fixed_1 = llm._fix_common_json_issues(malformed_1)
    print("Fixed:", fixed_1[:100] if fixed_1 else "None")
    
    if fixed_1:
        try:
            parsed = json.loads(fixed_1)
            print("[SUCCESS] Successfully parsed!")
            print("Parsed data:", json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"[FAILED] Still invalid: {e}")
    print("\n" + "="*60 + "\n")
    
    # Test case 2: Nested question marks
    malformed_2 = '''
    {
      "Primary Root Cause"? {
        "Repeated Issue"? true,
        "Configuration Changes Impact"? "N/A"
      }
    }
    '''
    
    print("Test 2: Nested question marks")
    print("Original:", malformed_2[:100])
    fixed_2 = llm._fix_common_json_issues(malformed_2)
    print("Fixed:", fixed_2[:100] if fixed_2 else "None")
    
    if fixed_2:
        try:
            parsed = json.loads(fixed_2)
            print("[SUCCESS] Successfully parsed!")
            print("Parsed data:", json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"[FAILED] Still invalid: {e}")
    print("\n" + "="*60 + "\n")
    
    # Test case 3: Mixed issues
    malformed_3 = '''
    {
      "category"? "Analysis Error",
      "is_repeated"? True,
      "root_cause"? {
        "description"? "Unknown issue",
        "confidence"? "High"
      },
      "fixes"? ["Fix 1", "Fix 2",]
    }
    '''
    
    print("Test 3: Mixed issues (question marks, True/False, trailing comma)")
    print("Original:", malformed_3[:100])
    fixed_3 = llm._fix_common_json_issues(malformed_3)
    print("Fixed:", fixed_3[:150] if fixed_3 else "None")
    
    if fixed_3:
        try:
            parsed = json.loads(fixed_3)
            print("[SUCCESS] Successfully parsed!")
            print("Parsed data:", json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"[FAILED] Still invalid: {e}")
    print("\n" + "="*60 + "\n")
    
    # Test case 4: The actual malformed response from logs
    malformed_4 = '''
    {
      "Defect ID": "defect_20260305_045108",
      "Category": "Analysis Error",
      "Primary Root Cause": {
        "Repeated Issue"? true,
        "First Failure Point"? "Production Environment",
        "Configuration Changes Impact"? "N/A",
        "Root Cause": {
          "Unknown"? true
        }
      }
    }
    '''
    
    print("Test 4: Actual malformed response from logs")
    print("Original:", malformed_4[:100])
    fixed_4 = llm._fix_common_json_issues(malformed_4)
    print("Fixed:", fixed_4[:150] if fixed_4 else "None")
    
    if fixed_4:
        try:
            parsed = json.loads(fixed_4)
            print("[SUCCESS] Successfully parsed!")
            print("Parsed data:", json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"[FAILED] Still invalid: {e}")
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    print("="*60)
    print("JSON Parsing Fix Test Suite")
    print("="*60 + "\n")
    
    test_json_fixes()
    
    print("\n" + "="*60)
    print("Test suite completed!")
    print("="*60)


