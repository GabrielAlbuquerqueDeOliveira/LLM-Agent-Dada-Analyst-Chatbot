import os


class S3Connector:
    """
    Responsible for configuring DuckDB to access AWS S3.

    DuckDB can read files directly from S3 using the httpfs extension.
    This class installs the extension and injects AWS credentials
    into the DuckDB session.
    """

    def __init__(self, connection):
        """
        Receives an active DuckDB connection.

        Parameters
        ----------
        connection : duckdb.DuckDBPyConnection
            Active connection used to execute SQL commands.
        """

        self.con = connection

        # Read AWS credentials from environment variables (.env file)
        self.aws_key = os.getenv("AWS_ACCESS_KEY_ID")
        self.aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.aws_region = os.getenv("AWS_REGION")


    def configure(self):
        """
        Configure DuckDB so it can access AWS S3.

        Steps:
        1. Install httpfs extension
        2. Load extension into the session
        3. Configure AWS credentials
        """

        # Step 1 — Install extension (only downloads if not installed)
        self.con.execute("INSTALL httpfs;")

        # Step 2 — Load extension into DuckDB session
        # This enables reading from S3 and HTTP sources
        self.con.execute("LOAD httpfs;")

        # Step 3 — Configure AWS region
        # This must match the region of the S3 bucket
        self.con.execute(
            f"SET s3_region='{self.aws_region}';"
        )

        # Step 4 — Provide AWS access key
        # Used for authentication with S3
        self.con.execute(
            f"SET s3_access_key_id='{self.aws_key}';"
        )

        # Step 5 — Provide AWS secret key
        # Used together with the access key to authenticate
        self.con.execute(
            f"SET s3_secret_access_key='{self.aws_secret}';"
        )