from datetime import datetime
from typing import Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd


class ExcelExporter:
    """
    Exportador profesional de DataFrames a libros Excel (.xlsx) con estilos,
    paleta institucional, cabeceras personalizadas y ajuste de columnas.
    """

    @staticmethod
    def export_dataframe(
        df: pd.DataFrame,
        file_path: str,
        sheet_title: str = "Reporte",
        report_title: str = "SISTEMA DE GESTIÓN DE BIBLIOTECA",
        subtitle: Optional[str] = None,
    ) -> bool:
        """
        Exporta el DataFrame a un archivo Excel formateado con openpyxl.
        """
        if df.empty:
            # Crear un dataframe informativo para evitar archivo corrupto
            df = pd.DataFrame([{"Información": "No se encontraron registros para este reporte."}])

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_title[:31]  # Límite de Excel para nombres de hoja
        ws.views.sheetView[0].showGridLines = True

        # Paleta de colores
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        zebra_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
        title_font = Font(name="Segoe UI", size=15, bold=True, color="1F4E79")
        subtitle_font = Font(name="Segoe UI", size=10, italic=True, color="595959")
        header_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
        cell_font = Font(name="Segoe UI", size=10, color="000000")

        thin_side = Side(border_style="thin", color="D9D9D9")
        thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

        # 1. Título principal
        ws["A1"] = report_title.upper()
        ws["A1"].font = title_font

        # 2. Subtítulo con fecha y hora
        fecha_gen = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        sub_text = f"Generado el: {fecha_gen} | Total de registros: {len(df)}"
        if subtitle:
            sub_text = f"{subtitle} | {sub_text}"
        ws["A2"] = sub_text
        ws["A2"].font = subtitle_font

        start_row = 4

        # 3. Encabezados de columnas
        headers = list(df.columns)
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=start_row, column=col_idx, value=str(header))
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
        ws.row_dimensions[start_row].height = 28

        # 4. Datos
        for row_idx, row_data in enumerate(df.itertuples(index=False), start=start_row + 1):
            is_even = (row_idx % 2 == 0)
            ws.row_dimensions[row_idx].height = 20
            for col_idx, value in enumerate(row_data, start=1):
                # Conversión de valores None/NaN
                if pd.isna(value):
                    cell_val = ""
                else:
                    cell_val = value

                cell = ws.cell(row=row_idx, column=col_idx, value=cell_val)
                cell.font = cell_font
                cell.border = thin_border

                if is_even:
                    cell.fill = zebra_fill

                # Alineación según tipo
                if isinstance(cell_val, (int, float)):
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                elif str(cell_val).startswith("EJ-") or str(cell_val).isdigit():
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")

                # Resaltado condicional básico de estado
                val_str = str(cell_val).strip()
                if val_str in ("Disponible", "Habilitado", "Devuelto", "A TIEMPO"):
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="1E7E34")
                elif val_str in ("Prestado", "En Reposición"):
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="B8860B")
                elif "VENCIDO" in val_str or val_str in ("Dañado", "Baja", "Suspendido", "Atrasado"):
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="C00000")

        # 5. Autoajuste de ancho de columnas
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                # Saltar títulos combinados o filas iniciales
                if cell.row < start_row:
                    continue
                val = str(cell.value or "")
                if len(val) > max_len:
                    max_len = len(val)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

        wb.save(file_path)
        return True
