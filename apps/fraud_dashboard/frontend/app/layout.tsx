import type { Metadata } from "next";
import "./globals.css";
import { QueryProvider } from "@/lib/query-provider";
import { NavBar } from "@/components/nav-bar";

export const metadata: Metadata = {
  title: "Fraud Detection Dashboard",
  description: "Real-time transaction fraud monitoring",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-[#0b0e13] text-[#e8eaed]">
        <QueryProvider>
          <NavBar />
          <main className="flex-1 px-6 py-6 max-w-7xl w-full mx-auto">{children}</main>
        </QueryProvider>
      </body>
    </html>
  );
}
