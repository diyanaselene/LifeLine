import LogoutButton from "@/components/LogoutButton";

export default function PortalShell({ title, username, children }) {
  return (
    <main className="min-h-screen bg-[#f3f5f7] text-slate-800">
      <header className="border-b border-slate-300 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <div>
            <h1 className="text-4xl font-extrabold tracking-tight text-slate-800">
              {title}
              <span className="text-slate-500"> · {username}</span>
            </h1>
          </div>

          <LogoutButton />
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-5 py-6">
        <div className="rounded-md border border-slate-300 bg-white p-6 shadow-sm">
          {children}
        </div>
      </section>
    </main>
  );
}