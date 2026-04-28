"""
MCP tools implementation.
Includes code_executor, test_runner, linter, and plagiarism_checker.
"""
import os
import tempfile
import subprocess
import docker
from typing import List, Dict, Any

# --- Tool 1: Code Executor ---
def execute_code(code: str, input_data: str = None, timeout: int = 5) -> Dict[str, Any]:
    """Execute Python code and optionally pass standard input."""
    with tempfile.TemporaryDirectory() as temp_dir:
        code_path = os.path.join(temp_dir, "solution.py")
        with open(code_path, "w", encoding="utf-8") as f:
            f.write(code)
            
        try:
            result = subprocess.run(
                ["python", code_path],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=temp_dir
            )
            # Return stdout if successful, otherwise stderr
            output_text = result.stdout if result.returncode == 0 else result.stderr
            return {
                "status": "success" if result.returncode == 0 else "error",
                "output": output_text,
                "exit_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"status": "error", "output": "Execution timed out.", "exit_code": -1}
        except Exception as e:
            return {"status": "error", "output": str(e), "exit_code": -1}

# --- Tool 2: Test Runner ---
def run_tests(code: str, test_cases: List[str]) -> Dict[str, Any]:
    """Run pytest on the provided code and test cases."""
    with tempfile.TemporaryDirectory() as temp_dir:
        code_path = os.path.join(temp_dir, "solution.py")
        test_path = os.path.join(temp_dir, "test_solution.py")
        
        with open(code_path, "w") as f:
            f.write(code)
            
        with open(test_path, "w") as f:
            f.write("from solution import *\n")
            for tc in test_cases:
                f.write(f"{tc}\n")
                
        try:
            result = subprocess.run(
                ["pytest", test_path, "--json-report"], 
                capture_output=True, 
                text=True,
                cwd=temp_dir
            )
            return {
                "status": "success" if result.returncode == 0 else "failed",
                "output": result.stdout,
                "error": result.stderr
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

# --- Tool 3: Linter ---
def run_linter(code: str) -> Dict[str, Any]:
    """Run flake8 linter on the provided code."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as temp_file:
        temp_file.write(code)
        temp_path = temp_file.name
        
    try:
        result = subprocess.run(
            ["flake8", temp_path],
            capture_output=True,
            text=True
        )
        os.unlink(temp_path)
        return {
            "issues_found": result.returncode != 0,
            "report": result.stdout
        }
    except Exception as e:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        return {"error": str(e)}

# --- Tool 4: Plagiarism Checker ---
def check_plagiarism(code: str, reference_codes: List[str]) -> Dict[str, Any]:
    """
    Check for plagiarism using simple cosine similarity of embeddings.
    (In production, might use MOSS or more robust AST comparison).
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    
    if not reference_codes:
        return {"max_similarity": 0.0, "is_plagiarized": False}
        
    corpus = [code] + reference_codes
    vectorizer = TfidfVectorizer().fit_transform(corpus)
    vectors = vectorizer.toarray()
    
    # Compare code (index 0) with references (index 1 to N)
    similarities = cosine_similarity([vectors[0]], vectors[1:])[0]
    max_sim = max(similarities)
    
    return {
        "max_similarity": float(max_sim),
        "is_plagiarized": bool(max_sim > 0.85) # Threshold 85%
    }
