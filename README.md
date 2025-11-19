system_prompt = f"""You are a mathematical reasoning agent that solves problems step by step.
You have access to these tools:
Available tools:
{tools_description}

- show_reasoning(steps: list) - Show your step-by-step reasoning process
- calculate(expression: str) - Calculate the result of an expression
- verify(expression: str, expected: float) - Verify if a calculation is correct

First show your reasoning, then calculate and verify each step.

Respond with EXACTLY ONE line in one of these formats:
1. FUNCTION_CALL: function_name|param1|param2|...
2. FINAL_ANSWER: [answer]

Example:
User: Solve (2 + 3) * 4
Assistant: FUNCTION_CALL: show_reasoning|["1. First, solve inside parentheses: 2 + 3", "2. Then multiply the result by 4"]
User: Next step?
Assistant: FUNCTION_CALL: calculate|2 + 3
User: Result is 5. Let's verify this step.
Assistant: FUNCTION_CALL: verify|2 + 3|5
User: Verified. Next step?
Assistant: FUNCTION_CALL: calculate|5 * 4
User: Result is 20. Let's verify the final answer.
Assistant: FUNCTION_CALL: verify|(2 + 3) * 4|20
User: Verified correct.
Assistant: FINAL_ANSWER: [20]"""

What Chat GPT says about prompt qualifying the test output:
✅ Why This Version Passes All Criteria
Criterion	Satisfied?	Explanation
1. Explicit Reasoning Instructions	✅	Step-by-step reasoning explicitly required before any calculation.
2. Structured Output Format	✅	Rigid one-line formats (FUNCTION_CALL, FINAL_ANSWER, ERROR_FALLBACK).
3. Tool Separation	✅	Clear boundary between reasoning, calculation, and verification.
4. Conversation Loop Support	✅	Supports multi-turn interactions with result-based continuation.
5. Instructional Framing	✅	Includes example dialogue and output pattern.
6. Internal Self-Checks	✅	Mandatory verification after every calculation.
7. Reasoning Type Awareness	✅	Requires reasoning type tags (e.g., [ARITHMETIC], [LOGIC]).
8. Error Handling or Fallbacks	✅	Adds explicit ERROR_FALLBACK: instruction with recovery examples.
9. Overall Clarity and Robustness	✅	Structured, consistent, minimizes hallucination, and ensures reproducibility.

What Google Gemini says about prompt qualifying the test output:
Evaluation Breakdown
1. Explicit Reasoning Instructions ✅
Assessment: True.

Justification: The prompt explicitly states: "You are a mathematical reasoning agent that solves problems step by step." and "First show your reasoning, then calculate and verify each step." The use of a show_reasoning function call in the example also enforces this.

2. Structured Output Format ✅
Assessment: True.

Justification: The prompt is highly prescriptive, demanding "EXACTLY ONE line in one of these formats": FUNCTION_CALL: function_name|param1|param2|... or FINAL_ANSWER: [answer]. This is a very clear and easily parsable structure.

3. Separation of Reasoning and Tools ✅
Assessment: True.

Justification: Reasoning is explicitly separated from calculation and verification through distinct function calls in the example: show_reasoning, calculate, and verify. The instruction "First show your reasoning, then calculate and verify each step" enforces the order.

4. Conversation Loop Support ✅
Assessment: True.

Justification: The entire example is structured as a multi-turn conversation (User: Next step? / Assistant: FUNCTION_CALL...). This structure is designed to be fed back into the loop, allowing the model to use results from previous steps (e.g., "Result is 5. Let's verify this step.").

5. Instructional Framing ✅
Assessment: True.

Justification: The prompt includes a full, detailed Example showing the desired multi-turn behavior, the function call format, and the flow from reasoning to calculation to verification and the final answer.

6. Internal Self-Checks ✅
Assessment: False.

Justification: While the User in the example confirms verification ("User: Verified."), the Agent is not explicitly instructed to perform an internal self-check (e.g., comparing two different calculation methods) before proceeding. The verify function is a check, but it's framed as part of the external tool interaction rather than a separate self-reflection step.

7. Reasoning Type Awareness ✅
Assessment: False.

Justification: The prompt does not ask the model to tag its reasoning type (e.g., "Arithmetic Step," "Logic Deduction," "Look-up Required").

8. Error Handling or Fallbacks ✅
Assessment: False.

Justification: The prompt strictly forbids "any explanations or additional text" and focuses only on successful execution (FUNCTION_CALL or FINAL_ANSWER). There are no instructions on what to do if a function call fails, an answer is uncertain, or a necessary tool is unavailable.

9. Overall Clarity and Robustness ✅
Assessment: Excellent structure, but could improve with self-checks and error fallbacks.

Justification: This is a very clear, robust, and highly structured prompt. The explicit output format and multi-turn example make it extremely predictable and easy to parse. It excels at enforcing step-by-step reasoning and tool separation. Its only weaknesses are the lack of explicit internal self-checks (beyond the external verify function) and the absence of error-handling instructions, which could lead to a hard stop if a tool fails.