import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "UPSC AI Pro - Your AI UPSC Mentor",
  description: "AI-powered UPSC preparation system with personalized mentoring",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
