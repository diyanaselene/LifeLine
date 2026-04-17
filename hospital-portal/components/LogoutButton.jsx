"use client";

import { useRouter } from "next/navigation";

export default function LogoutButton() {
    const router = useRouter();

    function handleLogout() {
    router.push("/login");
    }

    return (
    <button
        type="button"
        onClick={handleLogout}
        className="rounded-md border border-slate-200 bg-slate-100 px-6 py-3 text-lg font-medium text-slate-700 transition hover:bg-slate-200"
    >
        Logout
    </button>
    );
}