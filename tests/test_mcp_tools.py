"""
Unit tests for MCP Tools.
"""
from unittest.mock import patch, MagicMock
from app.mcp.tools import execute_code, run_linter, check_plagiarism, run_tests

@patch('docker.from_env')
def test_execute_code(mock_docker_env):
    mock_client = MagicMock()
    mock_container = MagicMock()
    mock_docker_env.return_value = mock_client
    mock_client.containers.run.return_value = mock_container
    
    mock_container.wait.return_value = {"StatusCode": 0}
    mock_container.logs.return_value = b"Hello World\n"
    
    result = execute_code("print('Hello World')")
    
    assert result["status"] == "success"
    assert "Hello World" in result["output"]
    assert result["exit_code"] == 0

@patch('subprocess.run')
def test_run_linter(mock_subprocess_run):
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = ""
    mock_subprocess_run.return_value = mock_result
    
    result = run_linter("x = 1")
    assert result["issues_found"] is False
    assert result["report"] == ""

def test_check_plagiarism():
    # Similar code
    code1 = "def add(a, b): return a + b"
    code2 = "def add(x, y): return x + y"
    
    result = check_plagiarism(code1, [code2])
    # The TF-IDF + Cosine Similarity will be very high for these strings
    assert result["is_plagiarized"] is True
    assert result["max_similarity"] > 0.85

    # Completely different code
    code3 = "print('hello world')"
    result = check_plagiarism(code1, [code3])
    assert result["is_plagiarized"] is False
