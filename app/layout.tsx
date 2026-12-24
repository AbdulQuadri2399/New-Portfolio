import type { Metadata, Viewport } from "next";
import { Host_Grotesk, Schibsted_Grotesk, JetBrains_Mono, Instrument_Sans } from "next/font/google";
import "./globals.css";

const host = Host_Grotesk({ subsets: ["latin"], weight: ["300", "400", "500", "600"], variable: "--font-host", display: "swap" });
const schibsted = Schibsted_Grotesk({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-schibsted", display: "swap" });
const mono = JetBrains_Mono({ subsets: ["latin"], weight: ["400"], variable: "--font-mono", display: "swap" });
const instrument = Instrument_Sans({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-instrument", display: "swap" });

export const metadata: Metadata = {
  title: "Abdulquadri Odeshina · Experience designer & behavioural scientist",
  description: "We are rational & irrational. I design for both.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f6efd6" },
    { media: "(prefers-color-scheme: dark)", color: "#121211" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-GB" className={`${host.variable} ${schibsted.variable} ${mono.variable} ${instrument.variable}`}>
      <body>{children}</body>
    </html>
  );
}
