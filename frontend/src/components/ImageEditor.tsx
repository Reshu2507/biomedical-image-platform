import React, { useRef, useEffect } from "react";

interface Detection {
  label: string;
  box: [number, number, number, number]; // [ymin, xmin, ymax, xmax]
  score: number;
}

interface ImageEditorProps {
  imageUrl: string;
  detections: Detection[];
  activeOverlay: boolean;
}

export const ImageEditor: React.FC<ImageEditorProps> = ({ imageUrl, detections, activeOverlay }) => {
  const imageRef = useRef<HTMLImageElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const drawBoundingBoxes = () => {
    const img = imageRef.current;
    const canvas = canvasRef.current;
    if (!img || !canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    // Set canvas dimensions to match the displayed image size
    canvas.width = img.clientWidth;
    canvas.height = img.clientHeight;

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (!activeOverlay || detections.length === 0) return;

    // Fetch original image dimensions from metadata tags (or natural dimensions)
    const natW = img.naturalWidth || 512;
    const natH = img.naturalHeight || 512;

    const scaleX = canvas.width / natW;
    const scaleY = canvas.height / natH;

    detections.forEach((det) => {
      const [ymin, xmin, ymax, xmax] = det.box;
      
      const x = xmin * scaleX;
      const y = ymin * scaleY;
      const w = (xmax - xmin) * scaleX;
      const h = (ymax - ymin) * scaleY;

      // Draw bounding box rectangle (Teal Border)
      ctx.strokeStyle = "#0d9488";
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, w, h);

      // Draw label background
      ctx.fillStyle = "rgba(13, 148, 136, 0.85)";
      const labelText = `${det.label} (${(det.score * 100).toFixed(0)}%)`;
      ctx.font = "11px Outfit, sans-serif";
      const textWidth = ctx.measureText(labelText).width;
      
      // Box background above or inside rectangle depending on screen boundaries
      const labelY = y > 20 ? y - 4 : y + 12;
      ctx.fillRect(x, labelY - 11, textWidth + 8, 15);

      // Draw label text
      ctx.fillStyle = "#ffffff";
      ctx.fillText(labelText, x + 4, labelY);
    });
  };

  // Redraw when image loads, URL changes, or dimensions update
  useEffect(() => {
    const img = imageRef.current;
    if (img) {
      img.onload = drawBoundingBoxes;
    }
    drawBoundingBoxes();
    
    // Add window resize listener
    window.addEventListener("resize", drawBoundingBoxes);
    return () => window.removeEventListener("resize", drawBoundingBoxes);
  }, [imageUrl, detections, activeOverlay]);

  return (
    <div className="canvas-container" style={{ position: "relative", width: "100%", height: "auto" }}>
      <img
        ref={imageRef}
        src={imageUrl}
        alt="Biomedical Scan"
        className="viewer-image"
        style={{ width: "100%", height: "auto", display: "block", maxHeight: "480px", objectFit: "contain" }}
        onLoad={drawBoundingBoxes}
      />
      <canvas
        ref={canvasRef}
        className="bounding-box-canvas"
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          pointerEvents: "none"
        }}
      />
    </div>
  );
};
