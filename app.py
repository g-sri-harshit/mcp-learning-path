import streamlit as st
from utils import run_agent_sync

st.set_page_config(page_title="MCP Learning Path Generator", page_icon="🤖", layout="wide")
st.title("Model Context Protocol (MCP) - Learning Path Generator")

# Session state
if 'current_step' not in st.session_state:
    st.session_state.current_step = ""
if 'progress' not in st.session_state:
    st.session_state.progress = 0
if 'last_section' not in st.session_state:
    st.session_state.last_section = ""
if 'is_generating' not in st.session_state:
    st.session_state.is_generating = False

# Sidebar
st.sidebar.header("Configuration")
google_api_key = st.sidebar.text_input("Google API Key", type="password")

st.sidebar.subheader("Pipedream URLs")
youtube_pipedream_url = st.sidebar.text_input("YouTube URL (Required)", placeholder="Enter your Pipedream YouTube URL")

secondary_tool = st.sidebar.radio("Select Secondary Tool:", ["Drive", "Notion"])

if secondary_tool == "Drive":
    drive_pipedream_url = st.sidebar.text_input("Drive URL", placeholder="Enter your Pipedream Drive URL")
    notion_pipedream_url = None
else:
    notion_pipedream_url = st.sidebar.text_input("Notion URL", placeholder="Enter your Pipedream Notion URL")
    drive_pipedream_url = None

# Guide
st.info("""
**Quick Guide:**
1. Enter your Google API key and YouTube URL (required)
2. Select and configure your secondary tool (Drive or Notion)
3. Enter a clear learning goal, for example:
   - "I want to learn Python basics in 3 days"
   - "I want to learn data science basics in 10 days"
""")

# Goal input
st.header("Enter Your Goal")
user_goal = st.text_input("Enter your learning goal:")

# Progress
progress_bar = st.empty()
progress_container = st.container()


def update_progress(message: str):
    st.session_state.current_step = message

    if "Setting up agent with tools" in message:
        st.session_state.progress = 0.1
    elif "Added Google Drive" in message or "Added Notion" in message:
        st.session_state.progress = 0.2
    elif "Creating AI agent" in message:
        st.session_state.progress = 0.3
    elif "Generating your learning path" in message:
        st.session_state.progress = 0.5
    elif "Learning path generation complete" in message:
        st.session_state.progress = 1.0
        st.session_state.is_generating = False

    progress_bar.progress(st.session_state.progress)

    with progress_container:
        if "complete" in message.lower():
            st.success("All steps completed! 🎉")
        else:
            st.write(f"→ {message}")


# Button
if st.button("Generate Learning Path", type="primary", disabled=st.session_state.is_generating):
    if not google_api_key:
        st.error("Please enter your Google API key.")
    elif not youtube_pipedream_url:
        st.error("YouTube URL is required.")
    elif (secondary_tool == "Drive" and not drive_pipedream_url) or \
         (secondary_tool == "Notion" and not notion_pipedream_url):
        st.error(f"Please enter your Pipedream {secondary_tool} URL.")
    elif not user_goal:
        st.warning("Please enter your learning goal.")
    else:
        try:
            st.session_state.is_generating = True
            st.session_state.progress = 0
            st.session_state.current_step = ""
            st.session_state.last_section = ""

            result = run_agent_sync(
                google_api_key=google_api_key,
                youtube_pipedream_url=youtube_pipedream_url,
                drive_pipedream_url=drive_pipedream_url,
                notion_pipedream_url=notion_pipedream_url,
                user_goal=user_goal,
                progress_callback=update_progress
            )

            st.header("Your Learning Path")
            if result and "messages" in result:
                for msg in result["messages"]:
                    st.markdown(f"📚 {msg.content}")
            else:
                st.error("No results generated. Please try again.")

            st.session_state.is_generating = False

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.session_state.is_generating = False