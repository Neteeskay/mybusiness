import type { Metadata } from "next";
import Link from "next/link";

import HeaderNav from "@/components/HeaderNav";
import "./globals.css";

export const metadata: Metadata = {
  title: "Народное голосование",
  description: "Веб-платформа для народного голосования на мероприятиях",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ru">
      <body>
        <div className="page-shell">
          <header className="border-b border-black/5 bg-white/95">
            <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
              <Link
                href="/events"
                className="text-lg font-semibold tracking-normal text-text-primary"
              >
                Мой бизнес ДНР
              </Link>
              <HeaderNav />
            </div>
          </header>
          <main className="mx-auto min-h-screen max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
