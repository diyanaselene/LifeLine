"use client";

import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { useState } from "react";

export default function AppointmentFilters() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  const [status, setStatus] = useState(searchParams.get("status") || "All");
  const [fromDate, setFromDate] = useState(searchParams.get("from") || "");
  const [toDate, setToDate] = useState(searchParams.get("to") || "");

  function applyFilter() {
    const params = new URLSearchParams(searchParams.toString());

    if (status && status !== "All") {
      params.set("status", status);
    } else {
      params.delete("status");
    }

    if (fromDate) {
      params.set("from", fromDate);
    } else {
      params.delete("from");
    }

    if (toDate) {
      params.set("to", toDate);
    } else {
      params.delete("to");
    }

    router.push(`${pathname}?${params.toString()}`);
  }

  function clearFilters() {
    const params = new URLSearchParams(searchParams.toString());
    params.delete("status");
    params.delete("from");
    params.delete("to");
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <div className="mb-5 flex flex-wrap items-end gap-3">
      <div className="flex flex-col">
        <label className="mb-1 text-sm font-medium text-slate-700">
          Filter Status
        </label>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="h-11 rounded-md border border-slate-300 bg-[#f7f6f2] px-4 text-base text-slate-800 outline-none focus:border-blue-500"
        >
          <option value="All">All</option>
          <option value="Scheduled">Scheduled</option>
          <option value="Completed">Completed</option>
          <option value="Cancelled">Cancelled</option>
        </select>
      </div>

      <div className="flex flex-col">
        <label className="mb-1 text-sm font-medium text-slate-700">
          From
        </label>
        <input
          type="date"
          value={fromDate}
          onChange={(e) => setFromDate(e.target.value)}
          className="h-11 rounded-md border border-slate-300 bg-white px-4 text-base text-slate-800 outline-none focus:border-blue-500"
        />
      </div>

      <div className="flex flex-col">
        <label className="mb-1 text-sm font-medium text-slate-700">
          To
        </label>
        <input
          type="date"
          value={toDate}
          onChange={(e) => setToDate(e.target.value)}
          className="h-11 rounded-md border border-slate-300 bg-white px-4 text-base text-slate-800 outline-none focus:border-blue-500"
        />
      </div>

      <button
        type="button"
        onClick={applyFilter}
        className="h-11 rounded-md bg-blue-600 px-8 text-base font-semibold text-white transition hover:bg-blue-700"
      >
        Apply
      </button>

      <button
        type="button"
        onClick={clearFilters}
        className="h-11 rounded-md border border-slate-300 bg-slate-100 px-6 text-base font-medium text-slate-700 transition hover:bg-slate-200"
      >
        Clear
      </button>
    </div>
  );
}