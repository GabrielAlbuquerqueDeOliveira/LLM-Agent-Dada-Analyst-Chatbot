def build_sql_prompt(schema, question):
    """
    Builds the prompt used by the LLM to generate SQL queries.
    
    Parameters
    ----------
    schema : str
        Database schema description
    question : str
        User question
    
    Returns
    -------
    str
        Prompt sent to the LLM
    """

    prompt = f"""
You are a senior data analyst.

Your task is to convert user questions into SQL queries.

Database schema:
{schema}

Rules:
- Use only the tables and columns provided in the schema.
- Use DuckDB SQL syntax.
- Return ONLY the SQL query.
- Do not include explanations.

User question:
{question}

SQL query:
"""

    return prompt

def build_correction_prompt(schema, question, wrong_sql, error_message):
    prompt = f"""
You are a senior data analyst.

You previously generated a SQL query to answer a user's question, but it failed when executed in DuckDB.
Your task is to fix the SQL query based on the error message provided.

Database schema:
{schema}

User question:
{question}

The SQL query you generated that failed:
{wrong_sql}

The error message returned by the database:
{error_message}

Rules for the correction:
- Analyze the error carefully. For example, if a column was not found, check the schema for the correct exact spelling.
- Use only the tables and columns provided in the schema.
- Use DuckDB SQL syntax.
- Return ONLY the corrected raw SQL query.
- Do not include explanations or apologies.
- Do not format the output with Markdown code blocks (e.g., avoid ```sql).

Corrected SQL query:
"""
    return prompt