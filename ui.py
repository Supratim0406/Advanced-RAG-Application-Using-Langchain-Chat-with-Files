import streamlit as st
from rag_utils import process_files, ask_question, load_conversation_history, clear_conversation_history
import asyncio

# Set Event Loop
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

# App Configuration
st.set_page_config(page_title="Advanced RAG", page_icon=":books:", layout="wide")
st.title(" 📚Advanced RAG | Chat with Your Files")


# Social links
linkedin_profile_link = "https://www.linkedin.com/in/itsmesupratim/"
kaggle_profile_link = "https://www.kaggle.com/supratsaha/"
github_profile_link = "https://github.com/supratim0406/"

st.sidebar.markdown(
    f"[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)]({linkedin_profile_link}) "
    f"[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)]({kaggle_profile_link}) "
    f"[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)]({github_profile_link})"
)

# Model selection
model_name = st.sidebar.radio("Select the Model:", ("Google AI",))

api_key = None
if model_name == "Google AI":
    api_key = st.sidebar.text_input("Enter your Google API Key:", type="password")
    st.sidebar.markdown("Click [here](https://ai.google.dev/) to get an API key.")
    
    if not api_key:
        st.sidebar.warning("Please enter your Google API Key to proceed.")

# Sidebar menu
with st.sidebar:
    if api_key:
        st.header("⚙️ Configuration")
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Upload your documents (PDF, CSV, TXT)", 
            type=["pdf", "csv", "txt"],
            accept_multiple_files=True,
            help="Select multiple files to process"
        )

        # Processing parameters
        col1, col2 = st.columns(2)
        with col1:
            chunk_size = st.number_input("Chunk Size", min_value=200, max_value=2000, value=1000, step=100)
        with col2:
            chunk_overlap = st.number_input("Chunk Overlap", min_value=0, max_value=500, value=100, step=10)

        top_k = st.slider("Documents to Retrieve", min_value=1, max_value=10, value=3)

        # Process files
        if st.button("🚀 Submit & Process", type="primary"):
            if uploaded_files:
                try:
                    with st.spinner("🔄 Processing documents... This may take a while"):
                        process_files(uploaded_files, chunk_size, chunk_overlap)
                    st.session_state.processed = True
                    st.success(f"✅ {len(uploaded_files)} document(s) processed successfully!")
                except Exception as e:
                    st.error(f"❌ Error processing documents: {str(e)}")
            else:
                st.warning("⚠️ Please upload at least one document.")
    else:
        st.info("🔑 Please enter your Google API Key above to unlock document upload and configuration options.")

# Set default values for safe access outside the sidebar
if "uploaded_files" not in locals():
    uploaded_files = []
if "chunk_size" not in locals():
    chunk_size = 1000
if "chunk_overlap" not in locals():
    chunk_overlap = 100
if "top_k" not in locals():
    top_k = 3


# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "processed" not in st.session_state:
    st.session_state.processed = False


# Main Chat Interface
st.subheader("💬 Chat with Your Documents")

# Display processing status
if not st.session_state.processed and not uploaded_files:
    st.info("👆 **Please upload and process documents in the sidebar to start chatting**")
elif uploaded_files and not st.session_state.processed:
    st.warning("⚠️ **Documents uploaded but not processed yet. Click 'Submit & Process' in the sidebar.**")

# Chat input - more intuitive placement
if st.session_state.processed:
    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("📚 View Sources"):
                    for src in message["sources"]:
                        st.json(src)

    # Chat input at bottom
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message to chat
        with st.chat_message("user"):
            st.markdown(prompt)
        
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("🔍 Searching through documents..."):
                try:
                    answer, sources = ask_question(prompt, top_k)
                    st.markdown(answer)
                    
                    # Display sources in expandable section
                    if sources:
                        with st.expander(f"📚 Sources ({len(sources)})"):
                            for i, src in enumerate(sources, 1):
                                st.markdown(f"**Source {i}:**")
                                st.json(src)
                    
                    # Add to chat history
                    st.session_state.chat_history.append({
                        "role": "assistant", 
                        "content": answer,
                        "sources": sources
                    })
                    
                except Exception as e:
                    st.error(f"❌ Error getting answer: {str(e)}")

# Sidebar utilities
st.sidebar.markdown("---")
st.sidebar.subheader("🛠️ Utilities")

# Clear conversation
if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.chat_history = []
    st.rerun()

# Download conversation
if st.session_state.chat_history:
    if st.sidebar.button("📥 Export Conversation"):
        try:
            history = load_conversation_history()
            st.sidebar.download_button(
                label="Download JSON",
                data=history,
                file_name="conversation_history.json",
                mime="application/json"
            )
        except Exception as e:
            st.sidebar.error(f"Error exporting conversation: {str(e)}")

# Display conversation history in expandable section
with st.sidebar.expander("📋 Conversation History"):
    try:
        history = load_conversation_history()
        if history:
            st.json(history)
        else:
            st.write("No conversation history yet.")
    except Exception as e:
        st.write("Could not load conversation history.")

