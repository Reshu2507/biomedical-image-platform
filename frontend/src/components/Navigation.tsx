import React from "react";
import { FolderMedical, Activity, GraduationCap, FileText, LogOut, Shield } from "lucide-react";

interface NavigationProps {
  currentView: string;
  setView: (view: string) => void;
  userRole: string;
  userName: string;
  onLogout: () => void;
}

export const Navigation: React.FC<NavigationProps> = ({
  currentView,
  setView,
  userRole,
  userName,
  onLogout
}) => {
  return (
    <div className="sidebar">
      <div className="sidebar-logo">
        <Activity size={24} className="text-teal-500" />
        <span>BioMed Vision Suite</span>
      </div>

      <div className="sidebar-nav" style={{ flexGrow: 1 }}>
        <button
          className={`sidebar-link btn-secondary ${currentView === "projects" ? "active" : ""}`}
          onClick={() => setView("projects")}
          style={{ width: "100%", justifyContent: "flex-start", border: "none" }}
        >
          <FolderMedical size={18} />
          Projects Folder
        </button>

        <button
          className={`sidebar-link btn-secondary ${currentView === "viewer" ? "active" : ""}`}
          onClick={() => setView("viewer")}
          style={{ width: "100%", justifyContent: "flex-start", border: "none" }}
        >
          <Activity size={18} />
          Workspace Viewer
        </button>

        <button
          className={`sidebar-link btn-secondary ${currentView === "training" ? "active" : ""}`}
          onClick={() => setView("training")}
          style={{ width: "100%", justifyContent: "flex-start", border: "none" }}
        >
          <GraduationCap size={18} />
          Training Portal
        </button>

        <button
          className={`sidebar-link btn-secondary ${currentView === "reports" ? "active" : ""}`}
          onClick={() => setView("reports")}
          style={{ width: "100%", justifyContent: "flex-start", border: "none" }}
        >
          <FileText size={18} />
          Saved Reports
        </button>
      </div>

      <div className="glass-panel" style={{ padding: "16px", marginBottom: "8px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
          <div
            style={{
              width: "36px",
              height: "36px",
              borderRadius: "50%",
              backgroundColor: "var(--accent-teal)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontWeight: "600"
            }}
          >
            {userName.charAt(0).toUpperCase()}
          </div>
          <div>
            <p style={{ fontSize: "0.9rem", fontWeight: "600", color: "var(--text-primary)" }}>{userName}</p>
            <p style={{ fontSize: "0.75rem", color: "var(--text-secondary)", textTransform: "capitalize", display: "flex", alignItems: "center", gap: "4px" }}>
              <Shield size={12} />
              {userRole}
            </p>
          </div>
        </div>
      </div>

      <button
        className="sidebar-link btn-secondary"
        onClick={onLogout}
        style={{
          width: "100%",
          justifyContent: "flex-start",
          border: "none",
          color: "var(--error)",
          backgroundColor: "rgba(244, 63, 94, 0.05)"
        }}
      >
        <LogOut size={18} />
        Log Out
      </button>
    </div>
  );
};
