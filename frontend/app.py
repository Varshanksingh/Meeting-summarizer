import streamlit as st
import requests
import time

# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Meeting Summarizer",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------

st.markdown("""
<style>

    /* ---------- Global ---------- */

    .stApp {
        background: #f7f8fc;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    /* ---------- Header ---------- */

    .main-header {
        display: flex;
        align-items: center;
        gap: 18px;
        margin-bottom: 8px;
    }

    .header-icon {
        font-size: 48px;
        background: #eef2ff;
        border-radius: 16px;
        padding: 10px 14px;
    }

    .header-title {
        font-size: 36px;
        font-weight: 750;
        color: #171923;
        margin: 0;
    }

    .header-subtitle {
        color: #6b7280;
        font-size: 16px;
        margin-top: 4px;
        margin-bottom: 30px;
    }

    /* ---------- Section headings ---------- */

    .section-title {
        font-size: 22px;
        font-weight: 700;
        color: #171923;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    /* ---------- Upload Card ---------- */

    .upload-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 30px;
        margin-bottom: 20px;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.04);
    }

    .upload-title {
        font-size: 22px;
        font-weight: 700;
        color: #171923;
        margin-bottom: 6px;
    }

    .upload-description {
        color: #6b7280;
        margin-bottom: 20px;
    }

    .file-info {
        font-size: 13px;
        color: #8b92a3;
        margin-top: 8px;
    }

    /* ---------- Result Cards ---------- */

    .result-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 22px;
        margin-bottom: 18px;
        box-shadow: 0 3px 14px rgba(0, 0, 0, 0.035);
    }

    .result-card-title {
        font-size: 18px;
        font-weight: 700;
        color: #171923;
        margin-bottom: 12px;
    }

    .summary-text {
        color: #374151;
        line-height: 1.7;
        font-size: 15px;
    }

    /* ---------- Decision Cards ---------- */

    .decision-card {
        background: #f8faff;
        border-left: 4px solid #6366f1;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #374151;
        line-height: 1.5;
    }

    /* ---------- Meeting Cards ---------- */

    .meeting-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 3px 12px rgba(0,0,0,0.035);
    }

    .meeting-title {
        font-size: 17px;
        font-weight: 650;
        color: #171923;
    }

    .meeting-meta {
        color: #8b92a3;
        font-size: 13px;
        margin-top: 5px;
    }

    /* ---------- Status ---------- */

    .status-done {
        color: #15803d;
        background: #dcfce7;
        padding: 5px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }

    .status-processing {
        color: #92400e;
        background: #fef3c7;
        padding: 5px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }

    .status-failed {
        color: #b91c1c;
        background: #fee2e2;
        padding: 5px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }

    /* ---------- Buttons ---------- */

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
    }

    /* ---------- Hide Streamlit branding ---------- */

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header {
        background: transparent !important;
    }

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def get_meetings():
    """Get all meetings from backend."""
    try:
        response = requests.get(
            f"{API_URL}/meetings",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Could not connect to backend: {e}")
        return []


def get_meeting(meeting_id):
    """Get one meeting from backend."""
    try:
        response = requests.get(
            f"{API_URL}/meetings/{meeting_id}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Could not retrieve meeting: {e}")
        return None


def status_badge(status):
    """Return HTML status badge."""

    if status == "done":
        return '<span class="status-done">✓ Completed</span>'

    elif status in ("pending", "transcribing", "summarizing"):
        return '<span class="status-processing">⏳ Processing</span>'

    else:
        return '<span class="status-failed">✕ Failed</span>'


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.markdown("""
<div class="main-header">
    <div class="header-icon">🎙️</div>
    <div>
        <div class="header-title">Meeting Summarizer</div>
        <div class="header-subtitle">
            Turn meeting recordings into clear summaries, decisions and action items.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------

tab1, tab2 = st.tabs([
    "📤  Upload Meeting",
    "🗂️  Past Meetings"
])


# =========================================================
# TAB 1 — UPLOAD MEETING
# =========================================================

with tab1:

    st.markdown("""
    <div class="upload-card">
        <div class="upload-title">Upload a meeting recording</div>
        <div class="upload-description">
            Upload an audio or video recording and let AI generate
            a transcript, summary, decisions and action items.
        </div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose a meeting recording",
        type=["mp3", "wav", "m4a", "mp4"],
        help="Supported formats: MP3, WAV, M4A and MP4. Maximum file size: 200 MB."
    )

    if uploaded_file:

        st.markdown(
            f"""
            <div class="file-info">
                📎 <strong>{uploaded_file.name}</strong>
                &nbsp; • &nbsp;
                {uploaded_file.size / (1024 * 1024):.2f} MB
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")

        if st.button(
            "✨ Transcribe & Summarize",
            type="primary",
            use_container_width=True
        ):

            # ---------------------------------------------
            # Upload
            # ---------------------------------------------

            with st.spinner("Uploading your meeting..."):

                try:

                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue()
                        )
                    }

                    resp = requests.post(
                        f"{API_URL}/meetings/upload",
                        files=files,
                        timeout=60
                    )

                    resp.raise_for_status()

                    meeting_id = resp.json()["id"]

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Upload failed. Please make sure the backend is running.\n\n{e}"
                    )

                    st.stop()

            # ---------------------------------------------
            # Processing
            # ---------------------------------------------

            st.markdown(
                '<div class="section-title">Processing meeting</div>',
                unsafe_allow_html=True
            )

            status_box = st.empty()
            progress = st.progress(0)

            progress_values = {
                "pending": 10,
                "transcribing": 45,
                "summarizing": 80,
                "done": 100,
                "failed": 100
            }

            while True:

                meeting = get_meeting(meeting_id)

                if meeting is None:
                    st.stop()

                status = meeting["status"]

                progress.progress(
                    progress_values.get(status, 20)
                )

                if status == "pending":

                    status_box.info(
                        "⏳ Waiting to start processing..."
                    )

                elif status == "transcribing":

                    status_box.info(
                        "🎧 Transcribing your meeting..."
                    )

                elif status == "summarizing":

                    status_box.info(
                        "✨ Generating summary and action items..."
                    )

                elif status == "done":

                    status_box.success(
                        "✅ Meeting processed successfully!"
                    )

                elif status == "failed":

                    status_box.error(
                        "❌ Processing failed."
                    )

                if status in ("done", "failed"):
                    break

                time.sleep(3)

            # ---------------------------------------------
            # Failed
            # ---------------------------------------------

            if status == "failed":

                st.error(
                    f"Processing failed: "
                    f"{meeting.get('error_message', 'Unknown error')}"
                )

                st.stop()

            # ---------------------------------------------
            # RESULTS
            # ---------------------------------------------

            st.divider()

            st.markdown(
                '<div class="section-title">📊 Meeting Results</div>',
                unsafe_allow_html=True
            )

            # Summary
            st.markdown("""
            <div class="result-card">
                <div class="result-card-title">📝 Summary</div>
            """, unsafe_allow_html=True)

            st.markdown(
                f'<div class="summary-text">{meeting["summary"]}</div>',
                unsafe_allow_html=True
            )

            st.markdown("</div>", unsafe_allow_html=True)

            # Two-column layout
            col1, col2 = st.columns(2)

            # ---------------------------------------------
            # Key Decisions
            # ---------------------------------------------

            with col1:

                st.markdown("""
                <div class="result-card">
                    <div class="result-card-title">
                        🎯 Key Decisions
                    </div>
                """, unsafe_allow_html=True)

                decisions = meeting.get("key_decisions") or []

                if decisions:

                    for decision in decisions:

                        st.markdown(
                            f"""
                            <div class="decision-card">
                                {decision}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                else:

                    st.info("No key decisions detected.")

                st.markdown("</div>", unsafe_allow_html=True)

            # ---------------------------------------------
            # Action Items
            # ---------------------------------------------

            with col2:

                st.markdown("""
                <div class="result-card">
                    <div class="result-card-title">
                        ✅ Action Items
                    </div>
                """, unsafe_allow_html=True)

                action_items = meeting.get("action_items") or []

                if action_items:

                    st.dataframe(
                        action_items,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info(
                        "No action items detected."
                    )

                st.markdown("</div>", unsafe_allow_html=True)

            # ---------------------------------------------
            # Transcript
            # ---------------------------------------------

            with st.expander("📜 View Full Transcript"):

                transcript = meeting.get("transcript")

                if transcript:
                    st.write(transcript)

                else:
                    st.info("Transcript unavailable.")


# =========================================================
# TAB 2 — PAST MEETINGS
# =========================================================

with tab2:

    col1, col2 = st.columns([5, 1])

    with col1:

        st.markdown("""
        <div class="section-title">
            🗂️ Your Meetings
        </div>
        """, unsafe_allow_html=True)

    with col2:

        refresh = st.button(
            "🔄 Refresh",
            use_container_width=True
        )

    meetings = get_meetings()

    if not meetings:

        st.markdown("""
        <div class="result-card">
            <div style="text-align:center; padding:35px;">
                <div style="font-size:45px;">🎙️</div>
                <div style="font-size:20px; font-weight:700;">
                    No meetings yet
                </div>
                <div style="color:#6b7280; margin-top:8px;">
                    Upload your first meeting recording to get started.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:

        # Number of meetings
        st.caption(
            f"{len(meetings)} meeting"
            f"{'s' if len(meetings) != 1 else ''}"
            " found"
        )

        for m in meetings:

            status = m["status"]

            with st.container():

                st.markdown(
                    f"""
                    <div class="meeting-card">
                        <div class="meeting-title">
                            🎙️ {m['filename']}
                        </div>
                        <div class="meeting-meta">
                            Meeting #{m['id']}
                            &nbsp; • &nbsp;
                            {m['created_at']}
                            &nbsp;&nbsp;
                            {status_badge(status)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if status == "done":

                    with st.expander("View meeting details"):

                        detail = get_meeting(m["id"])

                        if detail:

                            st.markdown("### 📝 Summary")

                            st.write(
                                detail.get("summary", "")
                            )

                            col1, col2 = st.columns(2)

                            with col1:

                                st.markdown(
                                    "### 🎯 Key Decisions"
                                )

                                decisions = (
                                    detail.get("key_decisions")
                                    or []
                                )

                                if decisions:

                                    for decision in decisions:
                                        st.markdown(
                                            f"- {decision}"
                                        )

                                else:

                                    st.write(
                                        "No decisions detected."
                                    )

                            with col2:

                                st.markdown(
                                    "### ✅ Action Items"
                                )

                                actions = (
                                    detail.get("action_items")
                                    or []
                                )

                                if actions:

                                    st.dataframe(
                                        actions,
                                        use_container_width=True,
                                        hide_index=True
                                    )

                                else:

                                    st.write(
                                        "No action items detected."
                                    )

                            with st.expander(
                                "📜 Full Transcript"
                            ):

                                st.write(
                                    detail.get(
                                        "transcript",
                                        "No transcript available."
                                    )
                                )

                elif status in (
                    "pending",
                    "transcribing",
                    "summarizing"
                ):

                    st.info(
                        "⏳ This meeting is still being processed."
                    )

                elif status == "failed":

                    st.error(
                        "❌ Processing failed for this meeting."
                    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown("""
<div style="
    text-align:center;
    color:#9ca3af;
    font-size:13px;
    margin-top:50px;
">
    Meeting Summarizer • AI-powered meeting intelligence
</div>
""", unsafe_allow_html=True)