# utils/exporters.py
import os
import json
import datetime
from pathlib import Path

class Exporter:
    """Exporta informes a múltiples formatos."""
    
    def __init__(self, directorio_base: str = "data/reports"):
        self.dir_reports = Path(directorio_base)
        self.dir_backups = Path("data/backups")
        self.dir_reports.mkdir(parents=True, exist_ok=True)
        self.dir_backups.mkdir(parents=True, exist_ok=True)
    
    def _generar_nombre_base(self, objetivo: str) -> str:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = objetivo.replace(" ", "_").lower()[:30]
        return f"research_{slug}_{timestamp}"
    
    def guardar_backup(self, texto: str, objetivo: str) -> str:
        nombre = self._generar_nombre_base(objetivo)
        path = self.dir_backups / f"{nombre}_raw.txt"
        path.write_text(texto, encoding="utf-8")
        return str(path)
    
    def exportar_multiformato(
        self, 
        informe: str, 
        objetivo: str, 
        formatos: list
    ) -> dict:
        """Exporta a todos los formatos solicitados."""
        nombre = self._generar_nombre_base(objetivo)
        archivos = {}
        
        if "markdown" in formatos:
            path = self.dir_reports / f"{nombre}.md"
            path.write_text(informe, encoding="utf-8")
            archivos["markdown"] = str(path)
        
        if "json" in formatos:
            path = self.dir_reports / f"{nombre}.json"
            data = {
                "objetivo": objetivo,
                "timestamp": datetime.datetime.now().isoformat(),
                "contenido": informe
            }
            path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), 
                encoding="utf-8"
            )
            archivos["json"] = str(path)
        
        if "pdf" in formatos:
            try:
                import markdown
                from weasyprint import HTML
                
                html_content = markdown.markdown(
                    informe, extensions=['extra', 'codehilite']
                )
                styled = f"""
                <html><head><style>
                    body {{ font-family: 'Inter', sans-serif; 
                           max-width: 800px; margin: auto; 
                           padding: 40px; }}
                    h1 {{ color: #1a237e; border-bottom: 2px solid #1a237e; }}
                    h2 {{ color: #283593; }}
                    code {{ background: #f5f5f5; padding: 2px 6px; 
                           border-radius: 3px; }}
                </style></head><body>{html_content}</body></html>
                """
                path = self.dir_reports / f"{nombre}.pdf"
                HTML(string=styled).write_pdf(str(path))
                archivos["pdf"] = str(path)
            except ImportError:
                archivos["pdf"] = "ERROR: Instala markdown y weasyprint"
        
        if "docx" in formatos:
            try:
                from docx import Document
                from docx.shared import Pt
                
                doc = Document()
                for line in informe.split("\n"):
                    if line.startswith("# "):
                        doc.add_heading(line[2:], level=1)
                    elif line.startswith("## "):
                        doc.add_heading(line[3:], level=2)
                    elif line.startswith("### "):
                        doc.add_heading(line[4:], level=3)
                    elif line.startswith("- "):
                        doc.add_paragraph(line[2:], style='List Bullet')
                    elif line.strip():
                        doc.add_paragraph(line)
                
                path = self.dir_reports / f"{nombre}.docx"
                doc.save(str(path))
                archivos["docx"] = str(path)
            except ImportError:
                archivos["docx"] = "ERROR: Instala python-docx"
        
        return archivos
