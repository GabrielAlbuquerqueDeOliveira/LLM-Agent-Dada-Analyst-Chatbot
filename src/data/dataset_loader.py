import os

class DatasetLoader:
    """
    Responsible for registering datasets as DuckDB tables (views).
    This allows SQL queries to reference datasets using table names
    instead of file paths. Supports both local files and AWS S3 objects.
    """

    def __init__(self, connection):
        """
        Receives an active DuckDB connection.
        """
        self.con = connection

    def setup_s3_credentials(self):
        """
        Installs required DuckDB extensions and configures AWS S3 credentials
        using environment variables from the .env file.
        """
        # Install and load extensions for HTTP and S3 support
        self.con.execute("INSTALL httpfs;")
        self.con.execute("LOAD httpfs;")
        
        # Fetch credentials
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        aws_region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

        if not aws_access_key or not aws_secret_key:
            raise ValueError("AWS credentials not found in the .env file.")

        # Configure DuckDB session with credentials
        self.con.execute(f"SET s3_region='{aws_region}';")
        self.con.execute(f"SET s3_access_key_id='{aws_access_key}';")
        self.con.execute(f"SET s3_secret_access_key='{aws_secret_key}';")

    def register_parquet(self, table_name, file_path):
        """
        Registers a Parquet file as a DuckDB view.
        Accepts local paths ('data/data.parquet') or S3 URIs ('s3://bucket/data.parquet').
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
        Accepts local paths ('data/data.csv') or S3 URIs ('s3://bucket/data.csv').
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