import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Nature Observer",
  description: "A reliable workspace for AI-assisted nature observation.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
