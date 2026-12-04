"use client";

import Image from "next/image";
import Link from "next/link";
import dynamic from "next/dynamic";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import {
  Bell,
  BookOpen,
  Calculator,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  Home,
  Image as ImageIcon,
  LogOut,
  Menu,
  MessageSquare,
  PlusSquare,
  Search,
  Settings,
  Star,
  UserPlus,
  UserRound,
  Wrench,
  X,
} from "lucide-react";
import { notifyFeedUpdated } from "@/lib/feed";
import { Avatar } from "@/components/ui/Badge";
import { useAuth, useDemoCatalog } from "@/lib/auth-context";
import { countPendingFriendRequests } from "@/lib/friends";
import { countUnreadNotifications } from "@/lib/notifications";
import { countUnreadMessages, subscribeInbox } from "@/lib/messages";
import { enablePushNotifications, pushSupported } from "@/lib/push";
import {
  setPushEnabledPref,
  shouldShowPushPrompt,
} from "@/lib/push-prefs";
import { demoUnreadMessageCount } from "@/lib/demo-store";
import { ShellProvider, useShell } from "@/lib/shell-context";
import { verificationReminder } from "@/lib/verification";

const Composer = dynamic(
  () =>
    import("@/components/feed/Composer").then((m) => ({
      default: m.Composer,
    })),
  { ssr: false }
);

const FriendRequestsPanel = dynamic(
  () =>
    import("@/components/social/FriendRequests").then((m) => ({
      default: m.FriendRequestsPanel,
    })),
  { ssr: false }
);

const tools = [
  { href: "/tools/image-finder", label: "Image Finder", icon: ImageIcon },
  { href: "/tools/attendance", label: "Attendance", icon: Calculator },
  { href: "/tools/timetable", label: "Timetable", icon: CalendarDays },
  { href: "/tools/favourites", label: "Favourites", icon: Star },
  { href: "/tools/study-materials", label: "Study Materials", icon: BookOpen },
  {
    href: "/tools/announcements",
    label: "Class announcements",
    icon: Bell,
    staffOnly: true as const,
  },
];

const COLLAPSED = 56;
const EXPANDED = 200;

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <ShellProvider>
      <AppShellInner>{children}</AppShellInner>
    </ShellProvider>
  );
}

function AppShellInner({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout, demoMode } = useAuth();
  const catalog = useDemoCatalog();
  const {
    composerOpen,
    openComposer,
    closeComposer,
    requestsOpen,
    openRequests,
    closeRequests,
  } = useShell();

  const [railOpen, setRailOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [toolsHover, setToolsHover] = useState(false);

  useEffect(() => {
    closeComposer();
    closeRequests();
    setMobileOpen(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pathname]);

  useEffect(() => {
    if (!composerOpen && !requestsOpen && !mobileOpen) return;
    function onKey(e: KeyboardEvent) {
      if (e.key !== "Escape") return;
      if (composerOpen) closeComposer();
      if (requestsOpen) closeRequests();
      if (mobileOpen) setMobileOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [composerOpen, requestsOpen, mobileOpen, closeComposer, closeRequests]);

  useEffect(() => {
    if (!mobileOpen) return;
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = prev;
    };
  }, [mobileOpen]);

  const [pendingCount, setPendingCount] = useState(0);
  const [notifCount, setNotifCount] = useState(0);
  const [msgCount, setMsgCount] = useState(0);
  const [isStaff, setIsStaff] = useState(false);
  const [showPushPrompt, setShowPushPrompt] = useState(false);
  const [pushBusy, setPushBusy] = useState(false);
  const [pushError, setPushError] = useState("");

  useEffect(() => {
    if (!user) {
      setPendingCount(0);
      return;
    }

    function refreshPending() {
      if (!user) return;
      if (demoMode) {
        setPendingCount(
          catalog.friendRequests.filter(
            (r) => r.to_user_id === user.id && r.status === "pending"
          ).length
        );
        return;
      }
      void countPendingFriendRequests(user.id).then((n) => {
        setPendingCount(n);
      });
    }

    refreshPending();
    window.addEventListener("uu-friends-updated", refreshPending);
    return () => {
      window.removeEventListener("uu-friends-updated", refreshPending);
    };
  }, [user, demoMode, catalog.friendRequests]);

  useEffect(() => {
    if (!user) {
      setNotifCount(0);
      setIsStaff(false);
      return;
    }
    let cancelled = false;

    function refreshNotifs() {
      if (!user) return;
      void countUnreadNotifications(user.id).then((n) => {
        if (!cancelled) setNotifCount(n);
      });
    }

    refreshNotifs();
    window.addEventListener("uu-notifications-updated", refreshNotifs);
    void (async () => {
      if (user.is_admin) {
        if (!cancelled) setIsStaff(true);
        return;
      }
      const { fetchMyClassRoles } = await import("@/lib/announcements");
      const roles = await fetchMyClassRoles(user.id);
      if (!cancelled) {
        setIsStaff(
          roles.some((r) => r.role === "cr" || r.role === "professor")
        );
      }
    })();
    return () => {
      cancelled = true;
      window.removeEventListener("uu-notifications-updated", refreshNotifs);
    };
  }, [user, demoMode, catalog.roles]);

  useEffect(() => {
    if (!user) {
      setMsgCount(0);
      return;
    }
    if (demoMode) {
      setMsgCount(demoUnreadMessageCount(user.id));
      return;
    }
    let cancelled = false;
    const refresh = () => {
      void countUnreadMessages(user.id).then((n) => {
        if (!cancelled) setMsgCount(n);
      });
    };
    refresh();
    const unsub = subscribeInbox(user.id, refresh);
    const onLocal = () => refresh();
    window.addEventListener("unitians:messages-changed", onLocal);
    return () => {
      cancelled = true;
      unsub();
      window.removeEventListener("unitians:messages-changed", onLocal);
    };
  }, [user, demoMode, catalog.messages, catalog.conversations]);

  useEffect(() => {
    if (!user || typeof window === "undefined") {
      setShowPushPrompt(false);
      return;
    }
    if (!pushSupported()) {
      setShowPushPrompt(false);
      return;
    }
    setShowPushPrompt(shouldShowPushPrompt());
  }, [user]);

  const reminder = user ? verificationReminder(user) : null;
  const profileHref = user ? `/profile/${user.username}` : "/login";
  const railW = railOpen ? EXPANDED : COLLAPSED;

  const visibleTools = useMemo(
    () => tools.filter((t) => !("staffOnly" in t && t.staffOnly) || isStaff),
    [isStaff]
  );

  const primaryLinks = useMemo(
    () => [
      { href: "/home", label: "Home", icon: Home },
      { href: "/search", label: "Search", icon: Search },
      { href: "/messages", label: "Messages", icon: MessageSquare },
      { href: "/notifications", label: "Notifications", icon: Bell },
      ...(user?.is_admin
        ? [{ href: "/admin", label: "Admin", icon: Settings }]
        : []),
    ],
    [user?.is_admin]
  );

  const drawerLinks = useMemo(
    () => [
      ...primaryLinks.slice(0, 4),
      { href: "/tools", label: "Tools", icon: Wrench },
      ...primaryLinks.slice(4),
    ],
    [primaryLinks]
  );

  async function handleLogout() {
    await logout();
    setMobileOpen(false);
    router.push("/login");
  }

  return (
    <div className="min-h-screen bg-black text-[var(--text)]">
      {/* Desktop sidebar */}
      <aside
        style={{ width: railW }}
        className="fixed inset-y-0 left-0 z-30 hidden flex-col border-r border-[var(--line)] bg-black transition-[width] duration-150 ease-out md:flex"
      >
        <div className="flex h-14 items-center justify-center">
          <Link href="/home" title="Unitians">
            <Image
              src="/brand/unitians-logo.png"
              alt="Unitians"
              width={26}
              height={26}
              className="object-contain"
              priority
            />
          </Link>
        </div>

        <nav className="flex flex-1 flex-col gap-0.5 px-1.5">
          {primaryLinks.map((item) => (
            <RailLink
              key={item.href}
              href={item.href}
              icon={item.icon}
              label={item.label}
              active={
                item.href === "/home"
                  ? pathname === "/home"
                  : pathname.startsWith(item.href)
              }
              expanded={railOpen}
            />
          ))}

          <div
            className="relative mt-1"
            onMouseEnter={() => setToolsHover(true)}
            onMouseLeave={() => setToolsHover(false)}
          >
            <Link
              href="/tools"
              title="Tools"
              className={`rail-item ${railOpen ? "expanded" : "mx-auto"} ${
                pathname.startsWith("/tools") ? "active" : ""
              }`}
            >
              <Wrench size={20} strokeWidth={1.75} className="shrink-0" />
              {railOpen && <span className="truncate text-sm">Tools</span>}
            </Link>

            {(toolsHover || railOpen) && (
              <div
                className={
                  railOpen
                    ? "mt-0.5 space-y-0.5"
                    : "absolute top-0 left-[calc(100%+6px)] z-40 w-44 rounded-lg border border-[var(--line)] bg-[#121212] p-1 shadow-xl"
                }
              >
                {!railOpen && (
                  <p className="px-2 py-1 text-[11px] text-[var(--muted)]">Tools</p>
                )}
                <Link
                  href="/tools"
                  className={`flex items-center gap-3 rounded-md px-2.5 py-2 text-sm ${
                    pathname === "/tools"
                      ? "bg-[#1a1a1a] text-white"
                      : "text-[var(--muted)] hover:bg-[#1a1a1a] hover:text-white"
                  }`}
                >
                  <Wrench size={17} strokeWidth={1.75} className="shrink-0" />
                  <span>All tools</span>
                </Link>
                {visibleTools.map((t) => {
                  const Icon = t.icon;
                  const active = pathname === t.href;
                  return (
                    <Link
                      key={t.href}
                      href={t.href}
                      className={`flex items-center gap-3 rounded-md px-2.5 py-2 text-sm ${
                        active
                          ? "bg-[#1a1a1a] text-white"
                          : "text-[var(--muted)] hover:bg-[#1a1a1a] hover:text-white"
                      }`}
                    >
                      <Icon size={17} strokeWidth={1.75} className="shrink-0" />
                      <span>{t.label}</span>
                    </Link>
                  );
                })}
              </div>
            )}
          </div>
        </nav>

        <div className="border-t border-[var(--line)] p-1.5">
          {user && (
            <button
              type="button"
              title="Log out"
              className={`rail-item ${railOpen ? "expanded" : "mx-auto"}`}
              onClick={handleLogout}
            >
              <LogOut size={18} strokeWidth={1.75} className="shrink-0" />
              {railOpen && <span className="truncate text-sm">Log out</span>}
            </button>
          )}
        </div>

        <button
          type="button"
          aria-label={railOpen ? "Collapse sidebar" : "Expand sidebar"}
          onClick={() => setRailOpen((v) => !v)}
          className="absolute top-1/2 -right-3 z-40 grid h-6 w-6 -translate-y-1/2 place-items-center rounded-full border border-[var(--line)] bg-[#121212] text-[var(--muted)] hover:text-white"
        >
          {railOpen ? <ChevronLeft size={12} /> : <ChevronRight size={12} />}
        </button>
      </aside>

      {/* Top bar: Search + Messages (profile slot → Messages) */}
      <header
        className="sticky top-0 z-30 flex h-12 items-center justify-between border-b border-[var(--line)] bg-black/95 px-2 backdrop-blur md:ml-[var(--rail-w)] md:justify-end"
        style={{ ["--rail-w" as string]: `${railW}px` }}
      >
        <button
          type="button"
          aria-label="Open menu"
          className="grid h-10 w-10 place-items-center rounded-lg hover:bg-[#1a1a1a] md:hidden"
          onClick={() => setMobileOpen(true)}
        >
          <Menu size={22} strokeWidth={1.75} />
        </button>
        <Link href="/home" className="flex items-center gap-2 md:hidden">
          <span className="brand-glow text-[15px] font-bold tracking-[0.08em]">
            UNITIANS
          </span>
        </Link>
        <div className="flex items-center gap-0.5">
          <Link
            href="/search"
            className={`grid h-10 w-10 place-items-center rounded-lg hover:bg-[#1a1a1a] ${
              pathname.startsWith("/search") ? "text-white" : "text-[var(--text)]"
            }`}
            aria-label="Search"
            title="Search"
          >
            <Search size={22} strokeWidth={pathname.startsWith("/search") ? 2.25 : 1.75} />
          </Link>
          <Link
            href="/notifications"
            className={`relative grid h-10 w-10 place-items-center rounded-lg hover:bg-[#1a1a1a] ${
              pathname.startsWith("/notifications")
                ? "text-white"
                : "text-[var(--text)]"
            }`}
            aria-label="Notifications"
            title="Notifications"
          >
            <Bell
              size={22}
              strokeWidth={pathname.startsWith("/notifications") ? 2.25 : 1.75}
            />
            {notifCount > 0 ? (
              <span className="absolute top-1.5 right-1.5 grid h-4 min-w-4 place-items-center rounded-full bg-[var(--danger)] px-1 text-[10px] font-bold text-white">
                {notifCount > 9 ? "9+" : notifCount}
              </span>
            ) : null}
          </Link>
          <Link
            href="/messages"
            className={`relative grid h-10 w-10 place-items-center rounded-lg hover:bg-[#1a1a1a] ${
              pathname.startsWith("/messages") ? "text-white" : "text-[var(--text)]"
            }`}
            aria-label="Messages"
            title="Messages"
          >
            <MessageSquare
              size={22}
              strokeWidth={pathname.startsWith("/messages") ? 2.25 : 1.75}
            />
            {msgCount > 0 ? (
              <span className="absolute top-1.5 right-1.5 grid h-4 min-w-4 place-items-center rounded-full bg-[var(--danger)] px-1 text-[10px] font-bold text-white">
                {msgCount > 9 ? "9+" : msgCount}
              </span>
            ) : null}
          </Link>
        </div>
      </header>

      {/* Mobile slide-out drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <button
            type="button"
            aria-label="Close menu overlay"
            className="absolute inset-0 bg-black/60"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="absolute inset-y-0 left-0 flex w-[min(84vw,300px)] flex-col border-r border-[var(--line)] bg-[#0a0a0a] shadow-2xl">
            <div className="flex h-12 items-center justify-between border-b border-[var(--line)] px-3">
              <span className="brand-glow text-sm font-bold tracking-[0.08em]">
                UNITIANS
              </span>
              <button
                type="button"
                aria-label="Close menu"
                className="grid h-9 w-9 place-items-center rounded-lg hover:bg-[#1a1a1a]"
                onClick={() => setMobileOpen(false)}
              >
                <X size={18} />
              </button>
            </div>
            <nav className="flex-1 space-y-0.5 overflow-y-auto p-2">
              {drawerLinks.map((item) => {
                const Icon = item.icon;
                const active =
                  item.href === "/home"
                    ? pathname === "/home"
                    : pathname.startsWith(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-3 rounded-lg px-3 py-3 text-sm ${
                      active
                        ? "bg-[#1a1a1a] text-white"
                        : "text-[var(--muted)] hover:bg-[#141414] hover:text-white"
                    }`}
                  >
                    <Icon size={20} strokeWidth={1.75} className="shrink-0" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
              <p className="px-3 pt-3 pb-1 text-[11px] font-medium tracking-wide text-[var(--muted)] uppercase">
                Campus tools
              </p>
              {visibleTools.map((t) => {
                const Icon = t.icon;
                const active = pathname === t.href;
                return (
                  <Link
                    key={t.href}
                    href={t.href}
                    className={`flex items-center gap-3 rounded-lg px-3 py-3 text-sm ${
                      active
                        ? "bg-[#1a1a1a] text-white"
                        : "text-[var(--muted)] hover:bg-[#141414] hover:text-white"
                    }`}
                  >
                    <Icon size={20} strokeWidth={1.75} className="shrink-0" />
                    <span>{t.label}</span>
                  </Link>
                );
              })}
            </nav>
            {user && (
              <div className="border-t border-[var(--line)] p-2">
                <button
                  type="button"
                  className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm text-[var(--muted)] hover:bg-[#141414] hover:text-white"
                  onClick={handleLogout}
                >
                  <LogOut size={18} strokeWidth={1.75} className="shrink-0" />
                  <span>Log out</span>
                </button>
              </div>
            )}
          </aside>
        </div>
      )}

      <div
        className="shell-main transition-[padding-left] duration-150 ease-out"
        style={{ ["--rail-w" as string]: `${railW}px` }}
      >
        <div className="mx-auto w-full max-w-[630px]">
          {reminder && (
            <div className="mx-3 mt-3 rounded-lg border border-[var(--line)] bg-[#121212] px-3 py-2 text-xs text-[var(--muted)] md:mx-0">
              {reminder}{" "}
              <Link href="/profile/settings" className="text-[var(--accent)]">
                Account settings
              </Link>
            </div>
          )}
          {showPushPrompt && user ? (
            <div className="mx-3 mt-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[var(--line)] bg-[#121212] px-3 py-2 text-xs text-[var(--muted)] md:mx-0">
              <p>Turn on phone alerts?</p>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  className="rounded-md px-2 py-1 text-[var(--muted)] hover:text-white"
                  onClick={() => {
                    try {
                      localStorage.setItem(
                        "unitians-push-prompt-dismissed",
                        "1"
                      );
                    } catch {
                      /* ignore */
                    }
                    setShowPushPrompt(false);
                  }}
                >
                  Not now
                </button>
                <button
                  type="button"
                  className="rounded-md bg-[var(--accent)] px-2.5 py-1 font-medium text-black disabled:opacity-60"
                  disabled={pushBusy}
                  onClick={() => {
                    void (async () => {
                      setPushBusy(true);
                      setPushError("");
                      const res = await enablePushNotifications(user.id);
                      setPushBusy(false);
                      if (!res.ok) {
                        console.warn(res.error);
                        setPushError(res.error || "Could not enable alerts");
                        return;
                      }
                      setPushEnabledPref(true);
                      try {
                        localStorage.setItem(
                          "unitians-push-prompt-dismissed",
                          "1"
                        );
                      } catch {
                        /* ignore */
                      }
                      setShowPushPrompt(false);
                    })();
                  }}
                >
                  {pushBusy ? "Enabling…" : "Enable"}
                </button>
              </div>
              {pushError ? (
                <p className="mt-2 text-[11px] text-[var(--danger)]">{pushError}</p>
              ) : null}
            </div>
          ) : null}
          {children}
        </div>
      </div>

      <nav className="footer-nav fixed inset-x-0 bottom-0 z-40 h-12" aria-label="Primary">
        <div className="mx-auto grid h-full max-w-[630px] grid-cols-5">
          <FooterItem
            href="/home"
            icon={Home}
            active={pathname === "/home"}
            label="Home"
          />
          <FooterItem
            href="/tools"
            icon={Wrench}
            active={pathname.startsWith("/tools")}
            label="Tools"
          />
          <button
            type="button"
            aria-label="Create post"
            onClick={openComposer}
            className="flex items-center justify-center text-[var(--text)]"
          >
            <PlusSquare size={24} strokeWidth={1.75} />
          </button>
          <button
            type="button"
            aria-label="Friend requests"
            onClick={openRequests}
            className={`relative flex items-center justify-center ${
              requestsOpen ? "text-white" : "text-[var(--text)]"
            }`}
          >
            <UserPlus size={24} strokeWidth={1.75} />
            {pendingCount > 0 && (
              <span className="absolute top-1 right-[calc(50%-14px)] grid h-4 min-w-4 place-items-center rounded-full bg-[var(--danger)] px-1 text-[10px] font-bold text-white">
                {pendingCount}
              </span>
            )}
          </button>
          <FooterItem
            href={profileHref}
            icon={UserRound}
            active={pathname.startsWith("/profile")}
            label="Profile"
            avatar={
              user ? (
                <Avatar name={user.display_name} url={user.avatar_url} size={24} />
              ) : undefined
            }
          />
        </div>
      </nav>

      {composerOpen && (
        <div
          className="modal-backdrop"
          onClick={closeComposer}
          role="presentation"
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Create post"
            className="card w-full max-w-lg overflow-hidden rounded-t-xl sm:rounded-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-[var(--line)] px-4 py-3">
              <h2 className="text-[15px] font-semibold">Create post</h2>
              <button className="icon-btn" onClick={closeComposer} aria-label="Close">
                <X size={18} />
              </button>
            </div>
            <div className="p-4">
              <Composer
                onPosted={() => {
                  notifyFeedUpdated();
                  closeComposer();
                  if (pathname !== "/home") router.push("/home");
                }}
              />
            </div>
          </div>
        </div>
      )}

      {requestsOpen && (
        <div
          className="fixed inset-0 z-[60] flex flex-col bg-black"
          onClick={closeRequests}
        >
          <div
            className="flex h-full min-h-0 w-full flex-1 flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex shrink-0 items-center justify-between border-b border-[var(--line)] px-4 py-3">
              <h2 className="text-[15px] font-semibold">Friends</h2>
              <button className="icon-btn" onClick={closeRequests} aria-label="Close">
                <X size={18} />
              </button>
            </div>
            <FriendRequestsPanel onClose={closeRequests} />
          </div>
        </div>
      )}
    </div>
  );
}

function RailLink({
  href,
  icon: Icon,
  label,
  active,
  expanded,
}: {
  href: string;
  icon: React.ComponentType<{
    size?: number;
    strokeWidth?: number;
    className?: string;
  }>;
  label: string;
  active: boolean;
  expanded: boolean;
}) {
  return (
    <Link
      href={href}
      title={label}
      className={`rail-item ${expanded ? "expanded" : "mx-auto"} ${active ? "active" : ""}`}
    >
      <Icon size={20} strokeWidth={1.75} className="shrink-0" />
      {expanded && <span className="truncate text-sm">{label}</span>}
    </Link>
  );
}

function FooterItem({
  href,
  icon: Icon,
  active,
  avatar,
  label,
}: {
  href: string;
  icon: React.ComponentType<{ size?: number; strokeWidth?: number }>;
  active: boolean;
  avatar?: React.ReactNode;
  label: string;
}) {
  return (
    <Link
      href={href}
      aria-label={label}
      className={`flex items-center justify-center ${active ? "text-white" : "text-[var(--text)]"}`}
    >
      {avatar ?? <Icon size={24} strokeWidth={active ? 2.25 : 1.75} />}
    </Link>
  );
}
