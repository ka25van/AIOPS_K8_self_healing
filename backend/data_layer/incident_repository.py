from .database import get_connection

def save_incident(incident):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO incidents (type, resource_name, namespace, reason, severity)
        VALUES (?, ?, ?, ?, ?)
    """, (
        incident.get("type"),
        incident.get("pod") or incident.get("deployment"),
        incident.get("namespace", "default"),
        incident.get("reason", ""),
        incident.get("severity")
    ))

    conn.commit()
    conn.close()


def get_all_incidents():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM incidents ORDER BY created_at DESC")
    rows = cursor.fetchall()

    conn.close()
    return rows