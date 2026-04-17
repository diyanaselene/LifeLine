import db from "@/lib/db";
import PortalShell from "@/components/PortalShell";
import AppointmentsPanel from "@/components/AppointmentsPanel";

export default async function PatientPage({ searchParams }) {
const params = await searchParams;
const userId = Number(params.userId);
const status = params.status || "All";
const fromDate = params.from || "";
const toDate = params.to || "";

const patient = db
.prepare("SELECT id, username FROM users WHERE id = ? AND role = 'patient'")
.get(userId);

if (!patient) {
return (
    <main className="min-h-screen bg-[#f3f5f7] p-8 text-slate-800">
    Patient not found.
    </main>
);
}

let query = `
SELECT
    id,
    appt_datetime,
    doctor_name,
    patient_name,
    status
FROM appointments
WHERE patient_user_id = ?
`;

const queryParams = [userId];

if (status !== "All") {
    query += " AND status = ?";
    queryParams.push(status);
}

if (fromDate) {
    query += " AND date(appt_datetime) >= date(?)";
    queryParams.push(fromDate);
}

if (toDate) {
    query += " AND date(appt_datetime) <= date(?)";
    queryParams.push(toDate);
}

query += " ORDER BY appt_datetime ASC";

const appointments = db.prepare(query).all(...queryParams);

return (
<PortalShell title="My Appointments" username={patient.username}>
    <AppointmentsPanel
    heading="My Appointments"
    subheading=""
    appointments={appointments}
    status={status}
    />
</PortalShell>
);
}