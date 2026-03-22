from unittest import result

from openai import max_retries

from src.prompts.sql_generation_prompt import build_sql_prompt, build_correction_prompt
from src.workflow.sql_generator import SQLGenerator
from src.workflow.sql_executor import SQLExecutor
from src.data.schema_extractor import SchemaExtractor


class Orchestrator:

    def __init__(self, connection):

        self.schema_extractor = SchemaExtractor(connection)
        self.sql_generator = SQLGenerator()
        self.sql_executor = SQLExecutor(connection)


    def run_query(self, question):

        # 1. Extract Schema
        schema = self.schema_extractor.get_database_schema()

        # 2. Build Initial Prompt
        prompt = build_sql_prompt(schema, question)

        max_retries = 3

        for attempt in range(max_retries):
            print(f"\n--- Tentativa {attempt + 1} de {max_retries} ---")

        # 3. Generate SQL using OPEN AI
        sql = self.sql_generator.generate_sql(prompt)

        # Cleaning the markdown
        sql = sql.replace("```sql", "").replace("```", "").strip()

        print("Generated SQL:")
        print(sql)


        # 4 Security Validation (Validation layer 1. Only allow SELECT queries)
        sql_upper = sql.upper()
        if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
            return None, "Security Error! 🧱 Only SELECT queries are allowed."


        # 5. Try to execute on DuckDB (Validation layer 2 - Autocorrection)
        try:
            result = self.sql_executor.execute(sql)
            # if it executed without error, return the result and end loop.
            return sql, result
    

        except Exception as e:
            error_msg = str(e)
            print("Error executing SQL in DuckDB:{error_msg}")

            # If it was the last retries, deactivate and inform the user.
            if attempt == max_retries -1:
                return None, f"Failed to execute SQL after {max_retries} attempts. Last error: {error_msg}"
    
        # Ask the openAI to correct the SQL based on the error message.
        print("Asking LLM to correct the SQL based on the error message...")
        prompt = build_correction_prompt(schema, question, sql, error_msg)