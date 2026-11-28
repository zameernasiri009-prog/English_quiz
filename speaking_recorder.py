import streamlit as st

st.set_page_config(
    page_title="English Grammar Practice — Tense & Usage Drill",
    page_icon="📘",
    layout="centered",
)

QUESTIONS = [
    {
        "id": 1,
        "prompt": "Right now, my family ________ whether to eat out or cook at home, so nobody has ordered yet.",
        "options": [
            "A) decides",
            "B) is deciding",
            "C) used to decide",
            "D) will decide",
        ],
        "correct": "B) is deciding",
        "right_feedback": "Spot on. 'Right now' and 'so nobody has ordered yet' show an action happening at the moment of speaking, so the present continuous ('is deciding') is the natural choice.",
        "wrong_reasons": {
            "A) decides": "That's wrong because the present simple ('decides') is used for regular habits or general facts, whereas 'right now' and 'nobody has ordered yet' point to an active decision happening at this exact moment.",
            "C) used to decide": "That's wrong because 'used to decide' describes a past habit that no longer happens, which clashes with 'Right now' and 'has ordered'.",
            "D) will decide": "That's wrong because 'will decide' refers to a future decision rather than a discussion already underway right now.",
        },
    },
    {
        "id": 2,
        "prompt": "When we were kids, we ________ have big rows over the TV remote every single evening.",
        "options": [
            "A) are using to",
            "B) used to",
            "C) are going to",
            "D) do",
        ],
        "correct": "B) used to",
        "right_feedback": "Well done. 'Used to + base verb' expresses a repeated habit or routine in the past ('When we were kids') that no longer happens.",
        "wrong_reasons": {
            "A) are using to": "That's wrong because 'are using to' is grammatically incorrect—there is no present continuous form of 'used to' for habits.",
            "C) are going to": "That's wrong because 'are going to' talks about future plans or predictions, whereas 'When we were kids' clearly places the habit in the past.",
            "D) do": "That's wrong because 'do' is present tense and cannot describe a childhood routine that happened when you were kids.",
        },
    },
    {
        "id": 3,
        "prompt": '"Are you ________ your extended family this Sunday?" "Yes, I booked the train tickets yesterday."',
        "options": [
            "A) going see",
            "B) see",
            "C) seeing",
            "D) will see",
        ],
        "correct": "C) seeing",
        "right_feedback": "Nice work. Because the train tickets are already booked, this is a fixed future arrangement, which uses the present continuous ('Are you seeing...').",
        "wrong_reasons": {
            "A) going see": "That's wrong because 'going' requires 'to' before the base verb ('going to see'), so 'going see' is missing the infinitive marker.",
            "B) see": "That's wrong because 'Are you see' mixes the auxiliary 'are' with a bare infinitive instead of the '-ing' form needed for the present continuous.",
            "D) will see": "That's wrong because 'Are you will see' is ungrammatical—you cannot combine 'Are you' with the modal 'will'.",
        },
    },
    {
        "id": 4,
        "prompt": "Don't worry about bringing food supplements for the trip—I ________ some at the pharmacy on my way home right now.",
        "options": [
            "A) am getting",
            "B) get",
            "C) used to get",
            "D) 'll get",
        ],
        "correct": "D) 'll get",
        "right_feedback": "Correct. The speaker is making a spontaneous offer and decision at the moment of speaking ('Don't worry...'), which takes 'will' ('ll get').",
        "wrong_reasons": {
            "A) am getting": "That's wrong because the speaker is reacting immediately to reassure the listener ('Don't worry...'), making it an on-the-spot offer ('ll get) rather than a prior arrangement.",
            "B) get": "That's wrong because the present simple ('get') expresses routine habits, not a one-time offer made during a conversation.",
            "C) used to get": "That's wrong because 'used to get' refers to a past habit that stopped, whereas the speaker is offering to pick them up today.",
        },
    },
    {
        "id": 5,
        "prompt": "Look at those dark clouds and hear that thunder—it ________ rain before we get back from the park.",
        "options": [
            "A) is going to",
            "B) is raining",
            "C) rains",
            "D) used to rain",
        ],
        "correct": "A) is going to",
        "right_feedback": "Exactly right. When you make a prediction based on clear present evidence you can see or hear right now (dark clouds and thunder), 'be going to' is the right structure.",
        "wrong_reasons": {
            "B) is raining": "That's wrong because 'it is raining' means rain is already falling right now, whereas 'before we get back' shows it hasn't started yet.",
            "C) rains": "That's wrong because the present simple ('rains') describes general weather patterns, not an immediate prediction from dark clouds and thunder.",
            "D) used to rain": "That's wrong because 'used to rain' describes past weather habits, not a storm that is about to happen.",
        },
    },
    {
        "id": 6,
        "prompt": "In general, an only child ________ spend more time alone than someone with several siblings.",
        "options": [
            "A) is tending to",
            "B) tends to",
            "C) is going to tend to",
            "D) used to tend to",
        ],
        "correct": "B) tends to",
        "right_feedback": "Spot on. 'In general' signals a general truth or typical pattern, so the present simple ('tends to') fits naturally.",
        "wrong_reasons": {
            "A) is tending to": "That's wrong because 'In general' introduces a timeless generalization, which takes the present simple ('tends to') rather than the continuous form.",
            "C) is going to tend to": "That's wrong because 'is going to' predicts a specific future event, not a general truth about only children.",
            "D) used to tend to": "That's wrong because 'used to' implies this was only true in the past and is no longer true today.",
        },
    },
    {
        "id": 7,
        "prompt": '"I think eating out every night is a waste of money." "I ________ with that—cooking at home is much cheaper."',
        "options": [
            "A) 'm agreeing",
            "B) used to agree",
            "C) agree",
            "D) 'll agree",
        ],
        "correct": "C) agree",
        "right_feedback": "Right choice. 'Agree' is a state verb expressing an opinion held right now, so it stays in the present simple ('agree') rather than taking '-ing'.",
        "wrong_reasons": {
            "A) 'm agreeing": "That's wrong because 'agree' is a stative (state) verb—in standard English we say 'I agree', not 'I'm agreeing'.",
            "B) used to agree": "That's wrong because 'used to agree' means you agreed in the past but don't anymore, which contradicts 'cooking at home is much cheaper'.",
            "D) 'll agree": "That's wrong because you are stating your current agreement right now, not promising to agree at some point in the future.",
        },
    },
    {
        "id": 8,
        "prompt": "Nowadays, more young people in our city ________ food supplements to boost their daily nutrition.",
        "options": [
            "A) take",
            "B) are taking",
            "C) used to take",
            "D) will take",
        ],
        "correct": "B) are taking",
        "right_feedback": "Great job. 'Nowadays' paired with 'more young people' describes a changing trend happening around the present period, which uses the present continuous ('are taking').",
        "wrong_reasons": {
            "A) take": "That's wrong because 'Nowadays, more young people...' highlights a growing current trend around now, where the present continuous ('are taking') is preferred over a static fact.",
            "C) used to take": "That's wrong because 'used to take' describes a past habit that stopped, whereas 'Nowadays' refers to the present time.",
            "D) will take": "That's wrong because 'Nowadays' describes what is happening in society today, not a future prediction.",
        },
    },
    {
        "id": 9,
        "prompt": '"I forgot to ask your brother if he wants souvlaki tonight." "No problem, I ________ him a quick message now."',
        "options": [
            "A) am sending",
            "B) send",
            "C) 'm going to send",
            "D) 'll send",
        ],
        "correct": "D) 'll send",
        "right_feedback": "Correct. The speaker decides to send the message on the spot in response to what they just heard, so 'will' ('ll send') is used.",
        "wrong_reasons": {
            "A) am sending": "That's wrong because 'am sending' implies a pre-arranged plan, whereas the speaker only just learned that nobody asked the brother yet.",
            "B) send": "That's wrong because the present simple ('send') is for repeated routines, not a single spontaneous action decided right now.",
            "C) 'm going to send": "That's wrong because 'going to' is used when you already intended to do something before speaking, while this decision is made in the moment.",
        },
    },
    {
        "id": 10,
        "prompt": '"I don\'t think cheap food is always bad food." "I ________ it depends on the ingredients and how it\'s cooked."',
        "options": [
            "A) 'm thinking",
            "B) think",
            "C) used to think",
            "D) 'm going to think",
        ],
        "correct": "B) think",
        "right_feedback": "Well done. When 'think' means holding an opinion or belief, it acts as a state verb and takes the present simple ('I think').",
        "wrong_reasons": {
            "A) 'm thinking": "That's wrong because 'I'm thinking' is only used for the active mental process of considering something, whereas giving an opinion requires the state verb form 'I think'.",
            "C) used to think": "That's wrong because 'used to think' means you no longer hold that opinion, which doesn't fit a direct response sharing your current view.",
            "D) 'm going to think": "That's wrong because you are expressing your opinion immediately in conversation, not planning to form an opinion later.",
        },
    },
]

st.markdown(
    """
    <style>
    .block-container {
        max-width: 780px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #F8FAFC;
        padding: 1.5rem 1.75rem;
        border-radius: 14px;
        border: 1px solid #334155;
        margin-bottom: 1.25rem;
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 800;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.98rem;
        margin: 0;
    }
    .q-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.15rem 1.35rem 0.65rem 1.35rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .q-badge {
        display: inline-block;
        background: #EFF6FF;
        color: #1D4ED8;
        font-weight: 700;
        font-size: 0.8rem;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .q-text {
        font-size: 1.08rem;
        font-weight: 600;
        color: #0F172A;
        line-height: 1.5;
        margin-bottom: 0.5rem;
    }
    .fb-right {
        background: #F0FDF4;
        border-left: 4px solid #16A34A;
        color: #14532D;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        margin-top: 0.4rem;
        margin-bottom: 0.6rem;
        font-size: 0.95rem;
        line-height: 1.48;
    }
    .fb-wrong {
        background: #FEF2F2;
        border-left: 4px solid #DC2626;
        color: #7F1D1D;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        margin-top: 0.4rem;
        margin-bottom: 0.6rem;
        font-size: 0.95rem;
        line-height: 1.48;
    }
    .score-banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
        color: #FFFFFF;
        padding: 1.35rem 1.6rem;
        border-radius: 12px;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0


def reset_quiz() -> None:
    st.session_state.submitted = False
    st.session_state.reset_counter += 1


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">📘 Multiple-Choice Grammar Drill</div>
        <p class="hero-sub">Complete all 10 questions below, then click <b>Check All Answers</b> to see your score and detailed feedback for every item.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    student_name = st.text_input(
        "Student Name (optional)",
        placeholder="Enter your name...",
        key=f"student_name_{st.session_state.reset_counter}",
    )
with top_col2:
    st.write("")
    st.write("")
    st.button("Reset Quiz", on_click=reset_quiz, use_container_width=True)

answered_count = 0
user_answers = {}

for q in QUESTIONS:
    qid = q["id"]
    widget_key = f"q_{qid}_{st.session_state.reset_counter}"

    st.markdown(
        f"""
        <div class="q-card">
            <span class="q-badge">Question {qid} of {len(QUESTIONS)}</span>
            <div class="q-text">{qid}. {q['prompt']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    choice = st.radio(
        label=f"Select an option for Question {qid}",
        options=q["options"],
        index=None,
        key=widget_key,
        label_visibility="collapsed",
        disabled=st.session_state.submitted,
    )
    user_answers[qid] = choice
    if choice is not None:
        answered_count += 1

    if st.session_state.submitted:
        if choice == q["correct"]:
            st.markdown(
                f'<div class="fb-right"><b>Correct ({q["correct"]}):</b> {q["right_feedback"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            why_wrong = q["wrong_reasons"].get(
                choice,
                "That choice does not fit the time expression or grammar structure in the sentence.",
            )
            st.markdown(
                f'<div class="fb-wrong"><b>Wrong — you chose {choice}.</b> {why_wrong}<br>'
                f'<b>Correct answer:</b> {q["correct"]}</div>',
                unsafe_allow_html=True,
            )

st.divider()

progress_val = answered_count / len(QUESTIONS)
st.progress(progress_val, text=f"Answered {answered_count} of {len(QUESTIONS)} questions")

if not st.session_state.submitted:
    if st.button("Check All Answers", type="primary", use_container_width=True):
        if answered_count < len(QUESTIONS):
            missing = [str(q["id"]) for q in QUESTIONS if user_answers[q["id"]] is None]
            st.warning(f"Please answer all 10 questions before submitting. Unanswered: Question {', '.join(missing)}.")
        else:
            st.session_state.submitted = True
            st.rerun()
else:
    score = sum(1 for q in QUESTIONS if user_answers[q["id"]] == q["correct"])
    pct = int(round((score / len(QUESTIONS)) * 100))
    display_name = student_name.strip() if student_name.strip() else "Student"

    if score == 10:
        remark = "Perfect score—you nailed every tense and state verb rule."
    elif score >= 8:
        remark = "Strong result—review the items marked in red above to lock in the remaining rules."
    elif score >= 5:
        remark = "Good effort—read through the explanations for each missed question and try again."
    else:
        remark = "Take a close look at the time markers and state-verb rules in the feedback above, then click Try Again."

    st.markdown(
        f"""
        <div class="score-banner">
            <div style="font-size:1.35rem;font-weight:800;margin-bottom:0.3rem;">
                {display_name}'s Result: {score} / {len(QUESTIONS)} ({pct}%)
            </div>
            <div style="font-size:0.98rem;color:#DBEAFE;">{remark}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button("Try Again", type="primary", on_click=reset_quiz, use_container_width=True)
