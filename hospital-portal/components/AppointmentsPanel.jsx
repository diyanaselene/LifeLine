import AppointmentFilters from "@/components/AppointmentFilters";

export default function AppointmentsPanel({
  heading,
  subheading,
  appointments,
  status = "All",
}) {
  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-slate-800">{heading}</h2>
        <p className="mt-2 text-lg text-slate-500">{subheading}</p>
      </div>


    <AppointmentFilters />


      <div className="overflow-hidden rounded-md border border-slate-300 bg-white">
        <table className="min-w-full border-collapse">
          <thead className="bg-slate-100">
            <tr className="text-left text-lg font-bold text-slate-800">
              <th className="px-5 py-4">Date / Time</th>
              <th className="px-5 py-4">Doctor</th>
              <th className="px-5 py-4">Patient</th>
              <th className="px-5 py-4">Status</th>
            </tr>
          </thead>

          <tbody>
            {appointments.length === 0 ? (
              <tr>
                <td
                  colSpan={4}
                  className="px-5 py-8 text-base text-slate-500"
                >
                  No appointments found.
                </td>
              </tr>
            ) : (
              appointments.map((appt) => (
                <tr key={appt.id} className="border-t border-slate-200">
                  <td className="px-5 py-3 text-base text-slate-700">
                    {appt.appt_datetime}
                  </td>
                  <td className="px-5 py-3 text-base text-slate-700">
                    {appt.doctor_name}
                  </td>
                  <td className="px-5 py-3 text-base text-slate-700">
                    {appt.patient_name}
                  </td>
                  <td className="px-5 py-3">
                    <StatusBadge status={appt.status} />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function StatusBadge({ status }) {
  const styles = {
    Scheduled: "bg-blue-100 text-blue-800 border-blue-200",
    Completed: "bg-emerald-100 text-emerald-800 border-emerald-200",
    Cancelled: "bg-rose-100 text-rose-800 border-rose-200",
  };

  return (
    <span
      className={`inline-flex rounded-full border px-3 py-1 text-sm font-semibold ${
        styles[status] || "bg-slate-100 text-slate-700 border-slate-200"
      }`}
    >
      {status}
    </span>
  );
}