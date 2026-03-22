## Basicamente o gateway entre o chatbot e os dados.
## ele funciona in-process, cria um banco dentro do próprio Python.
import duckdb


class DuckDBConnection:
    """
    Responsible for creating and configuring the DuckDB connection.
    This connection will be used to query datasets stored locally or in S3.
    """

    def __init__(self):
        """
        Constructor that initializes the database connection
        and loads required extensions.
        """

        # Create DuckDB in-memory database
        self.con = duckdb.connect()

        # Install httpfs extension (required for S3 / HTTP queries)
        self.con.execute("INSTALL httpfs;")

        # Load the extension into the current session
        self.con.execute("LOAD httpfs;")

    def get_connection(self):
        """
        Returns the active DuckDB connection.
        Other modules will use this to run SQL queries.
        """

        return self.con