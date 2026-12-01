import streamlit as st

import database
from ai_engine import AIError
from assignment_solver import solve_images, solve_text
from chat_manager import chat
from config import validate_openai_config
from humanizer import humanize
from image_processor import validate_and_save
from pdf_generator import generate_pdf


st.set_page_config(
    page_title="ASSIGNMATE AI",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="expanded",
)

database.init_db()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');
    :root { --brand:#6558d9; --brand2:#8b7cf6; --ink:#172033; --muted:#697386; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background: radial-gradient(circle at 85% 5%, #ebe9ff 0, transparent 25%), #f8f9fc; }
    [data-testid="stSidebar"] { background:#fff; border-right:1px solid #edf0f5; }
    h1,h2,h3 { font-family:'Manrope',sans-serif; color:var(--ink); }
    .hero { min-height:390px; display:flex; align-items:center; border-radius:28px;
            background:linear-gradient(135deg,#675bd6 0%,#9384ef 58%,#bbaaf8 100%);
            color:white; padding:52px 58px; margin:8px 0 24px; overflow:hidden;
            box-shadow:0 18px 45px rgba(101,88,217,.18); }
    .hero h1 { color:white; font-size:54px; line-height:1.06; max-width:720px; margin-bottom:18px; }
    .hero p { font-size:18px; max-width:610px; opacity:.92; margin-bottom:25px; }
    .brand { font-family:'Manrope',sans-serif; font-weight:800; color:#5d52c9; font-size:21px; }
    .card { background:white; border:1px solid #edf0f5; border-radius:18px; padding:22px;
            box-shadow:0 7px 24px rgba(31,41,55,.055); height:100%; }
    .card h3 { margin-bottom:7px; }
    .card p { color:var(--muted); margin:0; }
    .badge { display:inline-block; background:#efedff; color:#5c50c5; border-radius:999px;
             padding:5px 10px; font-size:12px; font-weight:700; }
    .stButton>button { border-radius:10px; padding:.55rem 1rem; font-weight:700; }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea { border-radius:12px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def ensure_conversation():
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = database.create_conversation()


def download_buttons(label: str, content: str):
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            f"Download {label} as TXT",
            content,
            file_name=f"{label.lower().replace(' ', '-')}.txt",
            use_container_width=True,
        )
    with col2:
        try:
            pdf = generate_pdf(label, content)
            st.download_button(
                f"Download {label} as PDF",
                pdf,
                file_name=f"{label.lower().replace(' ', '-')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as exc:
            st.caption(f"PDF unavailable: {exc}")


def show_configuration_error():
    error = validate_openai_config()
    if error:
        st.warning(error)
        with st.expander("Setup instructions"):
            st.markdown(
                "Create a `.env` file in the project root or add the variable in your "
                "hosting provider's secrets settings:"
            )
            st.code("OPENAI_API_KEY=your_key\nOPENAI_MODEL=gpt-4o-mini")
        return True
    return False


ensure_conversation()

with st.sidebar:
    st.markdown('<div class="brand">ASSIGNMATE AI</div>', unsafe_allow_html=True)
    st.caption("Assignment & AI workspace")
    page = st.radio(
        "Navigation",
        ["Home", "Chat", "Assignment Solver", "Humanize My Work"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("**Conversations**")
    search = st.text_input("Search history", placeholder="Search...")
    conversations = database.list_conversations(search)
    for conversation in conversations[:12]:
        col1, col2 = st.columns([5, 1])
        with col1:
            if st.button(
                conversation["title"],
                key=f"open_{conversation['id']}",
                use_container_width=True,
            ):
                st.session_state.conversation_id = conversation["id"]
                st.rerun()
        with col2:
            if st.button("×", key=f"delete_{conversation['id']}"):
                database.delete_conversation(conversation["id"])
                if st.session_state.conversation_id == conversation["id"]:
                    st.session_state.conversation_id = database.create_conversation()
                st.rerun()

    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.conversation_id = database.create_conversation()
        st.rerun()


if page == "Home":
    st.markdown(
        """
        <section class="hero">
          <div>
            <div class="badge">AI-powered learning assistant</div>
            <h1>Your Assignments, Made Easier.</h1>
            <p>Upload a photo, type a question, or chat with AI. Get intelligent answers,
               clear explanations, and natural writing.</p>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    actions = [
        ("Start Chatting", "Ask anything and continue a natural conversation.", "Chat"),
        ("Upload Assignment", "Scan or upload photos for step-by-step solutions.", "Assignment Solver"),
        ("Type Your Question", "Solve problems across every academic subject.", "Assignment Solver"),
        ("Humanize My Work", "Improve clarity while preserving your original meaning.", "Humanize My Work"),
    ]
    for column, (title, description, target) in zip([c1, c2, c3, c4], actions):
        with column:
            st.markdown(
                f'<div class="card"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button(title, key=f"home_{title}", use_container_width=True):
                page = target
                st.rerun()

elif page == "Chat":
    conversation = database.get_conversation(st.session_state.conversation_id)
    st.title("AI Chat")
    if conversation:
        title = st.text_input("Conversation name", value=conversation["title"])
        if title != conversation["title"]:
            database.rename_conversation(conversation["id"], title)

    for message in database.get_messages(st.session_state.conversation_id):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask ASSIGNMATE AI...")
    if prompt:
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    if show_configuration_error():
                        st.stop()
                    response = chat(st.session_state.conversation_id, prompt)
                    st.markdown(response)
                    download_buttons("Chat Answer", response)
                except AIError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Clear conversation"):
            database.clear_conversation(st.session_state.conversation_id)
            st.rerun()
    with col2:
        if st.button("New conversation"):
            st.session_state.conversation_id = database.create_conversation()
            st.rerun()

elif page == "Assignment Solver":
    st.title("Assignment Solver")
    tab_text, tab_images = st.tabs(["Type a question", "Upload or capture images"])

    with tab_text:
        question = st.text_area(
            "Question",
            height=180,
            placeholder="Paste a problem or describe what you need help with...",
        )
        if st.button("Solve question", type="primary", use_container_width=True):
            try:
                if show_configuration_error():
                    st.stop()
                with st.spinner("Solving..."):
                    answer = solve_text(question)
                st.markdown(answer)
                database.save_assignment("Text assignment", question, answer)
                download_buttons("Assignment Answer", answer)
            except (AIError, ValueError) as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Unable to solve the question: {exc}")

    with tab_images:
        camera = st.camera_input("Take a photo")
        uploads = st.file_uploader(
            "Upload assignment photos",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
        )
        image_sources = []
        if camera:
            image_sources.append(camera)
        if uploads:
            image_sources.extend(uploads)

        if image_sources:
            cols = st.columns(min(len(image_sources), 4))
            for col, source in zip(cols, image_sources):
                with col:
                    st.image(source, use_container_width=True)

        assignment_question = st.text_area(
            "Optional instructions",
            placeholder="For example: solve all questions and show the working.",
        )
        if st.button("Analyze images", type="primary", use_container_width=True):
            try:
                if show_configuration_error():
                    st.stop()
                saved_paths = [validate_and_save(source) for source in image_sources]
                with st.spinner("Analyzing images..."):
                    answer = solve_images(assignment_question, saved_paths)
                st.markdown(answer)
                database.save_assignment(
                    "Photo assignment",
                    assignment_question or "Analyze assignment images",
                    answer,
                    saved_paths,
                )
                download_buttons("Assignment Answer", answer)
            except (AIError, ValueError) as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Unable to analyze the images: {exc}")

elif page == "Humanize My Work":
    st.title("Humanize My Work")
    col_style, col_length = st.columns(2)
    with col_style:
        style = st.selectbox(
            "Writing style",
            ["Simple English", "Natural student writing", "Academic writing",
             "Professional writing", "Conversational writing", "Formal writing"],
        )
    with col_length:
        length = st.selectbox("Output length", ["Short", "Medium", "Detailed"])

    original = st.text_area(
        "Paste your writing",
        height=300,
        placeholder="Enter the text you want to improve...",
    )
    if st.button("Humanize text", type="primary"):
        try:
            if show_configuration_error():
                st.stop()
            with st.spinner("Rewriting..."):
                rewritten = humanize(original, style, length)
            left, right = st.columns(2)
            with left:
                st.subheader("Original")
                st.text_area("Original text", original, height=330, label_visibility="collapsed")
            with right:
                st.subheader("Rewritten")
                st.text_area("Rewritten text", rewritten, height=330, label_visibility="collapsed")
                st.code(rewritten)
            download_buttons("Humanized Text", rewritten)
        except (AIError, ValueError) as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Unable to humanize the text: {exc}")