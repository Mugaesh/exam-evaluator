import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1/evaluation"

def test_evaluation():
    print("1. Submitting a FAILING test python code snippet for grading...\n")
    
    payload = {
        "student_id": "student_002",
        "exam_id": "python_basics_101",
        "problem_statement": """
Given two numbers a and b, return their sum.

Example 1:
Input: a = 1, b = 2
Output: 3

Example 2:
Input: a = 5, b = -2
Output: 3
""",
        "code_snippet": "def add(a, b):\n    return a - b\n"
    }
    
    response = requests.post(f"{BASE_URL}/submit", json=payload)
    data = response.json()
    submission_id = data.get("submission_id")
    time.sleep(2)
    
    result_response = requests.get(f"{BASE_URL}/results?submission_id={submission_id}")
    result_data = result_response.json()
    print(json.dumps(result_data, indent=2))

if __name__ == "__main__":
    test_evaluation()
