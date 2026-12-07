from io import BytesIO
import pandas as pd

def workbook_bytes(sheets):
    buffer=BytesIO()
    with pd.ExcelWriter(buffer,engine="openpyxl") as writer:
        for name,df in sheets.items():
            df.to_excel(writer,sheet_name=name[:31],index=False)
    return buffer.getvalue()
