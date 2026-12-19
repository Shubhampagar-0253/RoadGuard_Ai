import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "roadguard.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

existing_columns = {
    row[1]
    for row in cursor.execute(
        "PRAGMA table_info(inspections)"
    ).fetchall()
}

new_columns = {
    "original_image_path": "VARCHAR(500)",
    "annotated_image_path": "VARCHAR(500)"
}

for column_name, column_type in new_columns.items():
    if column_name not in existing_columns:
        cursor.execute(
            f"ALTER TABLE inspections ADD COLUMN "
            f"{column_name} {column_type}"
        )
        print(f"Added column: {column_name}")
    else:
        print(f"Column already exists: {column_name}")

connection.commit()
connection.close()

print("Database migration completed!")