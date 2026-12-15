from flask import Flask, render_template, jsonify
import mysql.connector
from db_config import DB_CONFIG
from advisor.business_advisor import generate_business_insights

app = Flask(__name__)


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "status": "success",
        "application": "SmartBiz-AI",
        "message": "Flask backend is running"
    }


@app.route("/api/kpis")
def get_kpis():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                ROUND(SUM(
                    CASE
                        WHEN is_cancelled = 0 AND is_return = 0
                        THEN revenue ELSE 0
                    END
                ), 2) AS total_revenue,

                COUNT(DISTINCT CASE
                    WHEN is_cancelled = 0 AND is_return = 0
                    THEN customer_id
                END) AS total_customers,

                COUNT(DISTINCT CASE
                    WHEN is_cancelled = 0 AND is_return = 0
                    THEN invoice
                END) AS total_transactions

            FROM online_retail
        """

        cursor.execute(query)
        result = cursor.fetchone()

        return jsonify(result)

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/monthly-revenue")
def get_monthly_revenue():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                DATE_FORMAT(invoice_date, '%%Y-%%m') AS sales_month,
                ROUND(SUM(
                    CASE
                        WHEN is_cancelled = 0 AND is_return = 0
                        THEN revenue ELSE 0
                    END
                ), 2) AS monthly_revenue
            FROM online_retail
            GROUP BY DATE_FORMAT(invoice_date, '%%Y-%%m')
            HAVING SUM(
                CASE
                    WHEN is_cancelled = 0 AND is_return = 0
                    THEN 1 ELSE 0
                END
            ) > 0
            ORDER BY sales_month
        """)

        return jsonify(cursor.fetchall())

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/business-advisor")
def business_advisor():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                ROUND(SUM(
                    CASE
                        WHEN is_cancelled = 0 AND is_return = 0
                        THEN revenue ELSE 0
                    END
                ), 2) AS total_revenue,

                COUNT(DISTINCT CASE
                    WHEN is_cancelled = 0 AND is_return = 0
                    THEN customer_id
                END) AS total_customers,

                COUNT(DISTINCT CASE
                    WHEN is_cancelled = 0 AND is_return = 0
                    THEN invoice
                END) AS total_transactions

            FROM online_retail
        """

        cursor.execute(query)
        business_data = cursor.fetchone()

        insights = generate_business_insights(business_data)

        return jsonify({
            "status": "success",
            "business_data": business_data,
            "insights": insights
        })

    except mysql.connector.Error as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(debug=True)