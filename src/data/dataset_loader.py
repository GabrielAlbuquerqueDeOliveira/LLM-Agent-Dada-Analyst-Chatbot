class DatasetLoader:
    """
    Responsible for registering datasets as DuckDB tables (views).
    This allows SQL queries to reference datasets using table names
    instead of file paths.
    """

    def __init__(self, connection):
        """
        Receives an active DuckDB connection.
        """

        self.con = connection

    def register_parquet(self, table_name, file_path):
        """
        Registers a Parquet file as a DuckDB view.

        Example:
        register_parquet("data", "data/data.parquet")
        """

        query = f"""
        CREATE OR REPLACE VIEW {table_name} AS
        SELECT *
        FROM read_parquet('{file_path}')
        """

        self.con.execute(query)

    def register_csv(self, table_name, file_path):
        """
        Registers a CSV file as a DuckDB view.
        """

        query = f"""
        CREATE OR REPLACE VIEW {table_name} AS
        SELECT *
        FROM read_csv_auto('{file_path}')
        """

        self.con.execute(query)

    def list_tables(self):
        """
        Lists all tables/views registered in DuckDB.
        Useful for debugging and schema discovery.
        """

        return self.con.execute("SHOW TABLES").fetchall()