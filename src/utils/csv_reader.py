
import csv


def read_reviews(file_path: str) -> list[dict]:
    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required_columns = {"media_id", "rating", "comment"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "CSV must contain media_id, rating and comment columns."
            )

        return list(reader)
