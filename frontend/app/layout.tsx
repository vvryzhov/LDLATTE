import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "WB Creator Analytics",
  description: "Админка аналитики креаторов WB",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="ru">
      <body>
        <div className="layout">{children}</div>
      </body>
    </html>
  );
}
