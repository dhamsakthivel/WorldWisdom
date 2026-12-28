import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "World Wisdom",
  description: "Ancient Wisdom. Modern Life.",
  manifest: "/manifest.webmanifest",
  applicationName: "World Wisdom",
};

export const viewport: Viewport = {
  themeColor: "#183B30",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full">
      <body className="min-h-full">{children}</body>
    </html>
  );
}
