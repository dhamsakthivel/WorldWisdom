import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "World Wisdom Admin",
  description: "Content administration for World Wisdom",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
