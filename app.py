
import streamlit as st
import streamlit.components.v1 as components

from parser import extract_text
from skills import extract_skills

from questions import (
    generate_questions,
    generate_followup_question,
    generate_interview_summary,
    transcribe_audio
)

from evaluation import evaluate


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Voice Mock Interview",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 AI-Powered Virtual Mock Interview")

st.write(
    "Practice technical and HR interviews with an "
    "AI interviewer that speaks, listens and evaluates."
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "started": False,
    "questions": [],
    "question_index": 0,
    "current_question": "",
    "is_followup": False,
    "history": [],
    "report": "",
    "resume_text": "",
    "skills": [],
    "role": "",
    "difficulty": "Intermediate",
    "audio_attempt": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# AI VOICE OUTPUT
# ==========================================

def speak_question(question):

    import json

    safe_question = json.dumps(question)

    html = f"""
    <div style="font-family: sans-serif;">
        <button
            onclick='speak()'
            style="
                background:#16875d;
                color:white;
                padding:12px 20px;
                border:0;
                border-radius:8px;
                font-size:16px;
                cursor:pointer;
            ">
            🔊 Speak Question
        </button>

        <script>
        function speak() {{
            if (!window.speechSynthesis) {{
                alert("Speech synthesis is not supported.");
                return;
            }}

            window.speechSynthesis.cancel();

            const utterance = new SpeechSynthesisUtterance(
                {safe_question}
            );

            utterance.lang = "en-IN";
            utterance.rate = 0.95;

            window.speechSynthesis.speak(utterance);
        }}
        </script>
    </div>
    """

    components.html(html, height=55)


# ==========================================
# INTERVIEW SETUP
# ==========================================

if not st.session_state.started:

    st.header("Configure Your Interview")

    role = st.selectbox(
        "Select Job Role",
        [
            "AI/ML Engineer",
            "Machine Learning Engineer",
            "Data Scientist",
            "Python Developer",
            "Data Analyst",
            "Generative AI Engineer",
            "Software Developer",
            "Other"
        ]
    )

    if role == "Other":
        role = st.text_input("Enter your job role")

    difficulty = st.selectbox(
        "Select Difficulty",
        ["Beginner", "Intermediate", "Advanced"]
    )

    resume = st.file_uploader(
        "Upload Resume (PDF)",
        type=["pdf"]
    )

    resume_text = ""
    skills = []

    if resume is not None:

        try:
            resume_text = extract_text(resume)
            skills = extract_skills(resume_text)

            st.success("Resume uploaded successfully!")

            st.write("### Skills detected")
            st.write(skills or "No listed skills detected.")

        except Exception as e:
            st.error(f"Resume processing failed: {e}")

    if st.button(
        "🚀 Start AI Voice Interview",
        type="primary",
        use_container_width=True
    ):

        if not role or not role.strip():
            st.error("Please select a job role.")

        elif resume is None:
            st.warning(
                "You can continue without a resume, "
                "or upload one for personalized questions."
            )

        else:

            try:

                with st.spinner(
                    "Gemini is preparing your interview..."
                ):

                    questions = generate_questions(
                        skills=skills,
                        role=role,
                        resume_text=resume_text,
                        difficulty=difficulty,
                        count=5
                    )

                    if not questions:
                        raise ValueError(
                            "No questions were generated."
                        )

                st.session_state.questions = questions
                st.session_state.question_index = 0
                st.session_state.current_question = questions[0]
                st.session_state.is_followup = False
                st.session_state.history = []
                st.session_state.report = ""
                st.session_state.resume_text = resume_text
                st.session_state.skills = skills
                st.session_state.role = role
                st.session_state.difficulty = difficulty
                st.session_state.audio_attempt = 0
                st.session_state.started = True

                st.rerun()

            except Exception as e:
                st.error(f"Interview setup failed: {e}")


# ==========================================
# ACTIVE INTERVIEW
# ==========================================

if st.session_state.started:

    st.divider()

    st.header("Live AI Interview")

    total = len(st.session_state.questions)

    current = st.session_state.question_index + 1

    st.progress(
        current / total
    )

    st.caption(
        f"Main Question {current} of {total}"
    )

    if st.session_state.is_followup:
        st.info("🔄 AI-generated follow-up question")
    else:
        st.success("🎯 Main interview question")

    question = st.session_state.current_question

    st.subheader("🤖 AI Interviewer")

    st.markdown(f"### {question}")

    speak_question(question)

    st.divider()

    st.subheader("🎙️ Record Your Answer")

    st.write(
        "Allow microphone access, record your answer "
        "and submit it when you finish."
    )

    audio = st.audio_input(
        "Record your answer",
        key=f"answer_{st.session_state.audio_attempt}"
    )

    if audio:

        st.audio(audio)

        if st.button(
            "Submit Answer",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Transcribing and evaluating your answer..."
                ):

                    answer = transcribe_audio(
                        audio.getvalue()
                    )

                    if not answer.strip():
                        raise ValueError(
                            "No speech detected. Please try again."
                        )

                    evaluation = evaluate(
                        question,
                        answer,
                        role=st.session_state.role,
                        difficulty=st.session_state.difficulty
                    )

                    st.session_state.history.append({
                        "question": question,
                        "answer": answer,
                        "evaluation": evaluation
                    })

                    st.session_state.last_answer = answer
                    st.session_state.last_evaluation = evaluation

                    if not st.session_state.is_followup:

                        followup = generate_followup_question(
                            question=question,
                            answer=answer,
                            role=st.session_state.role,
                            skills=st.session_state.skills,
                            resume_text=st.session_state.resume_text,
                            difficulty=st.session_state.difficulty
                        )

                        st.session_state.current_question = followup
                        st.session_state.is_followup = True

                    else:

                        next_index = (
                            st.session_state.question_index + 1
                        )

                        if next_index < total:

                            st.session_state.question_index = next_index

                            st.session_state.current_question = (
                                st.session_state.questions[next_index]
                            )

                            st.session_state.is_followup = False

                        else:

                            st.session_state.report = (
                                generate_interview_summary(
                                    st.session_state.history,
                                    st.session_state.role
                                )
                            )

                    st.session_state.audio_attempt += 1

                    st.rerun()

            except Exception as e:
                st.error(f"Interview error: {e}")


    # ======================================
    # PREVIOUS ANSWER FEEDBACK
    # ======================================

    if "last_answer" in st.session_state:

        st.divider()

        st.subheader("Your Previous Answer")

        st.write(st.session_state.last_answer)

        st.subheader("AI Evaluation")

        st.markdown(
            st.session_state.last_evaluation
        )


    # ======================================
    # FINAL REPORT
    # ======================================

    if st.session_state.report:

        st.balloons()

        st.success("Interview completed!")

        st.header("🏆 Final Interview Report")

        st.markdown(
            st.session_state.report
        )

        st.download_button(
            "Download Interview Report",
            data=st.session_state.report,
            file_name="interview_report.txt",
            mime="text/plain"
        )

        if st.button("Start New Interview"):

            for key in list(st.session_state.keys()):
                del st.session_state[key]

            st.rerun()


    # ======================================
    # END INTERVIEW OPTION
    # ======================================

    if not st.session_state.report:

        if st.button("End Interview"):

            st.session_state.report = (
                generate_interview_summary(
                    st.session_state.history,
                    st.session_state.role
                )
            )

            st.rerun()
