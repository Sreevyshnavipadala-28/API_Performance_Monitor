import sqlite3
from pathlib import Path

DATABASE = "data/monitor.db"


def get_connection():
    Path("data").mkdir(exist_ok=True)
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS apis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS monitoring_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            api_id INTEGER NOT NULL,
            response_time REAL,
            status_code INTEGER,
            success INTEGER,
            error_message TEXT,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(api_id) REFERENCES apis(id)
        )
    """)

    connection.commit()
    connection.close()


def add_api(name, url):
    connection = get_connection()

    connection.execute(
        "INSERT INTO apis (name, url) VALUES (?, ?)",
        (name, url)
    )

    connection.commit()
    connection.close()


def get_apis():
    connection = get_connection()

    apis = connection.execute("""
        SELECT
            a.id,
            a.name,
            a.url,
            l.response_time,
            l.status_code,
            l.success,
            l.checked_at
        FROM apis a
        LEFT JOIN monitoring_logs l
        ON l.id = (
            SELECT id
            FROM monitoring_logs
            WHERE api_id = a.id
            ORDER BY id DESC
            LIMIT 1
        )
        ORDER BY a.id DESC
    """).fetchall()

    connection.close()

    return apis


def delete_api(api_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM monitoring_logs WHERE api_id = ?",
        (api_id,)
    )

    connection.execute(
        "DELETE FROM apis WHERE id = ?",
        (api_id,)
    )

    connection.commit()
    connection.close()


def save_log(
    api_id,
    response_time,
    status_code,
    success,
    error_message=None
):
    connection = get_connection()

    connection.execute("""
        INSERT INTO monitoring_logs
        (api_id, response_time, status_code, success, error_message)
        VALUES (?, ?, ?, ?, ?)
    """, (
        api_id,
        response_time,
        status_code,
        success,
        error_message
    ))

    connection.commit()
    connection.close()


def get_statistics():
    connection = get_connection()

    total_checks = connection.execute("""
        SELECT COUNT(*) AS count
        FROM monitoring_logs
    """).fetchone()["count"]

    successful = connection.execute("""
        SELECT COUNT(*) AS count
        FROM monitoring_logs
        WHERE success = 1
    """).fetchone()["count"]

    failed = connection.execute("""
        SELECT COUNT(*) AS count
        FROM monitoring_logs
        WHERE success = 0
    """).fetchone()["count"]

    avg_response = connection.execute("""
        SELECT AVG(response_time) AS avg_time
        FROM monitoring_logs
        WHERE response_time IS NOT NULL
    """).fetchone()["avg_time"]

    connection.close()

    success_rate = (
        (successful / total_checks) * 100
        if total_checks > 0
        else 0
    )

    return {
        "total_checks": total_checks,
        "successful": successful,
        "failed": failed,
        "avg_response": round(avg_response or 0, 2),
        "success_rate": round(success_rate, 2)
    }