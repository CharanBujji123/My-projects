import streamlit as st
import models

# Set page configuration
st.set_page_config(
    page_title="Generative AI Application",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main {
        background-color: #0E1117;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1E2329;
        border-bottom: 2px solid #FF4B4B;
    }
    .title-text {
        font-family: 'Inter', sans-serif;
        color: #FAFAFA;
        text-align: center;
        padding-bottom: 20px;
    }
    .description-text {
        color: #B0B3B8;
        text-align: center;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown("<h1 class='title-text'>🤖 Generative AI Application</h1>", unsafe_allow_html=True)
    st.markdown("<p class='description-text'>A dual-purpose AI tool featuring a Conversational Chatbot and a Text Summarizer, powered by Hugging Face open-source models.</p>", unsafe_allow_html=True)

    # Sidebar for global settings
    st.sidebar.title("⚙️ Settings")
    
    # Initialize session state for chatbot
    if "chat_history_ids" not in st.session_state:
        st.session_state.chat_history_ids = None
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Create tabs
    tab1, tab2 = st.tabs(["💬 Chatbot", "📝 Text Summarizer"])

    # --- TAB 1: Chatbot ---
    with tab1:
        st.header("Conversational Chatbot")
        st.caption("Powered by Microsoft DialoGPT")
        
        # Chatbot specific settings in sidebar
        st.sidebar.markdown("### Chatbot Settings")
        temperature = st.sidebar.slider("Temperature", min_value=0.1, max_value=1.5, value=0.7, step=0.1, 
                                        help="Higher values make output more random, lower values make it more focused.")
        
        if st.sidebar.button("Clear Chat History"):
            st.session_state.chat_history_ids = None
            st.session_state.messages = []
            st.rerun()

        # Display chat messages from history on app rerun
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # React to user input
        if prompt := st.chat_input("What is up?"):
            # Display user message in chat message container
            st.chat_message("user").markdown(prompt)
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})

            # Display assistant response in chat message container
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                with st.spinner("Thinking..."):
                    # Generate response
                    response, new_chat_history_ids = models.generate_chat_response(
                        prompt, 
                        st.session_state.chat_history_ids,
                        temperature=temperature
                    )
                    
                    st.session_state.chat_history_ids = new_chat_history_ids
                    message_placeholder.markdown(response)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})

    # --- TAB 2: Text Summarizer ---
    with tab2:
        st.header("Text Summarizer")
        st.caption("Powered by Facebook BART")
        
        # Summarizer specific settings in sidebar
        st.sidebar.markdown("### Summarizer Settings")
        max_len = st.sidebar.slider("Maximum Summary Length", min_value=50, max_value=500, value=130, step=10)
        min_len = st.sidebar.slider("Minimum Summary Length", min_value=10, max_value=100, value=30, step=5)
        
        if min_len >= max_len:
            st.sidebar.warning("Minimum length should be less than maximum length.")
            
        source_text = st.text_area("Enter text to summarize (e.g., an article or document):", height=300)
        
        if st.button("Summarize Text", type="primary"):
            if source_text:
                with st.spinner("Generating summary..."):
                    summary = models.generate_summary(source_text, max_length=max_len, min_length=min_len)
                    
                    st.success("Summary Generated Successfully!")
                    st.markdown("### Result:")
                    st.info(summary)
                    
                    # Optional: Provide a download button for the summary
                    st.download_button(
                        label="Download Summary",
                        data=summary,
                        file_name="summary.txt",
                        mime="text/plain"
                    )
            else:
                st.warning("Please enter some text to summarize.")

if __name__ == "__main__":
    main()
