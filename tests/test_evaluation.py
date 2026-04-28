"""
Unit tests for the Evaluation Engine.
"""
from app.evaluation.engine import EvaluationEngine

def test_evaluation_engine_good_code():
    engine = EvaluationEngine()
    
    context = ["Code should be efficient."]
    tool_results = {
        "linter": {"issues_found": False},
        "test_runner": {"status": "success"},
        "plagiarism_checker": {"is_plagiarized": False}
    }
    code_snippet = "def my_func(): pass"
    
    score = engine.evaluate(context, tool_results, code_snippet)
    
    # Mock behavior expects high score
    assert score.correctness == 10.0
    assert score.code_quality == 9.5
    assert score.complexity == 8.0
    assert "Great job!" in score.feedback

def test_evaluation_engine_plagiarized():
    engine = EvaluationEngine()
    
    context = ["Code should be efficient."]
    tool_results = {
        "linter": {"issues_found": False},
        "test_runner": {"status": "success"},
        "plagiarism_checker": {"is_plagiarized": True}
    }
    code_snippet = "def my_func(): pass"
    
    score = engine.evaluate(context, tool_results, code_snippet)
    
    # Mock behavior expects 0
    assert score.correctness == 0.0
    assert "Plagiarism detected" in score.feedback
