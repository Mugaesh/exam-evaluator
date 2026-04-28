import re

text = """
Given a string s, find the length of the longest substring without duplicate characters.

Example 1:
Input: s = "abcabcbb"
Output: 3
Explanation: The answer is "abc", with the length of 3. Note that "bca" and "cab" are also correct answers.
"""

pattern = re.compile(r'Input:\s*(.*?)\s*Output:\s*(.*?)(?=\n\s*(?:Example|Explanation|Constraints|Input:|$))', re.IGNORECASE | re.DOTALL)
print(pattern.findall(text))
