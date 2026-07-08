import csv
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.core.config import settings
from app.models.image import Image
from app.models.analysis import AnalysisResult
from typing import Dict, Any

class ReportService:
    @classmethod
    def generate_pdf_report(
        cls, image: Image, analysis: AnalysisResult, save_filename: str
    ) -> str:
        """
        Generates a publication-grade clinical-style PDF report summarizing quantitative findings.
        """
        dest_path = settings.REPORT_DIR / save_filename
        doc = SimpleDocTemplate(str(dest_path), pagesize=letter)
        styles = getSampleStyleSheet()
        
        # Color Theme: Deep Slate Blue & Teal
        primary_color = colors.HexColor("#1A365D")
        secondary_color = colors.HexColor("#0D9488")
        text_color = colors.HexColor("#334155")
        
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=primary_color,
            spaceAfter=15
        )
        
        h2_style = ParagraphStyle(
            "SectionHeader",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=secondary_color,
            spaceBefore=15,
            spaceAfter=10
        )
        
        body_style = ParagraphStyle(
            "ReportBody",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=text_color,
            leading=14
        )

        story = []
        
        # Header Brand
        story.append(Paragraph(settings.PROJECT_NAME, title_style))
        story.append(Paragraph("Clinical Analysis & Quantitative Report", styles["Normal"]))
        story.append(Spacer(1, 15))
        
        # Horizontal Rule
        story.append(Table([[""]], colWidths=[540], rowHeights=[2], style=TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), primary_color)
        ])))
        story.append(Spacer(1, 15))

        # Metadata Table
        metadata_data = [
            [Paragraph("<b>File Name:</b>", body_style), Paragraph(image.original_filename, body_style),
             Paragraph("<b>Date Generated:</b>", body_style), Paragraph(analysis.created_at.strftime("%Y-%m-%d %H:%M:%S"), body_style)],
            [Paragraph("<b>Modality:</b>", body_style), Paragraph(image.modality, body_style),
             Paragraph("<b>File Format:</b>", body_style), Paragraph(image.format, body_style)],
            [Paragraph("<b>Dimensions:</b>", body_style), Paragraph(f"{image.width} x {image.height} px", body_style),
             Paragraph("<b>Analysis Status:</b>", body_style), Paragraph(analysis.status.upper(), body_style)]
        ]
        
        t_meta = Table(metadata_data, colWidths=[110, 160, 110, 160])
        t_meta.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_meta)
        story.append(Spacer(1, 15))

        # Diagnostic Findings (Classification)
        story.append(Paragraph("Diagnostic Classification", h2_style))
        classifications = analysis.classifications_json
        if classifications:
            # Sort findings by confidence
            sorted_classes = sorted(classifications.items(), key=lambda x: x[1], reverse=True)
            findings_data = [["Diagnostic Label", "Confidence Index"]]
            for label_name, prob in sorted_classes[:3]:
                findings_data.append([label_name, f"{prob * 100:.2f}%"])
            
            t_find = Table(findings_data, colWidths=[270, 270])
            t_find.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), primary_color),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
            ]))
            story.append(t_find)
        else:
            story.append(Paragraph("No diagnostic classification findings loaded.", body_style))
        story.append(Spacer(1, 15))

        # Quantitative Metrics (Morphological parameters)
        story.append(Paragraph("Quantitative Structural Analysis", h2_style))
        metrics = analysis.metrics_json
        if metrics:
            story.append(Paragraph(f"<b>Total Component Count:</b> {metrics.get('object_count', 0)} structures detected.", body_style))
            story.append(Paragraph(f"<b>Area Coverage Density:</b> {metrics.get('density_percent', 0.0):.3f}% of pixel canvas.", body_style))
            story.append(Paragraph(f"<b>Total Clinical Area:</b> {metrics.get('total_area_mm2', 0.0):.3f} mm².", body_style))
            story.append(Spacer(1, 10))
            
            # Table listing properties of top objects
            objects = metrics.get("objects", [])
            if objects:
                obj_data = [["ID", "Area (pixels)", "Area (mm²)", "Circularity", "Mean Intensity"]]
                for obj in objects[:5]:
                    obj_data.append([
                        str(obj["id"]),
                        f"{obj['area_pixels']:.1f}",
                        f"{obj['area_mm2']:.3f}",
                        f"{obj['circularity']:.3f}",
                        f"{obj['mean_intensity']:.2f}"
                    ])
                
                t_obj = Table(obj_data, colWidths=[50, 120, 120, 125, 125])
                t_obj.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), secondary_color),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
                ]))
                story.append(t_obj)
        else:
            story.append(Paragraph("No quantitative metrics calculated.", body_style))
        story.append(Spacer(1, 20))

        # Footer Signature
        story.append(Paragraph("This report was compiled automatically using the BioMed Vision Suite pipeline.", body_style))
        story.append(Paragraph("Platform Developer: <b>Reshma</b>", body_style))
        
        doc.build(story)
        return str(dest_path)

    @classmethod
    def generate_csv_report(cls, analysis: AnalysisResult, save_filename: str) -> str:
        """
        Compiles and exports analysis metrics as a CSV spreadsheet.
        """
        dest_path = settings.REPORT_DIR / save_filename
        metrics = analysis.metrics_json
        objects = metrics.get("objects", [])

        with open(dest_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Structure ID", "Area (pixels)", "Area (mm2)", "Perimeter (pixels)", "Perimeter (mm)", "Centroid X", "Centroid Y", "Circularity", "Mean Intensity", "Intensity StdDev"])
            
            for obj in objects:
                centroid = obj.get("centroid", [0.0, 0.0])
                writer.writerow([
                    obj.get("id"),
                    obj.get("area_pixels"),
                    obj.get("area_mm2"),
                    obj.get("perimeter_pixels"),
                    obj.get("perimeter_mm"),
                    centroid[0],
                    centroid[1],
                    obj.get("circularity"),
                    obj.get("mean_intensity"),
                    obj.get("std_intensity")
                ])
                
        return str(dest_path)
