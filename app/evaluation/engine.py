"""
LLM Evaluation engine.
Takes RAG context + MCP tool results and returns structured scores.
"""
import json
from typing import Dict, Any, List
from app.routes.evaluation import EvaluationScore

class EvaluationEngine:
    """Core evaluation engine to aggregate RAG and MCP results via an LLM."""

    def __init__(self, model_name: str = "gemini-1.5-pro"):
        self.model_name = model_name
        # In a real application, initialize the LLM client here
        # self.client = genai.Client()

    def construct_prompt(self, context: List[str], tool_results: Dict[str, Any], code_snippet: str) -> str:
        """Construct the prompt for the LLM."""
        prompt = f"""
You are an expert coding instructor. Evaluate the following student code based on the provided rubric and tool execution results.

Student Code:
```python
{code_snippet}
```

Rubric/Context (from RAG):
{chr(10).join(context) if context else "None provided"}

Tool Results:
- Linter: {tool_results.get('linter', {})}
- Code Execution: {tool_results.get('code_executor', {})}
- Tests: {tool_results.get('test_runner', {})}
- Plagiarism: {tool_results.get('plagiarism_checker', {})}

Please evaluate the code and provide a JSON response with the following keys exactly:
- "correctness": (float 0-10)
- "code_quality": (float 0-10)
- "complexity": (float 0-10)
- "feedback": (string, detailed constructive feedback)
"""
        return prompt

    def evaluate(self, context: List[str], tool_results: Dict[str, Any], code_snippet: str) -> EvaluationScore:
        """
        Run the evaluation.
        Evaluates based on test case pass/fail, similar to LeetCode.
        """
        base_score = 10.0
        feedback_lines = []
        
        test_results = tool_results.get("test_runner", [])
        
        if not test_results:
            base_score = 2.0
            feedback_lines.append("No test cases were executed. Please check your problem statement format.")
        else:
            total_tests = len(test_results)
            passed_tests = 0
            
            for i, res in enumerate(test_results):
                passed = res.get("passed", False)
                if passed:
                    passed_tests += 1
                else:
                    tc = res.get("test_case", {})
                    exe_res = res.get("result", {})
                    
                    if isinstance(tc, dict):
                        expected = tc.get("expected", "N/A")
                        actual = exe_res.get("output", "").strip()
                        error = exe_res.get("error", "")
                        
                        if exe_res.get("exit_code") != 0:
                            feedback_lines.append(f"❌ Test Case {i+1} Failed (Execution Error):\nInput: {tc.get('input', 'N/A')}\nError: {error or actual}")
                        else:
                            feedback_lines.append(f"❌ Test Case {i+1} Failed (Wrong Answer):\nInput: {tc.get('input', 'N/A')}\nExpected: {expected}\nActual: {actual}")
                    else:
                        feedback_lines.append(f"❌ Execution Error: {exe_res.get('output', 'Unknown error')}")
            
            if passed_tests == total_tests:
                base_score = 10.0
                feedback_lines.append(f"✅ Success! All {total_tests} test cases passed.")
            else:
                base_score = (passed_tests / total_tests) * 10.0
                feedback_lines.insert(0, f"⚠️ Passed {passed_tests}/{total_tests} test cases.")
                
        linter = tool_results.get("linter", {})
        if linter.get("issues_found"):
            base_score -= 1.0
            feedback_lines.append("\nLinting issues found. Follow PEP8 guidelines.")
            
        feedback = "\n".join(feedback_lines)
            
        return EvaluationScore(
            correctness=max(0.0, min(10.0, base_score)),
            code_quality=max(0.0, min(10.0, base_score - 1.0)),
            complexity=8.0,
            feedback=feedback
        )
