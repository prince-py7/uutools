import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import { AuthProvider } from "@/lib/auth-context";
import { ToastProvider } from "@/components/ui/Toast";
import "./globals.css";

const body = Inter({
  variable: "--font-body",
  subsets: ["latin"],
  weight: ["400", "600"],
  display: "swap",
});

const siteUrl =
  process.env.NEXT_PUBLIC_SITE_URL?.replace(/\/$/, "") ||
  "https://unitians.vercel.app";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "Unitians — United University campus hub",
    template: "%s · Unitians",
  },
  description:
    "Study notes, attendance, timetable, and campus feed for United University students — one login instead of scattered chats.",
  applicationName: "Unitians",
  keywords: [
    "Unitians",
    "United University",
    "campus notes",
    "attendance calculator",
    "UU students",
    "study materials",
  ],
  authors: [{ name: "Unitians" }],
  openGraph: {
    type: "website",
    locale: "en_IN",
    url: siteUrl,
    siteName: "Unitians",
    title: "Unitians — United University campus hub",
    description:
      "Notes, attendance, timetable, and feed for UU students. Upload once — help the batch.",
    images: [
      {
        url: "/brand/unitians-logo.png",
        width: 512,
        height: 512,
        alt: "Unitians",
      },
    ],
  },
  twitter: {
    card: "summary",
    title: "Unitians — United University campus hub",
    description:
      "Study notes, attendance, timetable, and campus feed — one place for UU.",
    images: ["/brand/unitians-logo.png"],
  },
  icons: {
    icon: "/brand/unitians-logo.png",
    apple: "/brand/unitians-logo.png",
  },
};

export const viewport: Viewport = {
  themeColor: "#000000",
  colorScheme: "dark",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${body.variable} font-sans antialiased`}>
        <AuthProvider>
          <ToastProvider>{children}</ToastProvider>
        </AuthProvider>
      </body>
    </html>
  );
}
