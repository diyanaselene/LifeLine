"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const router = useRouter();

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      const res = await fetch("/api/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ username, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.message || "Invalid username or password.");
        setIsLoading(false);
        return;
      }

      const user = data.user;

      if (user.role === "doctor") {
        router.push(`/doctor?userId=${user.id}`);
      } else if (user.role === "patient") {
        router.push(`/patient?userId=${user.id}`);
      } else {
        setError("This web portal is only available for doctors and patients.");
        setIsLoading(false);
      }
    } catch {
      setError("Something went wrong while signing in.");
      setIsLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f3f5f7] px-4 py-10 text-slate-800">
      <div className="mx-auto flex min-h-[80vh] max-w-6xl items-center justify-center">
        <div className="grid w-full max-w-5xl overflow-hidden rounded-md border border-slate-300 bg-white shadow-sm md:grid-cols-[1.1fr_0.9fr]">
          <section className="border-b border-slate-200 bg-white p-8 md:border-b-0 md:border-r md:p-12  flex items-center justify-center">
            <div className="max-w-xl">
              <p className="text-sm font-semibold uppercase tracking-[0.2em] text-blue-600">
                Life Line
              </p>

              <h1 className="mt-4 text-4xl font-extrabold tracking-tight text-slate-800 md:text-5xl">
                Hospital Portal
              </h1>

              
            </div>
          </section>

          <section className="bg-[#f8fafc] p-8 md:p-12">
            <div className="mx-auto max-w-md">
              <h2 className="text-3xl font-bold text-slate-800">Sign In</h2>
              <p className="mt-2 text-base text-slate-500">
                Enter your username and password to continue.
              </p>

              <form onSubmit={handleSubmit} className="mt-8 space-y-5">
                <div>
                  <label
                    htmlFor="username"
                    className="mb-2 block text-sm font-semibold text-slate-700"
                  >
                    Username
                  </label>
                  <input
                    id="username"
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    autoComplete="username"
                    className="h-12 w-full rounded-md border border-slate-300 bg-white px-4 text-base text-slate-800 outline-none transition focus:border-blue-500"
                    placeholder="Enter username"
                  />
                </div>

                <div>
                  <label
                    htmlFor="password"
                    className="mb-2 block text-sm font-semibold text-slate-700"
                  >
                    Password
                  </label>
                  <input
                    id="password"
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    autoComplete="current-password"
                    className="h-12 w-full rounded-md border border-slate-300 bg-white px-4 text-base text-slate-800 outline-none transition focus:border-blue-500"
                    placeholder="Enter password"
                  />
                </div>

                {error ? (
                  <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                    {error}
                  </div>
                ) : null}

                <button
                  type="submit"
                  disabled={isLoading}
                  className="h-12 w-full rounded-md bg-blue-600 px-6 text-base font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isLoading ? "Signing In..." : "Sign In"}
                </button>
              </form>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}