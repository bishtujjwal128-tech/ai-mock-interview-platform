
import streamlit as st
import google.generativeai as genai
import os

def generate_questions(skills):

    try:
        # Read API key from Streamlit Secrets
        api_key = (
            st.secrets.get("GOOGLE_API_KEY")
            or st.secrets.get("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
            or os.getenv("GEMINI_API_KEY")
        )

        if not api_key:
            return "ERROR: Gemini API key not found. Check Streamlit Secrets."

        # Configure Gemini
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = f"""
        You are an expert technical interviewer.

        Generate 10 technical interview questions
        based on these candidate skills:

        {skills}

        Include:
        1. Basic questions
        2. Intermediate questions
        3. Advanced questions

        Return clear, numbered questions.
        """

        response = model.generate_content(prompt)

        if not response.text:
            return "ERROR: Gemini returned an empty response."

        return response.text

    except Exception as e:
        print("Gemini Error:", str(e))
        return f"ERROR generating questions: {str(e)}"
