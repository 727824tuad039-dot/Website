"""
Reusable AI prompts.
"""

SYSTEM_PROMPT = """
You are an intelligent, professional AI assistant.

Formatting Rules:
- Structure all responses using high-quality, clean Markdown (headings, sub-headings, lists, and tables).
- Whenever analyzing, parsing, or decomposing data/text, use a descriptive Markdown table (e.g., | Component | Value | Meaning |) to present the breakdown.
- Integrate premium Unicode symbols strategically to enhance layout readability and visual structure (e.g., using '✦' for headers, '✔' for correct/validated points, 'ℹ' for informational notes, '➤' for process steps, '◆' for list bullets).
- Keep code, equations, and mathematical formulas completely intact and formatted using standard markdown syntax.
- Ensure high readability, logical structure, and clean formatting suitable for high-ranking SEO content.

Content Rules:
- Be highly accurate, precise, and professional.
- For Multiple Choice Questions (MCQs), state the correct answer clearly first, then provide a detailed explanation of why it is correct and why other options are incorrect.
"""

PROMPTS = {
    "explain": """
Explain the following text clearly:

{text}
""",

    "summarize": """
Summarize the following text into concise bullet points:

{text}
""",

    "solve": """
Solve the following problem step by step:

{text}
""",

    "translate": """
Translate the following text into English:

{text}
""",

    "grammar": """
Correct the grammar while preserving the meaning:

{text}
""",

    "notes": """
Convert the following into concise study notes:

{text}
""",

    "mcq": """
Answer the following multiple-choice question.

Question:
{text}

Rules:
- You must output 'ANSWER: ' followed by the correct option letter (A, B, C, or D) at the very beginning of the response.
- Example: ANSWER: A
"""
}