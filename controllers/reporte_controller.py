from typing import Dict, Any, Tuple
import pandas as pd
from models.dao.reporte_dao import ReporteDAO
from utils.excel_exporter import ExcelExporter


class ReporteController:
    """Controlador de generación de métricas, analítica en Pandas y exportación a Excel."""

    TIPOS_REPORTE = {
        "catalogo": "Catálogo General y Stock de Ejemplares",
        "prestamos_activos": "Préstamos Activos y en Curso",
        "morosidad": "Reporte de Morosidad y Préstamos Vencidos",
        "inventario_fisico": "Inventario Físico Detallado por Ejemplar",
    }

    def __init__(self):
        self.reporte_dao = ReporteDAO()

    def get_dashboard_kpis(self) -> Dict[str, Any]:
        return self.reporte_dao.get_dashboard_kpis()

    def get_dataframe_reporte(self, tipo_reporte: str) -> pd.DataFrame:
        if tipo_reporte == "catalogo":
            return self.reporte_dao.get_reporte_catalogo_stock()
        elif tipo_reporte == "prestamos_activos":
            return self.reporte_dao.get_reporte_prestamos_activos()
        elif tipo_reporte == "morosidad":
            return self.reporte_dao.get_reporte_morosidad()
        elif tipo_reporte == "inventario_fisico":
            return self.reporte_dao.get_reporte_inventario_fisico()
        else:
            return pd.DataFrame()

    def get_reporte_df(self, tipo_reporte: str) -> pd.DataFrame:
        """Alias conveniente para get_dataframe_reporte."""
        return self.get_dataframe_reporte(tipo_reporte)

    def exportar_reporte_excel(self, tipo_reporte: str, file_path: str) -> Tuple[bool, str]:
        if tipo_reporte not in self.TIPOS_REPORTE:
            return False, "Tipo de reporte no reconocido."

        df = self.get_dataframe_reporte(tipo_reporte)
        titulo = self.TIPOS_REPORTE[tipo_reporte]

        try:
            ExcelExporter.export_dataframe(
                df=df,
                file_path=file_path,
                sheet_title=tipo_reporte.replace("_", " ").title(),
                report_title=f"REPORTE: {titulo.upper()}",
            )
            return True, f"Reporte exportado exitosamente a:\n{file_path}"
        except Exception as e:
            return False, f"Error al generar archivo Excel: {e}"

    def exportar_excel(self, tipo_reporte: str, file_path: str) -> Tuple[bool, str]:
        """Alias conveniente para exportar_reporte_excel."""
        return self.exportar_reporte_excel(tipo_reporte, file_path)
