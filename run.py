from dotenv import load_dotenv

from src.data.duckdb_connection import DuckDBConnection
from src.data.dataset_loader import DatasetLoader
from src.workflow.orchestrator import Orchestrator

load_dotenv()


def main():

    db = DuckDBConnection()
    con = db.get_connection()

    loader = DatasetLoader(con)

    loader.register_csv(
        "data",
        "src/data/data.csv"
    )

    orchestrator = Orchestrator(con)

    question = "average idade by cidade"

    result = orchestrator.run_query(question)

    print(result)


if __name__ == "__main__":
    main()