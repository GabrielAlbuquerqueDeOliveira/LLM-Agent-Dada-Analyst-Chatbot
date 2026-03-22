class SQLExecutor:

    def __init__(self, connection):

        self.con = connection


    def execute(self, sql):
        """
        Executes SQL query in DuckDB and returns a dataframe.
        """

        result = self.con.execute(sql).fetchdf()

        return result