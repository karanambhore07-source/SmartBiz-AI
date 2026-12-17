from flask import Flask, render_template, jsonify, Response, send_from_directory, request
import mysql.connector
import csv
import io
import os
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from werkzeug.utils import secure_filename
import re
import uuid

from .advisor.business_advisor import generate_business_insights

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "port": int(os.getenv("DB_PORT", "4000")),
    "ssl_verify_cert": True
}

app = Flask(__name__)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UPLOAD_DIR = os.path.join(PROJECT_ROOT, "data", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def format_decimal(value):
    return float(value or 0)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/favicon.ico")
def favicon():
    return send_from_directory(
        app.static_folder,
        "favicon.svg",
        mimetype="image/svg+xml"
    )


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
                DATE_FORMAT(invoice_date, '%Y-%m') AS sales_month,
                ROUND(SUM(
                    CASE
                        WHEN is_cancelled = 0 AND is_return = 0
                        THEN revenue ELSE 0
                    END
                ), 2) AS monthly_revenue
            FROM online_retail
            GROUP BY DATE_FORMAT(invoice_date, '%Y-%m')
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


@app.route("/downloads/powerbi")
def download_powerbi():
    powerbi_dir = os.path.join(PROJECT_ROOT, "powerbi")
    return send_from_directory(
        powerbi_dir,
        "SmartBiz_AI_Retail_Sales_Dashboard.pbix",
        as_attachment=True
    )


@app.route("/api/export/csv")
def export_csv():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                invoice,
                stock_code,
                description,
                quantity,
                invoice_date,
                price,
                customer_id,
                country,
                revenue,
                is_cancelled,
                is_return
            FROM online_retail
            ORDER BY invoice_date
        """)

        output = io.StringIO()
        writer = None

        for row in cursor:
            if writer is None:
                writer = csv.DictWriter(output, fieldnames=row.keys())
                writer.writeheader()
            writer.writerow(row)

        response = Response(output.getvalue(), mimetype="text/csv")
        response.headers["Content-Disposition"] = (
            "attachment; filename=smartbiz_retail_analysis.csv"
        )
        return response

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/prediction")
def get_revenue_prediction():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                ROUND(SUM(
                    CASE WHEN is_cancelled = 0 AND is_return = 0
                    THEN revenue ELSE 0 END
                ), 2) AS previous_revenue,
                ROUND(SUM(
                    CASE WHEN is_cancelled = 0 AND is_return = 0
                    THEN quantity ELSE 0 END
                ), 0) AS previous_total_quantity,
                COUNT(DISTINCT CASE WHEN is_cancelled = 0 AND is_return = 0
                    THEN invoice END) AS previous_total_transactions,
                COUNT(DISTINCT CASE WHEN is_cancelled = 0 AND is_return = 0
                    THEN customer_id END) AS previous_total_customers
            FROM online_retail
        """)
        latest = cursor.fetchone()

        model_path = os.path.join(
            PROJECT_ROOT,
            "models",
            "random_forest_revenue_model.pkl"
        )

        try:
            with open(model_path, "rb") as model_file:
                model = pickle.load(model_file)
        except (TypeError, ValueError, AttributeError):
            cursor.execute("""
                SELECT
                    DATE_FORMAT(invoice_date, '%Y-%m') AS sales_month,
                    SUM(CASE WHEN is_cancelled = 0 AND is_return = 0
                        THEN revenue ELSE 0 END) AS revenue,
                    SUM(CASE WHEN is_cancelled = 0 AND is_return = 0
                        THEN quantity ELSE 0 END) AS total_quantity,
                    COUNT(DISTINCT CASE WHEN is_cancelled = 0 AND is_return = 0
                        THEN invoice END) AS total_transactions,
                    COUNT(DISTINCT CASE WHEN is_cancelled = 0 AND is_return = 0
                        THEN customer_id END) AS total_customers
                FROM online_retail
                GROUP BY DATE_FORMAT(invoice_date, '%Y-%m')
                ORDER BY sales_month
            """)
            monthly = pd.DataFrame(cursor.fetchall())

            if len(monthly) < 3:
                raise ValueError("Not enough monthly data to retrain the prediction model")

            monthly["Previous_Revenue"] = monthly["revenue"].shift(1)
            monthly["Previous_Total_Quantity"] = monthly["total_quantity"].shift(1)
            monthly["Previous_Total_Transactions"] = monthly["total_transactions"].shift(1)
            monthly["Previous_Total_Customers"] = monthly["total_customers"].shift(1)
            monthly["Target_Next_Month_Revenue"] = monthly["revenue"].shift(-1)
            training = monthly.dropna().copy()

            feature_columns = [
                "Previous_Revenue",
                "Previous_Total_Quantity",
                "Previous_Total_Transactions",
                "Previous_Total_Customers"
            ]

            model = RandomForestRegressor(
                n_estimators=100,
                max_depth=3,
                random_state=42
            )
            model.fit(training[feature_columns], training["Target_Next_Month_Revenue"])

            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            with open(model_path, "wb") as model_file:
                pickle.dump(model, model_file)

        features = pd.DataFrame([{
            "Previous_Revenue": format_decimal(latest["previous_revenue"]),
            "Previous_Total_Quantity": format_decimal(latest["previous_total_quantity"]),
            "Previous_Total_Transactions": int(latest["previous_total_transactions"] or 0),
            "Previous_Total_Customers": int(latest["previous_total_customers"] or 0)
        }])

        predicted_revenue = float(model.predict(features)[0])

        return jsonify({
            "status": "success",
            "predicted_next_month_revenue": round(predicted_revenue, 2),
            "input_features": features.iloc[0].to_dict()
        })

    except (
        mysql.connector.Error,
        FileNotFoundError,
        OSError,
        pickle.PickleError,
        TypeError,
        ValueError,
        AttributeError
    ) as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def normalize_column_name(value):
    name = re.sub(r"[^a-zA-Z0-9]+", "_", str(value).strip()).strip("_").lower()
    return name or "unnamed_column"


def clean_uploaded_dataframe(frame):
    frame = frame.copy()
    frame.columns = [normalize_column_name(column) for column in frame.columns]
    frame = frame.dropna(how="all")
    frame = frame.drop_duplicates()

    for column in frame.columns:
        if frame[column].dtype == "object":
            frame[column] = frame[column].map(
                lambda value: value.strip() if isinstance(value, str) else value
            )

            numeric = frame[column].astype(str).str.replace(
                r"[$,%\s]", "", regex=True
            )
            numeric = pd.to_numeric(numeric, errors="coerce")
            if numeric.notna().sum() >= max(3, int(len(frame) * 0.6)):
                frame[column] = numeric
                continue

            if any(word in column.lower() for word in ("date", "time", "month")):
                parsed_dates = pd.to_datetime(frame[column], errors="coerce")
                if parsed_dates.notna().sum() >= max(1, int(len(frame) * 0.6)):
                    frame[column] = parsed_dates.dt.strftime("%Y-%m-%d")

    frame = frame.replace({pd.NA: None})
    frame = frame.where(pd.notna(frame), None)
    return frame


def get_uploaded_dataframe():
    cleaned_files = [
        os.path.join(UPLOAD_DIR, name)
        for name in os.listdir(UPLOAD_DIR)
        if name.startswith("cleaned_") and name.endswith(".csv")
    ]
    if not cleaned_files:
        return None

    latest_file = max(cleaned_files, key=os.path.getmtime)
    return pd.read_csv(latest_file)


def build_analysis_suggestions(frame, numeric_columns, text_columns):
    suggestions = []

    def add_suggestion(label, metric=None, dimension=None, chart_type="bar",
                       left=None, operator=None, right=None, aggregation="sum"):
        suggestions.append({
            "label": label,
            "metric": metric,
            "dimension": dimension,
            "chart_type": chart_type,
            "left_column": left,
            "operator": operator,
            "right_column": right,
            "aggregation": aggregation
        })

    quantity = next(
        (column for column in numeric_columns if any(word in column for word in ("quantity", "qty", "units"))),
        None
    )
    price = next(
        (column for column in numeric_columns if any(word in column for word in ("price", "cost", "rate"))),
        None
    )
    revenue = next(
        (column for column in numeric_columns if any(word in column for word in ("revenue", "sales", "amount", "total"))),
        None
    )
    date_column = next(
        (column for column in frame.columns if any(word in column for word in ("date", "month", "time"))),
        None
    )

    if quantity and price:
        add_suggestion(
            f"Calculate sales value: {quantity} × {price}",
            metric=f"{quantity} × {price}",
            left=quantity,
            operator="*",
            right=price
        )
        add_suggestion(
            f"Calculate average unit price: {revenue or quantity} ÷ {quantity}",
            metric=f"{revenue or quantity} ÷ {quantity}",
            left=revenue or quantity,
            operator="/",
            right=quantity,
            aggregation="average"
        )

    if revenue and text_columns:
        add_suggestion(
            f"Compare {revenue} by {text_columns[0]}",
            metric=revenue,
            dimension=text_columns[0]
        )

    if revenue and date_column:
        add_suggestion(
            f"View {revenue} trend by {date_column}",
            metric=revenue,
            dimension=date_column,
            chart_type="line"
        )

    if numeric_columns and text_columns:
        add_suggestion(
            f"Compare {numeric_columns[0]} by {text_columns[0]}",
            metric=numeric_columns[0],
            dimension=text_columns[0]
        )

    if len(numeric_columns) >= 2:
        first, second = numeric_columns[:2]
        add_suggestion(f"Compare {first} + {second}", metric=f"{first} + {second}",
                       left=first, operator="+", right=second)
        add_suggestion(f"Compare {first} − {second}", metric=f"{first} − {second}",
                       left=first, operator="-", right=second)

    if not suggestions and numeric_columns:
        add_suggestion(f"Show total {numeric_columns[0]}", metric=numeric_columns[0])

    return suggestions


@app.route("/api/upload-data", methods=["POST"])
def upload_data():
    uploaded_file = request.files.get("file")
    if uploaded_file is None or uploaded_file.filename == "":
        return jsonify({"status": "error", "message": "Please select a CSV or Excel file."}), 400

    filename = secure_filename(uploaded_file.filename)
    extension = os.path.splitext(filename)[1].lower()
    if extension not in {".csv", ".xlsx", ".xls"}:
        return jsonify({
            "status": "error",
            "message": "Only CSV, XLSX, and XLS files are supported."
        }), 400

    upload_id = uuid.uuid4().hex[:10]
    raw_path = os.path.join(UPLOAD_DIR, f"upload_{upload_id}{extension}")
    uploaded_file.save(raw_path)

    try:
        if extension == ".csv":
            frame = pd.read_csv(raw_path)
        else:
            frame = pd.read_excel(raw_path)
    except Exception as error:
        return jsonify({
            "status": "error",
            "message": f"Could not read the uploaded file: {error}"
        }), 400

    original_rows = len(frame)
    original_columns = len(frame.columns)
    frame = clean_uploaded_dataframe(frame)

    cleaned_path = os.path.join(UPLOAD_DIR, f"cleaned_{upload_id}.csv")
    frame.to_csv(cleaned_path, index=False)

    numeric_columns = frame.select_dtypes(include=["number"]).columns.tolist()
    text_columns = [
        column for column in frame.columns
        if column not in numeric_columns
    ]

    return jsonify({
        "status": "success",
        "filename": filename,
        "cleaned_filename": os.path.basename(cleaned_path),
        "rows": len(frame),
        "columns": len(frame.columns),
        "original_rows": original_rows,
        "original_columns": original_columns,
        "duplicates_removed": max(original_rows - len(frame), 0),
        "numeric_columns": numeric_columns,
        "text_columns": text_columns,
        "column_names": frame.columns.tolist()
    })


@app.route("/api/download-cleaned/<filename>")
def download_cleaned(filename):
    safe_name = secure_filename(filename)
    if not safe_name.startswith("cleaned_"):
        return jsonify({"status": "error", "message": "Invalid cleaned file name."}), 400
    return send_from_directory(UPLOAD_DIR, safe_name, as_attachment=True)


@app.route("/api/analyze-upload")
def analyze_upload():
    frame = get_uploaded_dataframe()
    if frame is None:
        return jsonify({
            "status": "error",
            "message": "Upload a CSV or Excel file first."
        }), 400

    numeric_columns = frame.select_dtypes(include=["number"]).columns.tolist()
    text_columns = [
        column for column in frame.columns
        if column not in numeric_columns
    ]

    kpis = {}
    for column in numeric_columns[:6]:
        kpis[column] = {
            "sum": float(frame[column].fillna(0).sum()),
            "average": float(frame[column].fillna(0).mean()),
            "maximum": float(frame[column].fillna(0).max()),
            "minimum": float(frame[column].fillna(0).min())
        }

    columns = []
    for column in frame.columns:
        values = frame[column].dropna()
        if column in numeric_columns:
            columns.append({
                "name": column,
                "type": "number",
                "minimum": float(values.min()) if not values.empty else 0,
                "maximum": float(values.max()) if not values.empty else 0
            })
        else:
            columns.append({
                "name": column,
                "type": "category",
                "values": [str(value) for value in values.astype(str).unique()[:100]],
                "unique_count": int(values.nunique())
            })

    return jsonify({
        "status": "success",
        "rows": len(frame),
        "columns": len(frame.columns),
        "numeric_columns": numeric_columns,
        "text_columns": text_columns,
        "column_names": frame.columns.tolist(),
        "kpis": kpis,
        "columns": columns,
        "suggestions": build_analysis_suggestions(frame, numeric_columns, text_columns)
    })


@app.route("/api/build-dashboard", methods=["POST"])
def build_dashboard():
    frame = get_uploaded_dataframe()
    if frame is None:
        return jsonify({
            "status": "error",
            "message": "Upload a CSV or Excel file first."
        }), 400

    payload = request.get_json(silent=True) or {}
    command = str(payload.get("command", "")).lower()
    numeric_columns = frame.select_dtypes(include=["number"]).columns.tolist()
    text_columns = [
        column for column in frame.columns
        if column not in numeric_columns
    ]

    matched_metric = payload.get("metric") or next(
        (column for column in numeric_columns if column in command),
        numeric_columns[0] if numeric_columns else None
    )
    if "dimension" in payload:
        matched_dimension = payload.get("dimension")
    else:
        matched_dimension = next(
            (column for column in text_columns if column in command),
            text_columns[0] if text_columns else None
        )

    frame = frame.copy()
    filters = payload.get("filters") or {}
    for column, selected in filters.items():
        if column not in frame.columns or selected in (None, "", []):
            continue
        if isinstance(selected, dict) and column in numeric_columns:
            minimum = selected.get("minimum")
            maximum = selected.get("maximum")
            if minimum not in (None, ""):
                frame = frame[frame[column] >= float(minimum)]
            if maximum not in (None, ""):
                frame = frame[frame[column] <= float(maximum)]
        elif not isinstance(selected, dict):
            frame = frame[frame[column].astype(str) == str(selected)]

    formula_left = payload.get("left_column")
    formula_right = payload.get("right_column")
    formula_operator = payload.get("operator")
    if formula_left or formula_right or formula_operator:
        valid_operators = {"+", "-", "*", "/"}
        if (
            formula_left not in numeric_columns
            or formula_right not in numeric_columns
            or formula_operator not in valid_operators
        ):
            return jsonify({
                "status": "error",
                "message": "Choose two numeric columns and a valid arithmetic operation."
            }), 400

        left_values = frame[formula_left].astype(float)
        right_values = frame[formula_right].astype(float)
        if formula_operator == "+":
            formula_values = left_values + right_values
        elif formula_operator == "-":
            formula_values = left_values - right_values
        elif formula_operator == "*":
            formula_values = left_values * right_values
        else:
            formula_values = left_values.div(right_values.where(right_values != 0))

        calculated_column = "__calculated_measure"
        frame[calculated_column] = formula_values.replace([float("inf"), float("-inf")], pd.NA)
        matched_metric = f"{formula_left} {formula_operator} {formula_right}"
        metric_column = calculated_column
    else:
        metric_column = matched_metric

    if not formula_left and matched_metric is not None and matched_metric not in numeric_columns:
        return jsonify({
            "status": "error",
            "message": "Choose a numeric measure from the uploaded file."
        }), 400
    if matched_dimension is not None and matched_dimension not in frame.columns:
        return jsonify({
            "status": "error",
            "message": "Choose a grouping column from the uploaded file."
        }), 400

    requested_chart = payload.get("chart_type")
    aggregation = payload.get("aggregation", "sum")
    aggregation_functions = {
        "sum": "sum",
        "average": "mean",
        "minimum": "min",
        "maximum": "max",
        "count": "count"
    }
    if aggregation not in aggregation_functions:
        return jsonify({
            "status": "error",
            "message": "Choose a supported aggregation."
        }), 400

    chart_type = "bar"
    if requested_chart in {"bar", "line", "pie", "doughnut"}:
        chart_type = requested_chart
    elif any(word in command for word in ["line", "trend", "over time", "month", "monthwise"]):
        chart_type = "line"
    elif any(word in command for word in ["pie", "share", "percentage", "distribution"]):
        chart_type = "pie"
    elif any(word in command for word in ["donut", "doughnut"]):
        chart_type = "doughnut"
    elif any(word in command for word in ["bar", "column"]):
        chart_type = "bar"

    if metric_column is None or metric_column not in frame.columns:
        labels = []
        values = []
    elif matched_dimension is not None:
        grouped = (
            frame.groupby(matched_dimension, dropna=True)[metric_column]
            .agg(aggregation_functions[aggregation])
            .sort_values(ascending=False)
            .head(20)
        )
        labels = [str(value) for value in grouped.index.tolist()]
        values = [float(value) for value in grouped.values.tolist()]
    else:
        labels = ["Total"]
        series = frame[metric_column].dropna()
        if aggregation == "sum":
            result = series.sum()
        elif aggregation == "average":
            result = series.mean()
        elif aggregation == "minimum":
            result = series.min()
        elif aggregation == "maximum":
            result = series.max()
        else:
            result = series.count()
        values = [float(result)] if pd.notna(result) else []
        if not values:
            labels = []

    kpis = []
    for column in numeric_columns[:4]:
        kpis.append({
            "label": column.replace("_", " ").title(),
            "value": float(frame[column].fillna(0).sum())
        })

    return jsonify({
        "status": "success",
        "title": (
            f"{matched_metric.replace('_', ' ').title()} by "
            f"{matched_dimension.replace('_', ' ').title()}"
            if matched_metric and matched_dimension
            else "Uploaded Data Dashboard"
        ),
        "chart_type": chart_type,
        "labels": labels,
        "values": values,
        "metric": matched_metric,
        "dimension": matched_dimension,
        "aggregation": aggregation,
        "formula": (
            {"left": formula_left, "operator": formula_operator, "right": formula_right}
            if formula_left and formula_right and formula_operator
            else None
        ),
        "kpis": kpis,
        "rows": len(frame),
        "columns": len(frame.columns)
    })


if __name__ == "__main__":
    app.run(debug=True)