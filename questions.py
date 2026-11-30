
import os
import streamlit as st
import google.generativeai as genai


# =====================================
# GEMINI API CONFIGURATION
# =====================================

MODEL_NAME = "gemini-2.5-flash"


def get_api_key():
    """Read Gemini API key from Streamlit Secrets."""

    api_key = None

    # Check Streamlit Secrets first
    try:
        api_key = (
            st.secrets.get("GOOGLE_API_KEY")
            or st.secrets.get("GEMINI_API_KEY")
        )
    except Exception:
        pass

    # Local development fallback
    if not api_key:
        api_key = (
            os.getenv("GOOGLE_API_KEY")
            or os.getenv("GEMINI_API_KEY")
        )

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Add GOOGLE_API_KEY to Streamlit Secrets."
        )

    return api_key


def get_model():
    """Create a configured Gemini model."""

    api_key = get_api_key()

    genai.configure(api_key=api_key)

    return genai.GenerativeModel(MODEL_NAME)


def generate_text(prompt):
    """Generate text using Gemini."""

    try:
        model = get_model()

        response = model.generate_content(prompt)

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    except Exception as e:
        raise RuntimeError(
            f"Gemini generation failed: {str(e)}"
        ) from e


# =====================================
# INTERVIEW QUESTION GENERATION
# =====================================

def generate_questions(
    skills,
    role="General Technical Interview",
    resume_text="",
    difficulty="Intermediate",
    count=10
):
    """
    Generate personalized interview questions.

    The original generate_questions(skills)
    call remains supported.
    """

    resume_context = (
        resume_text[:10000]
        if resume_text
        else "Resume information not provided."
    )

    prompt = f"""
    You are an experienced technical interviewer.

    Generate {count} personalized interview questions.

    CANDIDATE JOB ROLE:
    {role}

    CANDIDATE SKILLS:
    {skills}

    RESUME INFORMATION:
    {resume_context}

    DIFFICULTY:
    {difficulty}

    QUESTION REQUIREMENTS:

    1. Generate relevant technical questions.
    2. Include questions based on candidate skills.
    3. Ask about projects mentioned in the resume.
    4. Include practical real-world scenarios.
    5. Include problem-solving questions.
    6. Include HR and behavioural questions.
    7. Avoid duplicate questions.
    8. Adjust difficulty according to the selected level.

    Return only a numbered list of questions.
    Do not provide answers or explanations.
    """

    return generate_text(prompt)


# =====================================
# FOLLOW-UP QUESTION GENERATION
# =====================================

def generate_followup_question(
    question,
    answer,
    role="General Technical Interview",
    skills=None,
    resume_text="",
    difficulty="Intermediate"
):
    """
    Generate one intelligent follow-up question
    based on the candidate's previous answer.
    """

    prompt = f"""
    You are an intelligent AI technical interviewer.

    JOB ROLE:
    {role}

    CANDIDATE SKILLS:
    {skills or "Not provided"}

    RESUME CONTEXT:
    {resume_text[:4000] if resume_text else "Not provided"}

    PREVIOUS INTERVIEW QUESTION:
    {question}

    CANDIDATE'S ANSWER:
    {answer}

    DIFFICULTY:
    {difficulty}

    YOUR TASK:

    Generate exactly ONE relevant follow-up question.

    Rules:

    1. Analyze the candidate's answer.
    2. Ask deeper questions about their explanation.
    3. If the answer is incomplete, ask for clarification.
    4. If the answer is correct, increase the depth.
    5. Connect the question to the selected job role.
    6. Avoid repeating the previous question.
    7. Do not provide the answer.
    8. Keep the question natural and conversational.

    Return only the follow-up question.
    """

    return generate_text(prompt)


# =====================================
# INTERVIEW SUMMARY
# =====================================

def generate_interview_summary(history, role):
    """Generate an overall interview summary."""

    prompt = f"""
    You are a professional interview evaluator.

    JOB ROLE:
    {role}

    COMPLETE INTERVIEW HISTORY:
    {history}

    Prepare a report containing:

    1. Overall performance
    2. Technical knowledge
    3. Communication clarity
    4. Answer relevance
    5. Strengths
    6. Weaknesses
    7. Improvement suggestions
    8. Recommended topics to study

    Be fair and use evidence from the answers.
    Do not invent candidate achievements.
    """

    return generate_text(prompt)

def transcribe_audio(audio_bytes):
    """
    Convert recorded interview audio into text using Gemini.
    """

    try:
        model = get_model()

        prompt = """
        Transcribe the candidate's recorded interview answer
        accurately.

        Return only the spoken words.
        Do not summarize, correct or invent information.
        """

        audio_data = {
            "mime_type": "audio/wav",
            "data": audio_bytes
        }

        response = model.generate_content(
            [prompt, audio_data]
        )

        if not response.text:
            raise ValueError("No transcription returned.")

        return response.text.strip()

    except Exception as e:
        raise RuntimeError(
            f"Audio transcription failed: {str(e)}"
        ) from e
