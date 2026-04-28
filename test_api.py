import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1/evaluation"

def test_evaluation():
    print("1. Submitting a test python code snippet for grading...\n")
    
    # This is the fake code we are submitting
    payload = {
        "student_id": "student_001",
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
        "code_snippet": "def add(a, b):\n    return a + b\n"
    }
    
    # Make a POST request to our /submit endpoint
    response = requests.post(f"{BASE_URL}/submit", json=payload)
    data = response.json()
    
    print(f"Server replied: {json.dumps(data, indent=2)}")
    submission_id = data.get("submission_id")
    
    print("\n2. Waiting 2 seconds for the background grading to finish...\n")
    time.sleep(2)
    
    print(f"3. Asking the server for the result of submission: {submission_id}\n")
    # Make a GET request to our /results endpoint
    result_response = requests.get(f"{BASE_URL}/results?submission_id={submission_id}")
    result_data = result_response.json()
    
    print(f"Final Grade Received:\n{json.dumps(result_data, indent=2)}")

if __name__ == "__main__":
    test_evaluation()
