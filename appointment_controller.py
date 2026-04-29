from __future__ import annotations

from appointments import add_appointment, appointment_conflict_exists


class AppointmentController:
    def create_appointment(
        self,
        appt_datetime: str,
        doctor_name: str,
        patient_name: str,
        doctor_user_id: int,
        patient_user_id: int,
        status: str = "Scheduled",
        actor_user: dict | None = None,
    ) -> tuple[bool, str]:

        if appointment_conflict_exists(appt_datetime, doctor_name):
            return False, "That doctor already has an appointment at this date and time."

        add_appointment(
            appt_datetime=appt_datetime,
            doctor_name=doctor_name,
            patient_name=patient_name,
            doctor_user_id=doctor_user_id,
            patient_user_id=patient_user_id,
            status=status,
            actor_user=actor_user,
        )

        return True, f"Appointment created for {appt_datetime}."
