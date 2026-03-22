class SchemaExtractor:
    """
    Extracts database schema information from DuckDB.
    This is used to inform the LLM about available tables, columns, and sample values.
    """

    def __init__(self, connection):
        self.con = connection

    def get_tables(self):
        """
        Returns a list of all tables/views registered in DuckDB.
        """
        result = self.con.execute("SHOW TABLES").fetchall()
        tables = [row[0] for row in result]
        return tables

    def get_table_schema(self, table_name):
        """
        Returns column names and types for a specific table.
        """
        query = f"DESCRIBE {table_name}"
        result = self.con.execute(query).fetchall()
        return result

    def get_sample_values(self, table_name, column_name, limit=5):
        """
        Fetches distinct sample values for a specific column to help the LLM understand the data.
        """
        try:
            query = f"SELECT DISTINCT {column_name} FROM {table_name} WHERE {column_name} IS NOT NULL LIMIT {limit}"
            samples = self.con.execute(query).fetchall()
            
            # Extract the first element from each tuple and convert to string
            sample_vals = [str(s[0]) for s in samples]
            return sample_vals
        except Exception:
            return []

    def get_database_schema(self):
        """
        Builds a formatted schema description for all tables including sample data for categorical columns.
        This string will be used in the LLM prompt.
        """
        schema_text = ""
        tables = self.get_tables()

        for table in tables:
            schema_text += f"\nTable: {table}\n"
            schema_text += "Columns:\n"

            columns = self.get_table_schema(table)

            for col in columns:
                column_name = col[0]
                column_type = col[1]

                # If it's a text/string column, fetch sample values
                if column_type in ('VARCHAR', 'STRING'):
                    samples = self.get_sample_values(table, column_name)
                    
                    if samples:
                        samples_str = ", ".join(samples)
                        schema_text += f"- {column_name} ({column_type}) [Sample values: {samples_str}]\n"
                    else:
                        schema_text += f"- {column_name} ({column_type})\n"
                else:
                    schema_text += f"- {column_name} ({column_type})\n"

        return schema_text