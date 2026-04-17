from __future__ import annotations

from appointments import get_users_by_role


def get_role_user_map(role: str) -> dict[str, int]:
    return {username: user_id for user_id, username in get_users_by_role(role)}


def get_patient_assignment_map() -> dict[str, int]:
    patients = get_users_by_role("patient")
    return {f"{username} (id:{user_id})": user_id for user_id, username in patients}
