import "./globals.css";

export const metadata = { title: "Molecule 3.0" };

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
