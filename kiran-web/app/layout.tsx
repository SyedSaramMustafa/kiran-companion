import type { Metadata } from "next";
import { Inter, Noto_Nastaliq_Urdu } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const urdu = Noto_Nastaliq_Urdu({
  subsets: ["arabic"],
  weight: ["400", "500", "700"],
  variable: "--font-urdu",
});

export const metadata: Metadata = {
  title: "Kiran — کرن | Breast-Health Companion",
  description:
    "Kiran (کرن, 'ray of light') is a private, in-home breast-health companion for women in Pakistan. Learn, check, decide, and find care — privately.",
};

// Applied before paint to avoid a flash of the wrong theme.
const themeScript = `
try {
  var t = localStorage.getItem('kiran_theme');
  if (t === 'dark' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.classList.add('dark');
  }
} catch (e) {}
`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className={`${inter.variable} ${urdu.variable} font-sans text-ink antialiased`}>
        {children}
      </body>
    </html>
  );
}
