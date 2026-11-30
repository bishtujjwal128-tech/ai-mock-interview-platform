
from questions import generate_text


def evaluate(
    question,
    answer,
    role="General Technical Interview",
    difficulty="Intermediate"
):
    """
    Evaluate a candidate's interview answer using Gemini.
    """

    if not answer or not answer.strip():
        return "No answer provided. Please try again."

    prompt = f"""
    You are an experienced technical interviewer
    and professional interview evaluator.

    JOB ROLE:
    {role}

    DIFFICULTY:
    {difficulty}

    INTERVIEW QUESTION:
    {question}

    CANDIDATE ANSWER:
    {answer}

    Evaluate the answer fairly.

    Give scores out of 10 for:

    1. Technical Correctness
    2. Relevance to the Question
    3. Completeness
    4. Communication Clarity

    Use these guidelines:
    - 0 means no useful answer.
    - 5 means partially correct.
    - 10 means accurate and complete.
    - Do not reward length alone.
    - Do not invent information about the candidate.

    Then provide:

    5. What the candidate did well.
    6. Missing or incorrect points.
    7. Specific improvement suggestions.
    8. A sample improved answer.

    Format the result clearly using headings.

    Be constructive, objective and professional.
    """

    try:
        result = generate_text(prompt)
        return result

    except Exception as e:
        raise RuntimeError(
            f"Answer evaluation failed: {str(e)}"
        ) from e


def evaluate_interview(history, role):
    """
    Evaluate the overall interview using conversation history.
    """

    prompt = f"""
    You are a professional technical interview evaluator.

    JOB ROLE:
    {role}

    COMPLETE INTERVIEW HISTORY:
    {history}

    Provide:

    1. Overall technical performance score out of 10.
    2. Communication score out of 10.
    3. Answer relevance score out of 10.
    4. Candidate strengths.
    5. Knowledge gaps.
    6. Improvement recommendations.
    7. Topics to study next.

    Base your evaluation on the actual answers.
    Do not invent achievements or experience.
    """

    try:
        return generate_text(prompt)

    except Exception as e:
        raise RuntimeError(
            f"Overall interview evaluation failed: {str(e)}"
        ) from e
