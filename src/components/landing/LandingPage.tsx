import Image from "next/image";
import Link from "next/link";
import {
  BookOpen,
  Calculator,
  CalendarDays,
  MessageSquare,
  Upload,
} from "lucide-react";

const features = [
  {
    icon: BookOpen,
    title: "Study feed",
    blurb: "Notes, PDFs, and PYQs — tagged by class & subject.",
  },
  {
    icon: Calculator,
    title: "Attendance",
    blurb: "See your % and how many bunks you can still take.",
  },
  {
    icon: CalendarDays,
    title: "Timetable",
    blurb: "Your week in one place — no more scattered screenshots.",
  },
  {
    icon: Upload,
    title: "Upload once",
    blurb: "Share what you have. The whole batch finds it fast.",
  },
];

export function LandingPage() {
  return (
    <div className="min-h-screen bg-black text-[var(--text)]">
      <header className="mx-auto flex w-full max-w-5xl items-center justify-between px-4 py-4 sm:px-6">
        <Link href="/" className="flex items-center gap-2.5" aria-label="Unitians home">
          <Image
            src="/brand/unitians-logo.png"
            alt=""
            width={32}
            height={32}
            className="object-contain"
            priority
          />
          <span className="brand-glow text-sm font-bold tracking-[0.1em]">
            UNITIANS
          </span>
        </Link>
        <div className="flex items-center gap-2">
          <Link href="/login" className="btn btn-ghost h-9 px-3 text-sm">
            Log in
          </Link>
          <Link href="/signup" className="btn btn-primary h-9 px-3 text-sm">
            Sign up
          </Link>
        </div>
      </header>

      <main>
        <section className="landing-hero relative overflow-hidden border-b border-[var(--line)]">
          <div
            className="pointer-events-none absolute inset-0 opacity-70"
            aria-hidden
            style={{
              background:
                "radial-gradient(ellipse 80% 55% at 50% -10%, rgba(0,149,246,0.22), transparent 60%), radial-gradient(ellipse 50% 40% at 90% 30%, rgba(88,195,34,0.08), transparent 55%)",
            }}
          />
          <div className="relative mx-auto flex min-h-[min(78vh,640px)] w-full max-w-5xl flex-col justify-center px-4 py-16 sm:px-6 sm:py-20">
            <p className="mb-3 text-xs font-medium tracking-[0.14em] text-[var(--muted)] uppercase">
              United University
            </p>
            <h1 className="max-w-xl text-4xl font-semibold tracking-tight text-white sm:text-5xl">
              Campus notes, tools &amp; feed —{" "}
              <span className="text-[var(--accent)]">one login</span>
            </h1>
            <p className="mt-4 max-w-md text-base leading-relaxed text-[var(--muted)] sm:text-lg">
              Stop hunting PDFs in WhatsApp at 2 AM. Unitians keeps study
              materials, attendance, and class updates in one place.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <Link href="/signup" className="btn btn-primary h-11 px-5 text-[15px]">
                Get started free
              </Link>
              <Link href="/login" className="btn btn-ghost h-11 px-5 text-[15px]">
                I have an account
              </Link>
            </div>
            <p className="mt-4 flex items-center gap-2 text-xs text-[var(--muted)]">
              <MessageSquare size={14} aria-hidden />
              Built for UU students — share once, help the batch.
            </p>
          </div>
        </section>

        <section className="mx-auto w-full max-w-5xl px-4 py-14 sm:px-6 sm:py-16">
          <h2 className="text-xl font-semibold tracking-tight text-white sm:text-2xl">
            Everything campus life needs
          </h2>
          <p className="mt-2 max-w-lg text-sm text-[var(--muted)]">
            One hub instead of five apps and a buried group chat.
          </p>
          <ul className="mt-8 grid gap-3 sm:grid-cols-2">
            {features.map((f) => {
              const Icon = f.icon;
              return (
                <li
                  key={f.title}
                  className="flex gap-3 rounded-xl border border-[var(--line)] bg-[var(--bg-card)] p-4"
                >
                  <span className="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-[#1a1a1a] text-[var(--accent)]">
                    <Icon size={18} strokeWidth={1.75} aria-hidden />
                  </span>
                  <span>
                    <span className="block text-sm font-semibold text-white">
                      {f.title}
                    </span>
                    <span className="mt-0.5 block text-sm text-[var(--muted)]">
                      {f.blurb}
                    </span>
                  </span>
                </li>
              );
            })}
          </ul>
        </section>

        <section className="border-t border-[var(--line)] bg-[#0a0a0a]">
          <div className="mx-auto flex w-full max-w-5xl flex-col items-start gap-4 px-4 py-12 sm:flex-row sm:items-center sm:justify-between sm:px-6">
            <div>
              <h2 className="text-lg font-semibold text-white">
                Got notes? Upload them.
              </h2>
              <p className="mt-1 text-sm text-[var(--muted)]">
                One PDF today can save someone&apos;s exam week.
              </p>
            </div>
            <Link href="/signup" className="btn btn-primary h-10 shrink-0 px-4">
              Join Unitians
            </Link>
          </div>
        </section>
      </main>

      <footer className="border-t border-[var(--line)] px-4 py-6 text-center text-xs text-[var(--muted)] sm:px-6">
        © {new Date().getFullYear()} Unitians · United University campus hub
      </footer>
    </div>
  );
}
