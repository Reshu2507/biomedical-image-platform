import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  Navigation
} from "./components/Navigation";
import {
  MetricsChart
} from "./components/MetricsChart";
import {
  ImageEditor
} from "./components/ImageEditor";
import {
  Plus,
  Upload,
  Play,
  FileText,
  TrendingUp,
  Settings,
  Image as ImageIcon,
  CheckCircle,
  AlertTriangle,
  Info,
  Calendar,
  Layers,
  BarChart,
  Table as TableIcon
} from "lucide-react";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

interface Project {
  id: number;
  name: string;
  description: string;
  created_at: string;
}

interface ImageRecord {
  id: number;
  filename: string;
  original_filename: string;
  format: string;
  modality: string;
  width: number;
  height: number;
  metadata_json: any;
  created_at: string;
}

interface AnalysisResult {
  id: number;
  status: string;
  classifications_json: Record<string, number>;
  detections_json: any[];
  metrics_json: any;
  error_message: string;
}

interface TrainingSession {
  id: number;
  dataset_name: string;
  architecture: string;
  epochs: number;
  status: string;
  metrics_log: any[];
  confusion_matrix: any;
  roc_curve: any;
  precision_recall_curve: any;
  error_message: string;
  created_at: string;
}

interface ReportRecord {
  id: number;
  name: string;
  type: string;
  project_id: number;
  created_at: string;
}

export default function App() {
  const [token, setToken] = useState<string | null>(localStorage.getItem("token"));
  const [user, setUser] = useState<any>(null);
  const [view, setView] = useState<string>("projects");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  // Auth inputs
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isRegistering, setIsRegistering] = useState(false);
  const [fullName, setFullName] = useState("");
  const [role, setRole] = useState("student");

  // Project states
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [newProjectName, setNewProjectName] = useState("");
  const [newProjectDesc, setNewProjectDesc] = useState("");

  // Workspace Image states
  const [images, setImages] = useState<ImageRecord[]>([]);
  const [selectedImage, setSelectedImage] = useState<ImageRecord | null>(null);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadModality, setUploadModality] = useState("MRI");

  // Pipeline execute inputs
  const [preprocessSteps, setPreprocessSteps] = useState<string[]>(["clahe", "denoise"]);
  const [segmentMethod, setSegmentMethod] = useState("watershed");
  const [classifyModel, setClassifyModel] = useState("resnet18");
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [activeTab, setActiveTab] = useState<"original" | "preprocessed" | "segmented" | "explainability">("original");
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);

  // Reports states
  const [reports, setReports] = useState<ReportRecord[]>([]);

  // Training state
  const [trainingSessions, setTrainingSessions] = useState<TrainingSession[]>([]);
  const [selectedSession, setSelectedSession] = useState<TrainingSession | null>(null);
  const [trainDataset, setTrainDataset] = useState("Brain MRI");
  const [trainArchitecture, setTrainArchitecture] = useState("resnet18");
  const [trainEpochs, setTrainEpochs] = useState(10);
  const [loadingTraining, setLoadingTraining] = useState(false);

  // Setup Axios Headers
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;
      fetchUserProfile();
    } else {
      delete axios.defaults.headers.common["Authorization"];
      setUser(null);
    }
  }, [token]);

  useEffect(() => {
    if (token) {
      fetchProjects();
      fetchTrainingSessions();
    }
  }, [token]);

  useEffect(() => {
    if (selectedProject) {
      fetchProjectImages();
      fetchProjectReports();
    } else {
      setImages([]);
      setSelectedImage(null);
      setAnalysisResult(null);
    }
  }, [selectedProject]);

  const fetchUserProfile = async () => {
    try {
      const res = await axios.get(`${API_BASE}/auth/me`);
      setUser(res.data);
    } catch (err: any) {
      handleAuthError(err);
    }
  };

  const fetchProjects = async () => {
    try {
      const res = await axios.get(`${API_BASE}/projects/`);
      setProjects(res.data);
      if (res.data.length > 0 && !selectedProject) {
        setSelectedProject(res.data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchProjectImages = async () => {
    if (!selectedProject) return;
    try {
      const res = await axios.get(`${API_BASE}/images/project/${selectedProject.id}`);
      setImages(res.data);
      if (res.data.length > 0) {
        setSelectedImage(res.data[0]);
        fetchAnalysisResult(res.data[0].id);
      } else {
        setSelectedImage(null);
        setAnalysisResult(null);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchProjectReports = async () => {
    if (!selectedProject) return;
    try {
      const res = await axios.get(`${API_BASE}/reports/project/${selectedProject.id}`);
      setReports(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAnalysisResult = async (imageId: number) => {
    try {
      const res = await axios.get(`${API_BASE}/analysis/${imageId}/result`);
      setAnalysisResult(res.data);
    } catch (err) {
      setAnalysisResult(null);
    }
  };

  const fetchTrainingSessions = async () => {
    try {
      const res = await axios.get(`${API_BASE}/training/`);
      setTrainingSessions(res.data);
      if (res.data.length > 0 && !selectedSession) {
        setSelectedSession(res.data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleAuthError = (err: any) => {
    if (err.response && (err.response.status === 401 || err.response.status === 403)) {
      setToken(null);
      localStorage.removeItem("token");
    }
    setError(err.response?.data?.detail || "Authentication Failed");
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const formData = new FormData();
      formData.append("username", email);
      formData.append("password", password);
      
      const res = await axios.post(`${API_BASE}/auth/login`, formData);
      localStorage.setItem("token", res.data.access_token);
      setToken(res.data.access_token);
      setView("projects");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Login credentials incorrect");
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await axios.post(`${API_BASE}/auth/register`, {
        email,
        password,
        full_name: fullName,
        role,
        is_active: true
      });
      setIsRegistering(false);
      setMessage("Registration successful! Please login.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Registration failed");
    }
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await axios.post(`${API_BASE}/projects/`, {
        name: newProjectName,
        description: newProjectDesc
      });
      setNewProjectName("");
      setNewProjectDesc("");
      fetchProjects();
      setSelectedProject(res.data);
      setMessage("Project created successfully.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Project creation failed");
    }
  };

  const handleUploadImage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProject || !uploadFile) return;
    setError(null);
    try {
      const formData = new FormData();
      formData.append("project_id", selectedProject.id.toString());
      formData.append("modality", uploadModality);
      formData.append("file", uploadFile);

      const res = await axios.post(`${API_BASE}/images/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setUploadFile(null);
      fetchProjectImages();
      setSelectedImage(res.data);
      fetchAnalysisResult(res.data.id);
      setMessage("Image uploaded and metadata extracted.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Upload failed");
    }
  };

  const handleRunAnalysis = async () => {
    if (!selectedImage) return;
    setError(null);
    setLoadingAnalysis(true);
    try {
      const res = await axios.post(`${API_BASE}/analysis/${selectedImage.id}/analyze`, {
        preprocess_methods: preprocessSteps,
        segment_method: segmentMethod,
        classify_model: classifyModel,
        detect_objects: true,
        generate_explainability: true
      });
      setAnalysisResult(res.data);
      setActiveTab("segmented");
      setMessage("Quantitative processing complete.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Processing pipeline failed.");
    } finally {
      setLoadingAnalysis(false);
    }
  };

  const handleGenerateReport = async (type: "PDF" | "CSV") => {
    if (!selectedImage) return;
    setError(null);
    try {
      await axios.post(`${API_BASE}/reports/image/${selectedImage.id}/generate`, null, {
        params: { report_type: type }
      });
      fetchProjectReports();
      setMessage(`${type} report generated.`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Report compilation failed");
    }
  };

  const handleDownloadReport = async (reportId: number, reportName: string) => {
    try {
      const res = await axios.get(`${API_BASE}/reports/${reportId}/download`, {
        responseType: "blob"
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", reportName.replace(/[\s\(\)]/g, "_"));
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError("Failed to download report document");
    }
  };

  const handleTriggerTraining = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoadingTraining(true);
    try {
      const res = await axios.post(`${API_BASE}/training/`, {
        dataset_name: trainDataset,
        architecture: trainArchitecture,
        epochs: trainEpochs
      });
      fetchTrainingSessions();
      setSelectedSession(res.data);
      setMessage("Neural optimization job dispatched to background workers.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to trigger training");
    } finally {
      setLoadingTraining(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    setView("projects");
  };

  // Render Authentication overlay
  if (!token) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh", backgroundColor: "var(--bg-primary)", padding: "16px" }}>
        <div className="glass-panel" style={{ width: "100%", maxWidth: "440px" }}>
          <div style={{ display: "flex", justifyContent: "center", marginBottom: "20px", gap: "10px", alignItems: "center" }}>
            <Activity size={32} style={{ color: "var(--accent-teal)" }} />
            <h1 style={{ fontSize: "1.5rem" }}>BioMed Vision Suite</h1>
          </div>
          
          <h2 style={{ fontSize: "1.1rem", marginBottom: "16px", color: "var(--text-secondary)", textAlign: "center" }}>
            {isRegistering ? "Register Researcher Profile" : "Secure Clinical Portal"}
          </h2>

          {error && <div className="badge badge-danger" style={{ display: "block", textAlign: "center", padding: "10px", marginBottom: "16px", borderRadius: "var(--radius-md)" }}>{error}</div>}
          {message && <div className="badge badge-success" style={{ display: "block", textAlign: "center", padding: "10px", marginBottom: "16px", borderRadius: "var(--radius-md)" }}>{message}</div>}

          <form onSubmit={isRegistering ? handleRegister : handleLogin}>
            {isRegistering && (
              <>
                <div className="form-group">
                  <label className="form-label">Full Name</label>
                  <input className="form-input" type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
                </div>
                <div className="form-group">
                  <label className="form-label">Access Level Role</label>
                  <select className="form-input" value={role} onChange={(e) => setRole(e.target.value)}>
                    <option value="student">Student Investigator</option>
                    <option value="researcher">Clinical Researcher</option>
                    <option value="admin">System Administrator</option>
                  </select>
                </div>
              </>
            )}

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input className="form-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <input className="form-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: "100%", marginTop: "10px" }}>
              {isRegistering ? "Create Profile" : "Authenticate Session"}
            </button>
          </form>

          <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", marginTop: "20px", textAlign: "center" }}>
            {isRegistering ? "Already registered?" : "New investigator?"}{" "}
            <span
              style={{ color: "var(--accent-teal)", cursor: "pointer", fontWeight: "600" }}
              onClick={() => {
                setIsRegistering(!isRegistering);
                setError(null);
                setMessage(null);
              }}
            >
              {isRegistering ? "Back to Login" : "Request Credentials"}
            </span>
          </p>
        </div>
      </div>
    );
  }

  // Formatting chart metrics helper
  const getROCData = () => {
    if (!selectedSession || !selectedSession.roc_curve?.fpr) return [];
    const fpr = selectedSession.roc_curve.fpr;
    const tpr = selectedSession.roc_curve.tpr;
    return fpr.map((f: number, i: number) => ({
      fpr: f,
      tpr: tpr[i],
      ref: f
    }));
  };

  const getPRData = () => {
    if (!selectedSession || !selectedSession.precision_recall_curve?.recall) return [];
    const recall = selectedSession.precision_recall_curve.recall;
    const precision = selectedSession.precision_recall_curve.precision;
    return recall.map((r: number, i: number) => ({
      recall: r,
      precision: precision[i]
    }));
  };

  return (
    <div style={{ minHeight: "100vh", backgroundColor: "var(--bg-primary)" }}>
      {user && (
        <Navigation
          currentView={view}
          setView={setView}
          userRole={user.role}
          userName={user.full_name || "Investigator"}
          onLogout={handleLogout}
        />
      )}

      <main className="main-wrapper">
        {/* Global Error Banner */}
        {error && (
          <div className="glass-panel flex-between" style={{ borderColor: "var(--error)", marginBottom: "20px", padding: "12px 20px" }}>
            <div className="flex-row-center" style={{ gap: "10px", color: "var(--error)" }}>
              <AlertTriangle size={20} />
              <span>{error}</span>
            </div>
            <button className="btn btn-secondary" style={{ padding: "4px 10px" }} onClick={() => setError(null)}>Dismiss</button>
          </div>
        )}

        {/* Global Success Banner */}
        {message && (
          <div className="glass-panel flex-between" style={{ borderColor: "var(--success)", marginBottom: "20px", padding: "12px 20px" }}>
            <div className="flex-row-center" style={{ gap: "10px", color: "var(--success)" }}>
              <CheckCircle size={20} />
              <span>{message}</span>
            </div>
            <button className="btn btn-secondary" style={{ padding: "4px 10px" }} onClick={() => setMessage(null)}>Dismiss</button>
          </div>
        )}

        {/* PROJECTS DASHBOARD VIEW */}
        {view === "projects" && (
          <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
            <div className="flex-between">
              <div>
                <h1 style={{ fontSize: "1.75rem", marginBottom: "4px" }}>Projects Cohort Folders</h1>
                <p style={{ color: "var(--text-secondary)", fontSize: "0.95rem" }}>Organize study images and comparative logs.</p>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "28px" }}>
              {/* Projects List */}
              <div className="glass-panel" style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                <h2 style={{ fontSize: "1.1rem", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Active Cohorts</h2>
                {projects.length === 0 ? (
                  <p style={{ color: "var(--text-muted)", textAlign: "center", padding: "40px" }}>No research cohorts created yet.</p>
                ) : (
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
                    {projects.map((proj) => (
                      <div
                        key={proj.id}
                        onClick={() => setSelectedProject(proj)}
                        style={{
                          padding: "16px",
                          borderRadius: "var(--radius-md)",
                          backgroundColor: selectedProject?.id === proj.id ? "rgba(13, 148, 136, 0.1)" : "rgba(255,255,255,0.02)",
                          border: `1px solid ${selectedProject?.id === proj.id ? "var(--accent-teal)" : "var(--border-color)"}`,
                          cursor: "pointer",
                          transition: "var(--transition-smooth)"
                        }}
                      >
                        <h3 style={{ fontSize: "0.95rem", fontWeight: "600", marginBottom: "6px" }}>{proj.name}</h3>
                        <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)", minHeight: "36px" }}>{proj.description || "No description provided."}</p>
                        <div style={{ display: "flex", justifyContent: "space-between", marginTop: "12px", fontSize: "0.75rem", color: "var(--text-muted)" }}>
                          <span>ID: #{proj.id}</span>
                          <span>{new Date(proj.created_at).toLocaleDateString()}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Create Project Form */}
              <div className="glass-panel" style={{ height: "fit-content" }}>
                <h2 style={{ fontSize: "1.1rem", marginBottom: "16px", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>New Project Folder</h2>
                <form onSubmit={handleCreateProject} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                  <div className="form-group">
                    <label className="form-label">Cohort Name</label>
                    <input className="form-input" type="text" placeholder="e.g. Brain MRI Glioblastoma" value={newProjectName} onChange={(e) => setNewProjectName(e.target.value)} required />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Description / Objective</label>
                    <textarea className="form-input" style={{ minHeight: "80px", resize: "vertical" }} placeholder="Describe clinical criteria..." value={newProjectDesc} onChange={(e) => setNewProjectDesc(e.target.value)} />
                  </div>
                  <button type="submit" className="btn btn-primary" style={{ width: "100%" }}>
                    <Plus size={16} />
                    Create Cohort
                  </button>
                </form>
              </div>
            </div>
          </div>
        )}

        {/* WORKSPACE VIEW: Pipeline Execution, Preprocessing, Metrics */}
        {view === "viewer" && (
          <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
            <div className="flex-between">
              <div>
                <h1 style={{ fontSize: "1.75rem", marginBottom: "4px" }}>Workspace Pipeline Viewer</h1>
                <p style={{ color: "var(--text-secondary)", fontSize: "0.95rem" }}>
                  Selected Cohort: <span style={{ color: "var(--accent-teal)", fontWeight: "600" }}>{selectedProject ? selectedProject.name : "NoneSelected"}</span>
                </p>
              </div>
              
              {/* Project Select Option */}
              <div style={{ display: "flex", gap: "12px" }}>
                <select
                  className="form-input"
                  style={{ width: "240px" }}
                  value={selectedProject ? selectedProject.id : ""}
                  onChange={(e) => {
                    const p = projects.find(proj => proj.id === parseInt(e.target.value));
                    if (p) setSelectedProject(p);
                  }}
                >
                  <option value="" disabled>Select project cohort...</option>
                  {projects.map(proj => <option key={proj.id} value={proj.id}>{proj.name}</option>)}
                </select>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr 1.25fr", gap: "28px" }}>
              {/* Left Column: Image Files Selector and File Uploader */}
              <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
                {/* File Upload Panel */}
                <div className="glass-panel">
                  <h2 style={{ fontSize: "1rem", marginBottom: "16px", display: "flex", alignItems: "center", gap: "8px" }}>
                    <Upload size={16} className="text-teal-500" />
                    Load Image Scan
                  </h2>
                  <form onSubmit={handleUploadImage} style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                    <div className="form-group">
                      <label className="form-label">Modality Type</label>
                      <select className="form-input" value={uploadModality} onChange={(e) => setUploadModality(e.target.value)}>
                        <option value="MRI">MRI (Magnetic Resonance)</option>
                        <option value="CT">CT (Computed Tomography)</option>
                        <option value="X-Ray">X-Ray (Radiography)</option>
                        <option value="PET">PET Scan</option>
                        <option value="Microscopy">Microscopy (Optical)</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label className="form-label">Select File (DICOM/NIfTI/PNG)</label>
                      <input
                        type="file"
                        className="form-input"
                        style={{ display: "none" }}
                        id="file-selector"
                        onChange={(e) => setUploadFile(e.target.files ? e.target.files[0] : null)}
                      />
                      <label
                        htmlFor="file-selector"
                        style={{
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                          flexDirection: "column",
                          gap: "8px",
                          border: "1px dashed var(--border-color)",
                          borderRadius: "var(--radius-md)",
                          padding: "20px",
                          cursor: "pointer",
                          color: uploadFile ? "var(--accent-teal)" : "var(--text-secondary)"
                        }}
                      >
                        <ImageIcon size={24} />
                        <span style={{ fontSize: "0.8rem", textAlign: "center" }}>
                          {uploadFile ? uploadFile.name : "Browse folders"}
                        </span>
                      </label>
                    </div>

                    <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={!uploadFile}>
                      Load Scan
                    </button>
                  </form>
                </div>

                {/* Images Cohort List */}
                <div className="glass-panel" style={{ flexGrow: 1 }}>
                  <h2 style={{ fontSize: "1rem", marginBottom: "16px", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Scan Catalogue</h2>
                  <div style={{ display: "flex", flexDirection: "column", gap: "8px", maxHeight: "300px", overflowY: "auto" }}>
                    {images.length === 0 ? (
                      <p style={{ color: "var(--text-muted)", fontSize: "0.8rem", textAlign: "center", padding: "20px" }}>No images uploaded.</p>
                    ) : (
                      images.map((img) => (
                        <div
                          key={img.id}
                          onClick={() => {
                            setSelectedImage(img);
                            fetchAnalysisResult(img.id);
                          }}
                          style={{
                            padding: "10px 12px",
                            borderRadius: "var(--radius-md)",
                            backgroundColor: selectedImage?.id === img.id ? "rgba(13, 148, 136, 0.1)" : "rgba(255,255,255,0.01)",
                            border: `1px solid ${selectedImage?.id === img.id ? "var(--accent-teal)" : "var(--border-color)"}`,
                            cursor: "pointer",
                            display: "flex",
                            alignItems: "center",
                            gap: "10px"
                          }}
                        >
                          <div style={{ width: "8px", height: "8px", borderRadius: "50%", backgroundColor: img.modality === "MRI" ? "#3b82f6" : "#0d9488" }} />
                          <div style={{ minWidth: 0, flexGrow: 1 }}>
                            <p style={{ fontSize: "0.8rem", color: "var(--text-primary)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{img.original_filename}</p>
                            <p style={{ fontSize: "0.7rem", color: "var(--text-secondary)" }}>{img.modality} · {img.format}</p>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>

              {/* Middle Column: Interactive Grayscale/Overlay Canvas Viewer */}
              <div className="glass-panel" style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                {selectedImage ? (
                  <>
                    <div className="flex-between" style={{ borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>
                      <div>
                        <h2 style={{ fontSize: "1.1rem" }}>{selectedImage.original_filename}</h2>
                        <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                          Dimensions: {selectedImage.width}x{selectedImage.height} px · Modality: {selectedImage.modality}
                        </p>
                      </div>
                      
                      {/* Tabs */}
                      {analysisResult?.status === "completed" && (
                        <div style={{ display: "flex", gap: "4px", backgroundColor: "rgba(0,0,0,0.2)", padding: "4px", borderRadius: "var(--radius-md)" }}>
                          <button className={`btn ${activeTab === "original" ? "btn-primary" : "btn-secondary"}`} style={{ padding: "4px 10px", fontSize: "0.75rem", border: "none" }} onClick={() => setActiveTab("original")}>Raw</button>
                          <button className={`btn ${activeTab === "preprocessed" ? "btn-primary" : "btn-secondary"}`} style={{ padding: "4px 10px", fontSize: "0.75rem", border: "none" }} onClick={() => setActiveTab("preprocessed")}>Preprocessed</button>
                          <button className={`btn ${activeTab === "segmented" ? "btn-primary" : "btn-secondary"}`} style={{ padding: "4px 10px", fontSize: "0.75rem", border: "none" }} onClick={() => setActiveTab("segmented")}>Mask</button>
                          <button className={`btn ${activeTab === "explainability" ? "btn-primary" : "btn-secondary"}`} style={{ padding: "4px 10px", fontSize: "0.75rem", border: "none" }} onClick={() => setActiveTab("explainability")}>Gradient Map</button>
                        </div>
                      )}
                    </div>

                    <div style={{ flexGrow: 1, display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <ImageEditor
                        imageUrl={
                          activeTab === "original"
                            ? `${API_BASE}/images/${selectedImage.id}/stream`
                            : activeTab === "preprocessed"
                            ? `${API_BASE}/analysis/${selectedImage.id}/preprocessed`
                            : activeTab === "segmented"
                            ? `${API_BASE}/analysis/${selectedImage.id}/segmented`
                            : `${API_BASE}/analysis/${selectedImage.id}/explainability`
                        }
                        detections={activeTab === "segmented" && analysisResult ? analysisResult.detections_json : []}
                        activeOverlay={activeTab === "segmented"}
                      />
                    </div>
                  </>
                ) : (
                  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", flexGrow: 1, color: "var(--text-muted)" }}>
                    <ImageIcon size={48} style={{ marginBottom: "12px" }} />
                    <p>Select a clinical scan to begin diagnostic execution.</p>
                  </div>
                )}
              </div>

              {/* Right Column: Execution Configuration Parameters, Diagnostic Findings & Metrics */}
              <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
                {/* Parameters Selection Panel */}
                <div className="glass-panel">
                  <h2 style={{ fontSize: "1rem", marginBottom: "16px", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Filter Configuration</h2>
                  
                  <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                    <div className="form-group">
                      <label className="form-label">Preprocessing Filters</label>
                      <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                        <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem" }}>
                          <input
                            type="checkbox"
                            checked={preprocessSteps.includes("clahe")}
                            onChange={(e) => {
                              if (e.target.checked) setPreprocessSteps([...preprocessSteps, "clahe"]);
                              else setPreprocessSteps(preprocessSteps.filter(s => s !== "clahe"));
                            }}
                          />
                          CLAHE Contrast stretching
                        </label>
                        <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem" }}>
                          <input
                            type="checkbox"
                            checked={preprocessSteps.includes("denoise")}
                            onChange={(e) => {
                              if (e.target.checked) setPreprocessSteps([...preprocessSteps, "denoise"]);
                              else setPreprocessSteps(preprocessSteps.filter(s => s !== "denoise"));
                            }}
                          />
                          Bilateral Edge-preserve Denoising
                        </label>
                        <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem" }}>
                          <input
                            type="checkbox"
                            checked={preprocessSteps.includes("sharpen")}
                            onChange={(e) => {
                              if (e.target.checked) setPreprocessSteps([...preprocessSteps, "sharpen"]);
                              else setPreprocessSteps(preprocessSteps.filter(s => s !== "sharpen"));
                            }}
                          />
                          High-pass Sharpness
                        </label>
                        <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem" }}>
                          <input
                            type="checkbox"
                            checked={preprocessSteps.includes("edges")}
                            onChange={(e) => {
                              if (e.target.checked) setPreprocessSteps([...preprocessSteps, "edges"]);
                              else setPreprocessSteps(preprocessSteps.filter(s => s !== "edges"));
                            }}
                          />
                          Sobel Contour Highlights
                        </label>
                      </div>
                    </div>

                    <div className="form-group">
                      <label className="form-label">Segmentation Approach</label>
                      <select className="form-input" value={segmentMethod} onChange={(e) => setSegmentMethod(e.target.value)}>
                        <option value="watershed">Otsu-Watershed Split</option>
                        <option value="threshold">Otsu Binary Thresholding</option>
                        <option value="region_growing">Adaptive Region Growing</option>
                        <option value="deep_unet">Deep Learning U-Net Encoder</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label className="form-label">Classifier Architecture</label>
                      <select className="form-input" value={classifyModel} onChange={(e) => setClassifyModel(e.target.value)}>
                        <option value="resnet18">ResNet18 CNN Backbone</option>
                        <option value="vit">Vision Transformer (ViT)</option>
                      </select>
                    </div>

                    <button className="btn btn-primary" style={{ width: "100%" }} onClick={handleRunAnalysis} disabled={!selectedImage || loadingAnalysis}>
                      {loadingAnalysis ? (
                        <span>Processing...</span>
                      ) : (
                        <>
                          <Play size={16} />
                          Execute Pipeline
                        </>
                      )}
                    </button>
                  </div>
                </div>

                {/* Diagnostic Findings (soft output predictions) */}
                {analysisResult && (
                  <div className="glass-panel" style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                    <h2 style={{ fontSize: "1rem", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Diagnostic Output</h2>
                    
                    {analysisResult.status === "failed" ? (
                      <div className="badge badge-danger" style={{ display: "block" }}>{analysisResult.error_message}</div>
                    ) : analysisResult.status === "processing" ? (
                      <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem" }}>Diagnostic pipeline execution active...</p>
                    ) : (
                      <>
                        {/* Classifications Output */}
                        {analysisResult.classifications_json && (
                          <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                            <h3 style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>Probabilities Findings:</h3>
                            {Object.entries(analysisResult.classifications_json).map(([lbl, val]) => (
                              <div key={lbl} style={{ fontSize: "0.8rem" }}>
                                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                                  <span>{lbl}</span>
                                  <span>{(val * 100).toFixed(1)}%</span>
                                </div>
                                <div style={{ width: "100%", height: "4px", backgroundColor: "rgba(255,255,255,0.05)", borderRadius: "2px", overflow: "hidden" }}>
                                  <div style={{ width: `${val * 100}%`, height: "100%", backgroundColor: "var(--accent-teal)" }} />
                                </div>
                              </div>
                            ))}
                          </div>
                        )}

                        {/* Quantitative Output */}
                        {analysisResult.metrics_json && (
                          <div style={{ borderTop: "1px solid var(--border-color)", paddingTop: "12px", display: "flex", flexDirection: "column", gap: "6px", fontSize: "0.8rem" }}>
                            <p><b>Structures Found:</b> {analysisResult.metrics_json.object_count}</p>
                            <p><b>Total Density:</b> {analysisResult.metrics_json.density_percent?.toFixed(3)}%</p>
                            <p><b>Physical Area:</b> {analysisResult.metrics_json.total_area_mm2?.toFixed(3)} mm²</p>
                          </div>
                        )}

                        {/* Report Export Button */}
                        <div style={{ display: "flex", gap: "8px", marginTop: "8px" }}>
                          <button className="btn btn-secondary" style={{ flexGrow: 1, padding: "8px" }} onClick={() => handleGenerateReport("PDF")}>Export PDF</button>
                          <button className="btn btn-secondary" style={{ flexGrow: 1, padding: "8px" }} onClick={() => handleGenerateReport("CSV")}>Export CSV</button>
                        </div>
                      </>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* MLOps TRAINING VIEW: Learning curves, curves plot, ROC/PR vectors, confusion matrices */}
        {view === "training" && (
          <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
            <div>
              <h1 style={{ fontSize: "1.75rem", marginBottom: "4px" }}>Model Training Comparative Portal</h1>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.95rem" }}>Optimize classification neural architectures locally.</p>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 2.5fr", gap: "28px" }}>
              {/* Trigger Training Parameters */}
              <div className="glass-panel" style={{ height: "fit-content" }}>
                <h2 style={{ fontSize: "1.1rem", marginBottom: "16px", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Session Parameters</h2>
                <form onSubmit={handleTriggerTraining} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                  <div className="form-group">
                    <label className="form-label">Dataset Source</label>
                    <select className="form-input" value={trainDataset} onChange={(e) => setTrainDataset(e.target.value)}>
                      <option value="Brain MRI">Brain MRI scans</option>
                      <option value="Chest X-Ray">Chest X-Ray (NIH)</option>
                      <option value="Cell Microscopy">Microscopy Cell Assay</option>
                      <option value="Retinal OCT">Retinal OCT Cohort</option>
                      <option value="ISIC Skin Lesion">ISIC Skin Lesion catalogue</option>
                    </select>
                  </div>

                  <div className="form-group">
                    <label className="form-label">Target Architecture</label>
                    <select className="form-input" value={trainArchitecture} onChange={(e) => setTrainArchitecture(e.target.value)}>
                      <option value="resnet18">ResNet18 (CNN)</option>
                      <option value="vit">Vision Transformer (ViT)</option>
                    </select>
                  </div>

                  <div className="form-group">
                    <label className="form-label">Epoch Limits</label>
                    <input className="form-input" type="number" min={5} max={50} value={trainEpochs} onChange={(e) => setTrainEpochs(parseInt(e.target.value))} required />
                  </div>

                  <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={loadingTraining}>
                    <TrendingUp size={16} />
                    Run Training
                  </button>
                </form>
              </div>

              {/* History and Plot Visualizations */}
              <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
                {/* Past Sessions catalogue */}
                <div className="glass-panel">
                  <h2 style={{ fontSize: "1.1rem", marginBottom: "16px" }}>Training History Logs</h2>
                  <div style={{ overflowX: "auto" }}>
                    <table className="custom-table">
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Dataset</th>
                          <th>Architecture</th>
                          <th>Epochs</th>
                          <th>Status</th>
                          <th>Date</th>
                        </tr>
                      </thead>
                      <tbody>
                        {trainingSessions.map((session) => (
                          <tr
                            key={session.id}
                            style={{
                              cursor: "pointer",
                              backgroundColor: selectedSession?.id === session.id ? "rgba(13, 148, 136, 0.05)" : "transparent"
                            }}
                            onClick={() => setSelectedSession(session)}
                          >
                            <td>#{session.id}</td>
                            <td>{session.dataset_name}</td>
                            <td style={{ textTransform: "uppercase" }}>{session.architecture}</td>
                            <td>{session.epochs}</td>
                            <td>
                              <span className={`badge ${session.status === "completed" ? "badge-success" : session.status === "running" ? "badge-warning" : "badge-danger"}`}>
                                {session.status}
                              </span>
                            </td>
                            <td>{new Date(session.created_at).toLocaleDateString()}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Selected Session Charts */}
                {selectedSession && selectedSession.status === "completed" && (
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
                    <MetricsChart
                      type="curves"
                      data={selectedSession.metrics_log}
                      title={`Learning Metrics - Session #${selectedSession.id}`}
                    />
                    <MetricsChart
                      type="roc"
                      data={getROCData()}
                      title={`ROC Evaluation (AUC: ${selectedSession.roc_curve?.auc?.toFixed(3)})`}
                    />
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* SAVED REPORTS VIEW */}
        {view === "reports" && (
          <div style={{ display: "flex", flexDirection: "column", gap: "28px" }}>
            <div>
              <h1 style={{ fontSize: "1.75rem", marginBottom: "4px" }}>Saved Reports Catalogue</h1>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.95rem" }}>Retrieve compiled PDF clinical summary sheets and CSV datasets.</p>
            </div>

            <div className="glass-panel">
              <h2 style={{ fontSize: "1.1rem", marginBottom: "16px", borderBottom: "1px solid var(--border-color)", paddingBottom: "10px" }}>Exported Document Index</h2>
              {reports.length === 0 ? (
                <p style={{ color: "var(--text-muted)", textAlign: "center", padding: "40px" }}>No reports generated in this active project yet.</p>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table className="custom-table">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Document Name</th>
                        <th>Format Type</th>
                        <th>Creation Timestamp</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {reports.map((rep) => (
                        <tr key={rep.id}>
                          <td>#{rep.id}</td>
                          <td>{rep.name}</td>
                          <td>
                            <span className={`badge ${rep.type === "PDF" ? "badge-info" : "badge-success"}`}>
                              {rep.type}
                            </span>
                          </td>
                          <td>{new Date(rep.created_at).toLocaleString()}</td>
                          <td>
                            <button
                              className="btn btn-secondary"
                              style={{ padding: "6px 12px", fontSize: "0.8rem" }}
                              onClick={() => handleDownloadReport(rep.id, rep.name)}
                            >
                              <FileText size={14} style={{ marginRight: "4px" }} />
                              Download File
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
