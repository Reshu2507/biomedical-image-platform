import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";

interface MetricsChartProps {
  type: "curves" | "roc" | "pr";
  data: any[];
  title: string;
}

export const MetricsChart: React.FC<MetricsChartProps> = ({ type, data, title }) => {
  return (
    <div className="glass-panel" style={{ height: "360px", width: "100%", display: "flex", flexDirection: "column" }}>
      <h3 style={{ fontSize: "1rem", fontWeight: "600", marginBottom: "16px", color: "var(--text-primary)" }}>{title}</h3>
      <div style={{ flexGrow: 1, minHeight: 0 }}>
        <ResponsiveContainer width="100%" height="100%">
          {type === "curves" ? (
            <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="epoch" stroke="var(--text-secondary)" />
              <YAxis stroke="var(--text-secondary)" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--bg-secondary)",
                  borderColor: "var(--border-color)",
                  color: "var(--text-primary)"
                }}
              />
              <Legend />
              <Line type="monotone" dataKey="train_loss" stroke="#3b82f6" activeDot={{ r: 8 }} name="Train Loss" strokeWidth={2} />
              <Line type="monotone" dataKey="val_loss" stroke="#f43f5e" name="Val Loss" strokeWidth={2} />
              <Line type="monotone" dataKey="train_accuracy" stroke="#10b981" name="Train Acc" strokeWidth={2} />
              <Line type="monotone" dataKey="val_accuracy" stroke="#fbbf24" name="Val Acc" strokeWidth={2} />
            </LineChart>
          ) : type === "roc" ? (
            <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="fpr" type="number" domain={[0, 1]} stroke="var(--text-secondary)" label={{ value: 'False Positive Rate', position: 'insideBottom', offset: -5, fill: 'var(--text-secondary)' }} />
              <YAxis dataKey="tpr" type="number" domain={[0, 1]} stroke="var(--text-secondary)" label={{ value: 'True Positive Rate', angle: -90, position: 'insideLeft', fill: 'var(--text-secondary)' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--bg-secondary)",
                  borderColor: "var(--border-color)"
                }}
              />
              <Line type="monotone" dataKey="tpr" stroke="var(--accent-teal)" name="True Positive Rate" strokeWidth={3} dot={false} />
              {/* Reference line */}
              <Line type="straight" dataKey="ref" stroke="var(--text-muted)" strokeDasharray="5 5" name="Random Guess" dot={false} />
            </LineChart>
          ) : (
            <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="recall" type="number" domain={[0, 1]} stroke="var(--text-secondary)" label={{ value: 'Recall', position: 'insideBottom', offset: -5, fill: 'var(--text-secondary)' }} />
              <YAxis dataKey="precision" type="number" domain={[0, 1]} stroke="var(--text-secondary)" label={{ value: 'Precision', angle: -90, position: 'insideLeft', fill: 'var(--text-secondary)' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--bg-secondary)",
                  borderColor: "var(--border-color)"
                }}
              />
              <Line type="monotone" dataKey="precision" stroke="#8b5cf6" name="Precision" strokeWidth={3} dot={false} />
            </LineChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
};
