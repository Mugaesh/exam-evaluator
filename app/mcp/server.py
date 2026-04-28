"""
MCP server initialization.
Registers the tools with the MCP protocol.
"""
from typing import Dict, Any, List
from app.mcp.tools import execute_code, run_tests, run_linter, check_plagiarism

class MCPServer:
    """Mock implementation of an MCP server handling tool requests."""
    
    def __init__(self):
        self.tools = {
            "code_executor": execute_code,
            "test_runner": run_tests,
            "linter": run_linter,
            "plagiarism_checker": check_plagiarism
        }

    def run_tools(self, code_snippet: str, additional_args: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run all registered tools against the code snippet.
        In a real MCP implementation, this would be exposed over a protocol (e.g., stdio or SSE).
        """
        if additional_args is None:
            additional_args = {}

        results = {}
        
        # 1. Linter
        results["linter"] = self.tools["linter"](code_snippet)
        
        # 2. Code Executor
        results["code_executor"] = self.tools["code_executor"](code_snippet)
        
        # 3. Test Runner
        test_cases = additional_args.get("test_cases", [])
        results["test_runner"] = self.tools["test_runner"](code_snippet, test_cases)
        
        # 4. Plagiarism Checker
        reference_codes = additional_args.get("reference_codes", [])
        results["plagiarism_checker"] = self.tools["plagiarism_checker"](code_snippet, reference_codes)
        
        return results

# Singleton instance
mcp_server = MCPServer()
