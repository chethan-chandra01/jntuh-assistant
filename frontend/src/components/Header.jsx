import { NavLink } from "react-router-dom";
import { routes } from "../routes";
import { useBackendStatus } from "../hooks/useBackendStatus";

const STATUS_LABEL = { checking: "Connecting", online: "Online", offline: "Offline" };

export default function Header() {
  const status = useBackendStatus();

  return (
    <header className="app-header">
      <div className="brand">
        <span className="brand-logo" aria-hidden="true">🎓</span>
        <div className="brand-text">
          <h1>JNTUH Assistance Platform</h1>
          <p>Your AI Academic Assistant</p>
        </div>
      </div>

      {/* Navigation only appears once more pages are added in src/routes.jsx */}
      {routes.length > 1 && (
        <nav className="app-nav">
          {routes.map((r) => (
            <NavLink key={r.path} to={r.path} end>
              {r.label}
            </NavLink>
          ))}
        </nav>
      )}

      <div className={`status status-${status}`} role="status" aria-live="polite">
        <span className="status-dot" aria-hidden="true" />
        {STATUS_LABEL[status]}
      </div>
    </header>
  );
}
