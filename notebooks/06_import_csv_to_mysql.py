
import pandas as pd
import mysql.connector
from mysql.connector import Error
from getpass import getpass

# 1. CSV file path
file_path = "../data/processed/cleaned_online_retail.csv"

# 2. MySQL connection
connection = None
cursor = None

try:
    print("Connecting to MySQL...")

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=getpass("Enter MySQL password: "),
        database="smartbiz_ai"
    )

    cursor = connection.cursor()

    print("MySQL Connected Successfully!")

    # 3. Check existing records
    cursor.execute("SELECT COUNT(*) FROM online_retail")
    existing_records = cursor.fetchone()[0]

    if existing_records > 0:
        raise RuntimeError(
            "Table already contains data. Import stopped to prevent duplicates."
        )

    # 4. SQL Insert Query
    insert_query = """
    INSERT INTO online_retail
    (
        invoice, stock_code, description, quantity,
        invoice_date, price, customer_id, country,
        revenue, is_cancelled, is_return
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    # 5. Read CSV in batches
    batch_size = 1000
    total_inserted = 0

    for chunk in pd.read_csv(
        file_path,
        chunksize=batch_size
    ):

        # Convert date column
        chunk["InvoiceDate"] = pd.to_datetime(
            chunk["InvoiceDate"],
            errors="raise"
        )

        records = []

        for row in chunk.itertuples(index=False, name=None):

            (
                invoice, stock_code, description, quantity,
                invoice_date, price, customer_id, country,
                revenue, is_cancelled, is_return
            ) = row

            # Preserve missing Customer IDs as NULL
            customer_id = (
                None if pd.isna(customer_id)
                else int(customer_id)
            )

            records.append((
                invoice,
                stock_code,
                None if pd.isna(description) else description,
                int(quantity),
                invoice_date.to_pydatetime(),
                float(price),
                customer_id,
                country,
                float(revenue),
                bool(is_cancelled),
                bool(is_return)
            ))

        # 6. Insert batch into MySQL
        cursor.executemany(insert_query, records)
        connection.commit()

        total_inserted += len(records)

        print(f"Records Imported: {total_inserted:,}")

    print("\n================================")
    print("DATA IMPORT COMPLETED!")
    print("Total Records:", total_inserted)
    print("================================")

except Exception as e:

    if connection and connection.is_connected():
        connection.rollback()

    print("\nIMPORT FAILED!")
    print("Error:", e)

finally:

    if cursor:
        cursor.close()

    if connection and connection.is_connected():
        connection.close()

    print("MySQL Connection Closed.")
