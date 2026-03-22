from openai import OpenAI
import os


class SQLGenerator:

    def __init__(self):

        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )


    def generate_sql(self, prompt):
        """
        Sends the prompt to the LLM and returns the SQL query.
        """

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        sql = response.choices[0].message.content.strip()

        return sql