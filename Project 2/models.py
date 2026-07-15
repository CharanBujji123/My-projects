import torch
from transformers import AutoModelForCausalLM, AutoModelForSeq2SeqLM, AutoTokenizer
import streamlit as st

# Use GPU if available, else CPU
device = 0 if torch.cuda.is_available() else -1

@st.cache_resource(show_spinner="Loading Summarization Model (this may take a while)...")
def load_summarizer():
    """
    Loads the Hugging Face summarization model and tokenizer directly.
    Cached by Streamlit to avoid reloading on every interaction.
    """
    model_name = "sshleifer/distilbart-cnn-12-6"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    
    if torch.cuda.is_available():
        model = model.cuda()
        
    return tokenizer, model

@st.cache_resource(show_spinner="Loading Chatbot Model (this may take a while)...")
def load_chatbot():
    """
    Loads the Hugging Face DialoGPT conversational model and tokenizer.
    Cached by Streamlit to avoid reloading on every interaction.
    """
    model_name = "microsoft/DialoGPT-small"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    # DialoGPT doesn't have a pad token by default, set it to eos_token
    tokenizer.pad_token = tokenizer.eos_token 
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    # Move model to device
    if torch.cuda.is_available():
        model = model.cuda()
        
    return tokenizer, model

def generate_summary(text, max_length, min_length):
    """
    Generates a summary for the given text.
    """
    tokenizer, model = load_summarizer()
    
    # Ensure inputs are valid
    if not text or len(text.strip()) == 0:
        return "Please enter some text to summarize."
        
    try:
        # Tokenize the input text
        inputs = tokenizer(
            text, 
            return_tensors="pt", 
            max_length=1024, 
            truncation=True
        )
        
        # Move to GPU if available
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}
            
        # Generate summary
        summary_ids = model.generate(
            inputs["input_ids"], 
            max_length=max_length, 
            min_length=min_length, 
            do_sample=False,
            num_beams=4,
            early_stopping=True
        )
        
        # Decode and return
        summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        return summary
    except Exception as e:
        return f"An error occurred during summarization: {str(e)}"

def generate_chat_response(user_input, chat_history_ids, temperature=0.7, max_length=1000):
    """
    Generates a conversational response based on user input and chat history.
    """
    tokenizer, model = load_chatbot()
    
    if not user_input or len(user_input.strip()) == 0:
        return "Please enter a message.", chat_history_ids
        
    try:
        # Encode the new user input, add the eos_token and return a tensor in Pytorch
        new_user_input_ids = tokenizer.encode(user_input + tokenizer.eos_token, return_tensors='pt')
        
        if torch.cuda.is_available():
            new_user_input_ids = new_user_input_ids.cuda()

        # Append the new user input tokens to the chat history
        if chat_history_ids is not None:
            bot_input_ids = torch.cat([chat_history_ids, new_user_input_ids], dim=-1)
        else:
            bot_input_ids = new_user_input_ids

        # Generate a response
        chat_history_ids = model.generate(
            bot_input_ids, 
            max_new_tokens=150, # Capped at 150 for snappier responses 
            pad_token_id=tokenizer.eos_token_id,
            temperature=temperature,
            do_sample=True,
            top_k=50,
            top_p=0.95
        )

        # Decode the generated response
        # The response is the tokens added after the input
        response_ids = chat_history_ids[:, bot_input_ids.shape[-1]:]
        response = tokenizer.decode(response_ids[0], skip_special_tokens=True)
        
        return response, chat_history_ids
        
    except Exception as e:
        return f"An error occurred: {str(e)}", chat_history_ids
