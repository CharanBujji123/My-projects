# Generative AI Application

This is a modular Python application built with Streamlit and Hugging Face Transformers that features two main capabilities:
1. **Chatbot**: Generates conversational responses using the `microsoft/DialoGPT-small` model.
2. **Text Summarizer**: Produces concise summaries of long documents using the `facebook/bart-large-cnn` model.

## Features
- **Simple, Interactive UI**: Built with Streamlit for a clean user experience.
- **Dual Functionality**: Switch seamlessly between conversational AI and text summarization.
- **Customizable**: Adjust model parameters like Temperature (for chatbot) and Summary Length directly from the sidebar.
- **Export Options**: Download generated summaries as text files.

## Prerequisites
- Python 3.9+
- A stable internet connection (required for the initial download of the AI models).

## Setup Instructions

1. **Clone or Navigate to the Project Directory**
   Open your terminal and navigate to this project folder.

2. **(Optional but Recommended) Create a Virtual Environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   Install the required Python packages using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

To start the application, run the following command in your terminal:
```bash
streamlit run app.py
```

This will start a local server and automatically open the application in your default web browser (usually at `http://localhost:8501`).

*Note: The first time you run the application or use a specific model, it will download the model files from Hugging Face. This may take a few minutes depending on your internet connection.*
