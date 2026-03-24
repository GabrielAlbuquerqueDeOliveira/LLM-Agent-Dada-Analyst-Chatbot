import streamlit as st
from dotenv import load_dotenv
import sys
import os

# Ensures Python finds the src folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from src.data.duckdb_connection import DuckDBConnection
from src.data.dataset_loader import DatasetLoader
from src.workflow.orchestrator import Orchestrator

# Web page configuration
st.set_page_config(page_title="Data Analyst Chatbot", page_icon="📊")

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.title("⚙️ Project Overview")
    st.markdown(
        """
        This is an **LLM-Powered Data Analyst Chatbot** designed to translate natural language into SQL queries.
        
        **Tech Stack:**
        - **OpenAI:** LLM engine for SQL generation.
        - **DuckDB:** Local analytical database engine.
        - **Streamlit:** Frontend interface.
        
        Simply ask a question about your data, and the assistant will write the query and execute it under the hood!
        """
    )
    
    st.markdown("---")
    
    # Button to clear chat history
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun() # Refreshes the app to clear the screen

# --- MAIN CONTENT ---
st.title("🤖 LLM-Powered Data Analyst")
st.markdown("Ask questions about your database in natural language!")

# Backend initialization (@st.cache_resource prevents recreating the database for each question)
@st.cache_resource
def init_system():
    load_dotenv()
    db = DuckDBConnection()
    con = db.get_connection()
    loader = DatasetLoader(con)
    loader.register_csv("data", "src/data/data.csv")

    # 1. Authenticate with AWS S3
    loader.setup_s3_credentials()
    
    # 2. Define the S3 URI (Change 'your-bucket-name' to your actual bucket)
    s3_file_path = "s3://llm-data-analyst-datasets/data.csv"
    
    # 3. Register the dataset (It uses the same function, but now with an S3 link!)
    loader.register_csv("data", s3_file_path)
    
    # IF you decide to use Parquet in the future, you would simply do:
    # loader.register_parquet("data", "s3://your-bucket-name/data.parquet")
    return Orchestrator(con)

orchestrator = init_system()

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages and tables on the screen
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # If there is SQL, show it in an expander block
        if "sql" in msg and msg["sql"]:
            with st.expander("View Generated SQL"):
                st.code(msg["sql"], language="sql")
                
        # If there is data, show the dataframe
        if "data" in msg:
            st.dataframe(msg["data"])

# Text input where the user types the question
if prompt := st.chat_input("Ex: What is the average age by state?"):
    
    # 1. Add and display the user's question on the screen
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Show the assistant's "thinking" spinner and generate the response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing data and generating query..."):
            
            # Now unpacking two variables from the Orchestrator
            sql, result = orchestrator.run_query(prompt)
            
            # If the response is a string (error from try/except or security alert)
            if isinstance(result, str):
                st.markdown(result)
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": result
                })
            
            # If the response is a DataFrame with the data
            else:
                msg_text = "Here is the result of your query:"
                st.markdown(msg_text)
                
                # Show the SQL in an expander component
                with st.expander("View Generated SQL"):
                    st.code(sql, language="sql")
                    
                st.dataframe(result)
                
                # Save everything to the session state so it doesn't disappear
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": msg_text,
                    "sql": sql,
                    "data": result
                })