import os
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

# 🔐 Azure OpenAI Config (loaded from environment)
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")

client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT
)

DEPLOYMENT_NAME = "gpt-5.4-delta"

# ----------- Helper Functions -----------

def get_video_id(url):
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    return None


def extract_transcript_details(video_id):
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        return " ".join([t.text for t in transcript])
    except Exception:
        return None


def generate_summary(transcript_text):
    prompt = f"""
    You are a YouTube video summarizer.

    Summarize the transcript into:
    - Key points (bullet format)
    - Important insights
    - Final takeaway

    Keep it within 200-250 words.

    Transcript:
    {transcript_text}
    """

    response = client.chat.completions.create(
        model=DEPLOYMENT_NAME,  # 👈 THIS is your Azure deployment
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5
    )

    return response.choices[0].message.content


# ----------- UI -----------

st.set_page_config(page_title="YouTube Notes Generator", page_icon="🎥")

st.title("🎥 YouTube Summary Generator")

youtube_link = st.text_input("Paste YouTube Video Link")

if youtube_link:
    video_id = get_video_id(youtube_link)
    if video_id:
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", width="stretch")
    else:
        st.error("Invalid YouTube link")


# ----------- Action -----------

if st.button("Generate Notes"):
    if not youtube_link:
        st.warning("Please enter a YouTube link")
    else:
        video_id = get_video_id(youtube_link)

        if not video_id:
            st.error("Could not extract video ID")
        else:
            with st.spinner("Fetching transcript..."):
                transcript_text = extract_transcript_details(video_id)

            if not transcript_text:
                st.error("No transcript available 😢")
            else:
                with st.spinner("Generating summary..."):
                    summary = generate_summary(transcript_text)

                st.markdown("## 📝 Detailed Notes")
                st.write(summary)

                st.download_button(
                    "📥 Download Notes",
                    summary,
                    file_name="youtube_notes.txt"
                )
