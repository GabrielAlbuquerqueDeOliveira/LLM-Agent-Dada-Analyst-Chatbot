# 🤖 LLM-Agent-Data Analyst Chatbot

An intelligent data assistant that allows you to query structured CSV and Parquet databases using plain English. Built with **Streamlit**, **OpenAI API**, and **DuckDB**, this application translates natural language into accurate SQL queries, executes them against local files or directly from an **AWS S3 Data Lake**, and returns the data in an interactive format.



## 🏗️ System Architecture & Workflow

This project is not just a simple API wrapper; it implements a robust 5-step pipeline with built-in security and error-handling mechanisms:

1. **User Input:** The user submits a natural language question via the Streamlit frontend.
2. **Context Extraction:** The system queries DuckDB to dynamically extract the database schema (tables, column names, data types, and distinct sample values for categorical columns).
3. **LLM Generation:** The schema context and the user's question are injected into a highly specific prompt. The OpenAI model then acts as a reasoning engine to generate a DuckDB-compliant SQL query.
4. **Security & Auto-Correction Loop (The Orchestrator):**
   - *Security Check:* The system intercepts the generated string to ensure only `SELECT` or `WITH` queries are executed, blocking malicious commands like `DROP` or `DELETE`.
   - *Feedback Loop:* If DuckDB encounters a syntax or logical error during execution, the exception is caught and fed back to the LLM with a specialized correction prompt. The LLM self-corrects the query (up to 3 retries) without interrupting the user experience.
5. **Execution:** The validated SQL query is safely executed in DuckDB, and the resulting pandas DataFrame is rendered on the UI.

## 📂 Core Components Deep Dive

The application is structured using Object-Oriented Programming (OOP) principles, separating the data handling, LLM logic, and the user interface.

### 1. The Data Layer (`src/data/`)
This module is responsible for setting up the local analytical engine and bridging the gap between raw data and the LLM context.

* **`DuckDBConnection`:** Establishes a blazing-fast, in-memory analytical database connection using DuckDB. It allows us to perform heavy SQL aggregations without the overhead of a dedicated server.
* **`DatasetLoader` (Cloud & Local Integration):** Directly registers local files (CSV/Parquet) or **remote AWS S3 objects** as virtual SQL views within DuckDB. By utilizing DuckDB's `httpfs` extension, it can query large cloud datasets directly without downloading the entire file into memory, saving bandwidth and processing time.
* **`SchemaExtractor` (Context Injection):** The LLM is technically "blind" to the actual database contents. This class dynamically queries DuckDB (`SHOW TABLES`, `DESCRIBE`) to build a textual map of the schema. 
  * **Smart Sample Injection:** To prevent LLM hallucinations during `WHERE` clause filtering, the extractor fetches up to 5 distinct real sample values for any string/categorical column (e.g., `- SEXO (VARCHAR) [Sample values: M, F]`). This ensures the LLM filters by actual existing data rather than guessing formats.

### 2. The LLM Pipeline & Prompt Engineering (`src/prompts/` & `src/workflow/`)
This module acts as the "brain" of the application, responsible for translating human intent into actionable DuckDB SQL code using the OpenAI API.

* **Prompt Engineering (`sql_generation_prompt.py`):** Here the application constructs a highly structured prompt. It assigns a persona ("Senior Data Analyst"), injects the database schema, and enforces strict output rules. Crucially, it instructs the LLM to seamlessly handle bilingual scenarios (e.g., mapping English user inputs to Portuguese database columns and categorical values) and strictly output raw SQL without Markdown blocks.
* **The Correction Prompt:** If the initial SQL query fails during execution, a secondary prompt is dynamically generated. It contains the original question, the flawed SQL query, and the exact DuckDB exception message, forcing the LLM to reason about its mistake and provide a corrected query.
* **`SQLGenerator`:** The class responsible for managing the API communication with OpenAI, sending the meticulously crafted prompts, and retrieving the generated SQL strings.

### 3. The Orchestrator & User Interface (`src/workflow/orchestrator.py` & `app.py`)
This is the layer that ties the backend logic with the frontend experience, ensuring safety and interactivity.

* **`Orchestrator` (The Maestro):** Connects the schema, prompt, LLM, and execution engine into a single cohesive workflow.
  * **Security Layer (Red Teaming Defense):** Validates that the generated string starts with safe operations (`SELECT` or `WITH`). It actively blocks destructive commands like `DELETE` or `DROP`.
  * **Auto-Correction Loop:** If DuckDB encounters an error, the Orchestrator intercepts it and triggers the Correction Prompt, allowing the LLM up to 3 attempts to fix its own query before returning an error to the user.
* **`app.py` (Streamlit Frontend):** Transforms the Python logic into a modern, interactive web application. It manages the chat history using `st.session_state`, provides transparency by showing the generated SQL inside an expandable block (`st.expander`), and renders the final DuckDB output as an interactive pandas DataFrame.

---

## 🛠️ Installation & Setup

**1. Clone the repository**
```bash
git clone [https://github.com/GabrielAlbuquerqueDeOliveira/LLM-Agent-Dada-Analyst-Chatbot.git](https://github.com/GabrielAlbuquerqueDeOliveira/LLM-Agent-Dada-Analyst-Chatbot.git)
cd LLM-Agent-Dada-Analyst-Chatbot
```
**2. Create a virtual environment**
```bash
python -m venv .venv
source .venv/Scripts/activate  # On Windows
# source .venv/bin/activate    # On Mac/Linux
```

**3. Install dependencies**
```
pip install -r requirements.txt
```

**4. Environment Variables**
Create a .env file in the root directory. If you are using AWS S3, include your IAM credentials:
```
OPENAI_API_KEY=your_openai_api_key_here
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_DEFAULT_REGION=us-east-2
```
**5. Run the Application**
```
streamlit run app.py
```
**🤝 Contributing**

Feel free to fork this project, submit pull requests, or send suggestions to improve the query generation capabilities!
