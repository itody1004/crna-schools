import type { Metadata } from "next";
import Link from "next/link";
import { Barlow_Condensed, Newsreader } from "next/font/google";
import "leaflet/dist/leaflet.css";
import "./globals.css";

const newsreader = Newsreader({
  variable: "--font-newsreader",
  subsets: ["latin"],
  weight: ["400", "600", "700"],
});

const barlow = Barlow_Condensed({
  variable: "--font-barlow",
  subsets: ["latin"],
  weight: ["400", "500", "700"],
});

export const metadata: Metadata = {
  title: "CRNA Navigator (Internal Test)",
  description: "Internal testing UI for CRNA school search and comparison",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko">
      <body className={`${newsreader.variable} ${barlow.variable}`}>
        <div className="app-shell">
          <header className="top-nav">
            <div className="brand">
              <span className="brand-mark">CRNA</span>
              <span className="brand-sub">internal navigator</span>
            </div>
            <nav className="menu">
              <Link href="/">Schools</Link>
              <Link href="/explore">Explore</Link>
              <Link href="/ops">Ops</Link>
              <Link href="/compare">Compare</Link>
            </nav>
          </header>
          <main className="content">{children}</main>
        </div>
      </body>
    </html>
  );
}
