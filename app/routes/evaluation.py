"""
Evaluation endpoints: POST /submit, GET /results, GET /report.
"""
import uuid
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field

# In a real application, these would be injected or imported from app modules
# from app.evaluation.engine import EvaluationEngine
# from app.rag.retriever import RAGRetriever

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])

class SubmissionRequest(BaseModel):
    """Payload for submitting code for evaluation."""
    student_id: str = Field(..., description="Unique ID of the student")
    exam_id: str = Field(..., description="Unique ID of the exam/rubric")
    problem_statement: str = Field(..., description="The problem statement to evaluate against")
    code_snippet: str = Field(..., description="The code submitted by the student")

class RunRequest(BaseModel):
    """Payload for testing code execution with custom input."""
    code_snippet: str
    input_data: Optional[str] = None

class RunResponse(BaseModel):
    """Response from testing code execution."""
    status: str
    output: str
    exit_code: int

class EvaluationResponse(BaseModel):
    """Response returned upon successful submission."""
    submission_id: str
    status: str
    message: str

class EvaluationScore(BaseModel):
    """Detailed score model."""
    correctness: float = Field(..., ge=0.0, le=10.0)
    code_quality: float = Field(..., ge=0.0, le=10.0)
    complexity: float = Field(..., ge=0.0, le=10.0)
    feedback: str

class ResultResponse(BaseModel):
    """Payload for retrieving a result."""
    submission_id: str
    status: str
    score: Optional[EvaluationScore] = None

# Mock database to store submission status and results
# In production, use a proper database (e.g., PostgreSQL, MongoDB)
_mock_db: Dict[str, Dict[str, Any]] = {}

import re
import ast
import json

def construct_driver_code(code_snippet: str) -> str:
    """Appends driver code to the user's snippet to call their function with parsed stdin."""
    func_name = None
    try:
        tree = ast.parse(code_snippet)
        for node in reversed(tree.body):
            if isinstance(node, ast.FunctionDef):
                func_name = node.name
                break
    except:
        pass
        
    if not func_name:
        return code_snippet
        
    driver = f"""

# --- Driver Code ---
import sys
import ast
import json

def _run_driver():
    input_str = sys.stdin.read().strip()
    if not input_str:
        return
        
    args = []
    kwargs = {{}}
    
    # Split on commas that are not inside brackets/braces (naive approach for leetcode inputs)
    # A better way is to split by commas but we can just use a simple heuristic
    parts = [p.strip() for p in input_str.split(',')]
    
    # Actually, a better parsing for `a = 1, b = 2` or `nums = [1,2], target = 3`:
    # Just try to parse the entire input if it's a single value
    if '=' not in input_str:
        try:
            args.append(json.loads(input_str))
        except:
            args.append(input_str)
    else:
        # Reconstruct parts handling commas inside lists
        real_parts = []
        curr = ""
        brackets = 0
        for char in input_str:
            if char in '[{{(': brackets += 1
            elif char in ']}})': brackets -= 1
            if char == ',' and brackets == 0:
                real_parts.append(curr.strip())
                curr = ""
            else:
                curr += char
        if curr:
            real_parts.append(curr.strip())
            
        for part in real_parts:
            if '=' in part:
                k, v = part.split('=', 1)
                k = k.strip()
                v = v.strip()
                try:
                    kwargs[k] = json.loads(v)
                except:
                    try:
                        kwargs[k] = ast.literal_eval(v)
                    except:
                        kwargs[k] = v
            else:
                try:
                    args.append(json.loads(part))
                except:
                    args.append(part)

    try:
        if kwargs:
            res = {func_name}(**kwargs)
        else:
            res = {func_name}(*args)
            
        if isinstance(res, bool):
            print(str(res).lower())
        else:
            out = json.dumps(res)
            print(out.replace(" ", ""))
    except Exception as e:
        print(f"Error: {{e}}")

if __name__ == '__main__':
    _run_driver()
"""
    return code_snippet + driver

def process_evaluation_task(submission_id: str, request: SubmissionRequest) -> None:
    """
    Background task to process the evaluation.
    This integrates RAG, MCP tools, and the Evaluation Engine.
    """
    try:
        # 1. Retrieve RAG context (rubric, reference solutions)
        # context = retriever.get_context(request.exam_id)
        
        # 2. Run MCP tools (code_executor, linter, test_runner)
        from app.mcp.tools import execute_code, run_linter
        linter_result = run_linter(request.code_snippet)
        
        # Extract test cases from problem statement like LeetCode
        pattern = r"Input:\s*(.*?)\s*Output:\s*(.*?)(?=\n\s*(?:Example|Explanation|Constraints|Input:|$))"
        matches = re.findall(pattern, request.problem_statement, re.IGNORECASE | re.DOTALL)
        
        test_cases = []
        for m in matches:
            test_cases.append({"input": m[0].strip(), "expected": m[1].strip()})
            
        execution_results = []
        if not test_cases:
            # Fallback if no test cases found in the problem statement
            res = execute_code(request.code_snippet)
            execution_results.append({
                "test_case": "No explicit test cases found in problem statement",
                "result": res,
                "passed": res.get("exit_code") == 0
            })
        else:
            for tc in test_cases:
                # Sanitize input (handle literal \n if they pasted it)
                inp_data = tc["input"].replace("\\n", "\n")
                
                # Append driver code to properly call the function
                driver_code = construct_driver_code(request.code_snippet)
                
                res = execute_code(driver_code, input_data=inp_data)
                
                out_str = res.get("output", "").strip()
                
                # Normalize expected output
                expected_norm = tc["expected"].replace(" ", "").replace('"', "")
                out_norm = out_str.replace(" ", "").replace('"', "")
                
                passed = (res.get("exit_code") == 0 and out_norm == expected_norm)
                
                # For more informative debugging
                res["output"] = out_str
                
                execution_results.append({
                    "test_case": tc,
                    "result": res,
                    "passed": passed
                })

        tool_results = {
            "linter": linter_result,
            "test_runner": execution_results
        }
        
        # 3. Evaluate using LLM engine
        from app.evaluation.engine import EvaluationEngine
        engine = EvaluationEngine()
        score = engine.evaluate(
            context=[request.problem_statement],
            tool_results=tool_results,
            code_snippet=request.code_snippet
        )
        
        _mock_db[submission_id]["status"] = "completed"
        _mock_db[submission_id]["result"] = score
    except Exception as e:
        _mock_db[submission_id]["status"] = "failed"
        _mock_db[submission_id]["error"] = str(e)


@router.post("/submit", response_model=EvaluationResponse)
async def submit_exam(request: SubmissionRequest, background_tasks: BackgroundTasks) -> EvaluationResponse:
    """
    Submit a code snippet for evaluation.
    Triggers a background task to process the submission via RAG + MCP + LLM.
    """
    submission_id = str(uuid.uuid4())
    _mock_db[submission_id] = {
        "status": "processing",
        "request": request.model_dump()
    }
    
    # Process asynchronously
    background_tasks.add_task(process_evaluation_task, submission_id, request)
    
    return EvaluationResponse(
        submission_id=submission_id,
        status="processing",
        message="Submission received and is being evaluated."
    )

@router.post("/run", response_model=RunResponse)
async def run_code(request: RunRequest) -> RunResponse:
    """
    Synchronously run the provided code snippet with optional standard input.
    """
    from app.mcp.tools import execute_code
    result = execute_code(request.code_snippet, request.input_data)
    return RunResponse(
        status=result.get("status", "error"),
        output=result.get("output", ""),
        exit_code=result.get("exit_code", -1)
    )

@router.get("/results", response_model=ResultResponse)
async def get_results(submission_id: str) -> ResultResponse:
    """
    Retrieve the evaluation results for a given submission ID.
    """
    if submission_id not in _mock_db:
        raise HTTPException(status_code=404, detail="Submission not found")
        
    record = _mock_db[submission_id]
    return ResultResponse(
        submission_id=submission_id,
        status=record.get("status", "unknown"),
        score=record.get("result")
    )

@router.get("/report")
async def get_report(exam_id: str) -> Dict[str, Any]:
    """
    Generate an aggregated report for a specific exam.
    Returns average scores, common issues, etc.
    """
    # Mock aggregation logic
    completed_submissions = [
        v for v in _mock_db.values()
        if v.get("status") == "completed" and v.get("request", {}).get("exam_id") == exam_id
    ]
    
    if not completed_submissions:
        return {"exam_id": exam_id, "message": "No completed submissions found for this exam."}
        
    total_correctness = sum(v["result"].correctness for v in completed_submissions)
    avg_correctness = total_correctness / len(completed_submissions)
    
    return {
        "exam_id": exam_id,
        "total_submissions": len(completed_submissions),
        "average_correctness": avg_correctness,
        "status": "success"
    }
