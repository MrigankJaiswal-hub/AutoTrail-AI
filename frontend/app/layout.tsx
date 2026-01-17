import "./../styles/globals.css";
import { ReactNode } from "react";
import NavBar from "@/components/NavBar";

export const metadata = {
  title: "AutoTrial.AI",
  description: "From molecule to mandate, faster."
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <NavBar />
        <main className="container">{children}</main>
        <footer className="footer">
          <span>© {new Date().getFullYear()} AutoTrial.AI</span>
        </footer>
      </body>
    </html>
  );
}
