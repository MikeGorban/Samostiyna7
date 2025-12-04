import os
import psycopg2
from flask import Flask, request

app = Flask(__name__)

# Читаємо параметри підключення до БД з змінних середовища
DB_NAME = os.environ.get("POSTGRES_DB", "devops_db")
DB_USER = os.environ.get("POSTGRES_USER", "devops_user")
DB_PASSWORD = os.environ.get("POSTGRES_PASSWORD", "devops_pass")
DB_HOST = os.environ.get("POSTGRES_HOST", "localhost")
DB_PORT = os.environ.get("POSTGRES_PORT", "5432")


def get_connection():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )


def init_db():
    """Створюємо таблицю, якщо її ще немає."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            text VARCHAR(255) NOT NULL
        );
        """
    )
    conn.commit()
    cur.close()
    conn.close()


@app.route("/")
def index():
    return "<h1>Hello, DevOps!</h1>"


# Маршрут, який працює з БД:
# GET /messages?text=Привіт – додає запис і показує всі
# GET /messages – просто показує список
@app.route("/messages")
def messages():
    text = request.args.get("text")

    conn = get_connection()
    cur = conn.cursor()

    # Ініціалізуємо таблицю
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            text VARCHAR(255) NOT NULL
        );
        """
    )
    conn.commit()

    if text:
        cur.execute("INSERT INTO messages (text) VALUES (%s);", (text,))
        conn.commit()

    cur.execute("SELECT id, text FROM messages ORDER BY id DESC;")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    html_rows = "".join(f"<li>{row[0]}: {row[1]}</li>" for row in rows)
    return f"""
    <h1>Messages</h1>
    <p>Додати нове: /messages?text=Ваш+текст</p>
    <ul>
        {html_rows}
    </ul>
    """


if __name__ == "__main__":
    port = int(os.environ.get("APP_PORT", 8000))
    # host=0.0.0.0 потрібен, щоб працювало в Docker’і
    app.run(host="0.0.0.0", port=port, debug=True)
