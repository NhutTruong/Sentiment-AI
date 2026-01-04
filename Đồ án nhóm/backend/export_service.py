"""
Export Service - Export reports to PDF, Excel, JSON formats
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import io

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting reports in various formats"""
    
    def __init__(self):
        pass
    
    def export_to_json(self, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, Any]:
        """Export data to JSON format"""
        try:
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            return {
                "format": "json",
                "filename": filename,
                "content": json.dumps(data, ensure_ascii=False, indent=2),
                "mime_type": "application/json",
                "size": len(json.dumps(data, ensure_ascii=False))
            }
        except Exception as e:
            logger.exception("Error exporting to JSON")
            raise
    
    def export_to_excel(self, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, Any]:
        """Export data to Excel format"""
        try:
            # Try to import openpyxl or xlsxwriter
            try:
                import openpyxl
                from openpyxl import Workbook
                from openpyxl.styles import Font, PatternFill, Alignment
            except ImportError:
                logger.warning("openpyxl not installed, falling back to CSV")
                return self.export_to_csv(data, filename)
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Report"
            
            # Header style
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            # Write summary sheet
            if "summary" in data:
                self._write_summary_sheet(ws, data["summary"], header_fill, header_font)
            
            # Write products sheet
            if "products" in data or "items" in data:
                products = data.get("products") or data.get("items", [])
                if products:
                    ws2 = wb.create_sheet("Products")
                    self._write_products_sheet(ws2, products, header_fill, header_font)
            
            # Write recommendations sheet
            if "recommendation" in data:
                ws3 = wb.create_sheet("Recommendations")
                self._write_recommendation_sheet(ws3, data["recommendation"], header_fill, header_font)
            
            # Save to bytes
            output = io.BytesIO()
            wb.save(output)
            output.seek(0)
            
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            return {
                "format": "excel",
                "filename": filename,
                "content": output.getvalue(),
                "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "size": len(output.getvalue())
            }
        except Exception as e:
            logger.exception("Error exporting to Excel")
            # Fallback to CSV
            return self.export_to_csv(data, filename)
    
    def export_to_csv(self, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, Any]:
        """Export data to CSV format"""
        try:
            import csv
            import io
            
            output = io.StringIO()
            
            # Write summary
            if "summary" in data:
                writer = csv.writer(output)
                writer.writerow(["Metric", "Value"])
                summary = data["summary"]
                for key, value in summary.items():
                    if isinstance(value, dict):
                        writer.writerow([key, json.dumps(value, ensure_ascii=False)])
                    else:
                        writer.writerow([key, str(value)])
            
            # Write products
            if "products" in data or "items" in data:
                products = data.get("products") or data.get("items", [])
                if products and len(products) > 0:
                    writer = csv.writer(output)
                    writer.writerow([])  # Empty row
                    writer.writerow(["Products"])
                    
                    # Get headers from first product
                    if isinstance(products[0], dict):
                        headers = list(products[0].keys())
                        writer.writerow(headers)
                        for product in products:
                            row = [str(product.get(h, "")) for h in headers]
                            writer.writerow(row)
            
            csv_content = output.getvalue()
            
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            return {
                "format": "csv",
                "filename": filename,
                "content": csv_content.encode('utf-8-sig'),  # BOM for Excel
                "mime_type": "text/csv",
                "size": len(csv_content)
            }
        except Exception as e:
            logger.exception("Error exporting to CSV")
            raise
    
    def export_to_pdf(self, data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, Any]:
        """Export data to PDF format"""
        try:
            # Try to import reportlab
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
                from reportlab.lib import colors
            except ImportError:
                logger.warning("reportlab not installed, PDF export not available")
                return {
                    "format": "pdf",
                    "error": "PDF export requires reportlab library. Please install: pip install reportlab",
                    "fallback": self.export_to_json(data, filename)
                }
            
            output = io.BytesIO()
            doc = SimpleDocTemplate(output, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#1e293b'),
                spaceAfter=30,
            )
            story.append(Paragraph("Sentiview AI - Product Analysis Report", title_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Summary section
            if "summary" in data:
                story.append(Paragraph("Summary", styles['Heading2']))
                summary = data["summary"]
                summary_data = [["Metric", "Value"]]
                for key, value in summary.items():
                    if isinstance(value, dict):
                        value_str = json.dumps(value, ensure_ascii=False)
                    else:
                        value_str = str(value)
                    summary_data.append([key, value_str])
                
                summary_table = Table(summary_data)
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(summary_table)
                story.append(Spacer(1, 0.3*inch))
            
            # Recommendation section
            if "recommendation" in data:
                story.append(Paragraph("Recommendation", styles['Heading2']))
                rec = data["recommendation"]
                if isinstance(rec, dict):
                    rec_text = rec.get("message", "No recommendation available")
                    story.append(Paragraph(rec_text, styles['Normal']))
                story.append(Spacer(1, 0.2*inch))
            
            # Build PDF
            doc.build(story)
            output.seek(0)
            
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            return {
                "format": "pdf",
                "filename": filename,
                "content": output.getvalue(),
                "mime_type": "application/pdf",
                "size": len(output.getvalue())
            }
        except Exception as e:
            logger.exception("Error exporting to PDF")
            return {
                "format": "pdf",
                "error": str(e),
                "fallback": self.export_to_json(data, filename)
            }
    
    def _write_summary_sheet(self, ws, summary: Dict, header_fill, header_font):
        """Write summary data to worksheet"""
        ws.append(["Metric", "Value"])
        for row in ws.iter_rows(min_row=1, max_row=1):
            for cell in row:
                cell.fill = header_fill
                cell.font = header_font
        
        for key, value in summary.items():
            if isinstance(value, dict):
                value_str = json.dumps(value, ensure_ascii=False)
            else:
                value_str = str(value)
            ws.append([key, value_str])
    
    def _write_products_sheet(self, ws, products: List[Dict], header_fill, header_font):
        """Write products data to worksheet"""
        if not products:
            return
        
        # Headers
        headers = list(products[0].keys())
        ws.append(headers)
        
        # Style headers
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        
        # Data
        for product in products:
            row = []
            for header in headers:
                value = product.get(header, "")
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False)
                row.append(str(value))
            ws.append(row)
    
    def _write_recommendation_sheet(self, ws, recommendation: Dict, header_fill, header_font):
        """Write recommendation data to worksheet"""
        ws.append(["Field", "Value"])
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        
        if isinstance(recommendation, dict):
            for key, value in recommendation.items():
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False)
                ws.append([key, str(value)])


# Singleton instance
_export_service = None

def get_export_service() -> ExportService:
    """Get singleton instance"""
    global _export_service
    if _export_service is None:
        _export_service = ExportService()
    return _export_service

