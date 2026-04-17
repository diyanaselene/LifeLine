from __future__ import annotations

from typing import Optional

from db import connection, log_audit_event

APPOINTMENT_FIELDS = (
    "id",
    "appt_datetime",
    "doctor_name",
    "patient_name",
    "doctor_user_id",
    "patient_user_id",
    "status",
)


def appointment_conflict_exists(appt_datetime: str, doctor_name: str, exclude_appt_id: int | None = None) -> bool:
    query = """
        SELECT 1
        FROM appointments
        WHERE appt_datetime = ?
          AND doctor_name = ?
          AND status != 'Cancelled'
    """
    params: list[object] = [appt_datetime, doctor_name]

    if exclude_appt_id is not None:
        query += " AND id != ?"
        params.append(exclude_appt_id)

    query += " LIMIT 1"

    with connection() as conn:
        row = conn.execute(query, params).fetchone()
    return row is not None


def add_appointment(
    appt_datetime: str,
    doctor_name: str,
    patient_name: str,
    doctor_user_id: int,
    patient_user_id: int,
    status: str = "Scheduled",
    actor_user: dict | None = None,
) -> None:
    with connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO appointments (
                appt_datetime,
                doctor_name,
                patient_name,
                doctor_user_id,
                patient_user_id,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (appt_datetime, doctor_name, patient_name, doctor_user_id, patient_user_id, status),
        )
        appt_id = cursor.lastrowid
        conn.commit()

    log_audit_event(
        "CREATE",
        "APPOINTMENT",
        f"Created appointment for patient '{patient_name}' with doctor '{doctor_name}' on {appt_datetime} (status: {status})",
        entity_id=appt_id,
        actor_user=actor_user,
    )


def get_appointment_by_id(appt_id: int) -> Optional[tuple]:
    with connection() as conn:
        return conn.execute(
            """
            SELECT id, appt_datetime, doctor_name, patient_name, doctor_user_id, patient_user_id, status
            FROM appointments
            WHERE id = ?
            """,
            (appt_id,),
        ).fetchone()


def update_appointment(
    appt_id: int,
    appt_datetime: str,
    doctor_name: str,
    patient_name: str,
    doctor_user_id: int,
    patient_user_id: int,
    status: str = "Scheduled",
    actor_user: dict | None = None,
) -> None:
    before = get_appointment_by_id(appt_id)

    with connection() as conn:
        conn.execute(
            """
            UPDATE appointments
            SET appt_datetime = ?,
                doctor_name = ?,
                patient_name = ?,
                doctor_user_id = ?,
                patient_user_id = ?,
                status = ?
            WHERE id = ?
            """,
            (appt_datetime, doctor_name, patient_name, doctor_user_id, patient_user_id, status, appt_id),
        )
        conn.commit()

    after = get_appointment_by_id(appt_id)

    log_audit_event(
        "UPDATE",
        "APPOINTMENT",
        f"Updated appointment #{appt_id}. Before: {before}. After: {after}.",
        entity_id=appt_id,
        actor_user=actor_user,
    )


def delete_appointment(appt_id: int, actor_user: dict | None = None) -> None:
    before = get_appointment_by_id(appt_id)

    with connection() as conn:
        conn.execute("DELETE FROM appointments WHERE id = ?", (appt_id,))
        conn.commit()

    log_audit_event(
        "DELETE",
        "APPOINTMENT",
        f"Deleted appointment #{appt_id}. Previous data: {before}.",
        entity_id=appt_id,
        actor_user=actor_user,
    )


def get_users_by_role(role: str) -> list[tuple[int, str]]:
    with connection() as conn:
        return conn.execute(
            "SELECT id, username FROM users WHERE role = ? ORDER BY username",
            (role,),
        ).fetchall()
    
def search_filter_appointments(
    term: str = "",
    status: str = "All",
    doctor_user_id: int | None = None,
    patient_user_id: int | None = None,
) -> list[tuple]:
    conditions = []
    params: list[object] = []

    if term.strip():
        like_term = f"%{term.strip()}%"
        conditions.append(
            """
            (
                a.patient_name LIKE ?
                OR p.username LIKE ?
                OR a.doctor_name LIKE ?
            )
            """
        )
        params.extend([like_term, like_term, like_term])

    if status != "All":
        conditions.append("a.status = ?")
        params.append(status)

    if doctor_user_id is not None:
        conditions.append("a.doctor_user_id = ?")
        params.append(doctor_user_id)

    if patient_user_id is not None:
        conditions.append("a.patient_user_id = ?")
        params.append(patient_user_id)

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    query = f"""
        SELECT
            a.id,
            a.appt_datetime,
            a.doctor_name,
            a.patient_name,
            p.username AS patient_username,
            a.doctor_user_id,
            a.patient_user_id,
            a.status
        FROM appointments AS a
        JOIN users AS p ON p.id = a.patient_user_id
        {where_clause}
        ORDER BY a.appt_datetime ASC
    """

    with connection() as conn:
        return conn.execute(query, params).fetchall()