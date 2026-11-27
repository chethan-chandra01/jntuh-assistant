import { Outlet } from "react-router-dom";
import Header from "./Header";

// Shared shell for every page (header on top, page content below)
export default function Layout() {
  return (
    <div className="app-shell">
      <Header />
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  );
}
