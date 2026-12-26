"""Build the supplier scorecard workbook. Scores are live formulas with editable weights."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L

from .analysis import WEIGHTS
from .common import REPORTS

F, HEAD = "Arial", PatternFill("solid", fgColor="1B64BE")


def build(s, path=REPORTS / "supplier_scorecard.xlsx"):
    wb = Workbook()
    ws, w = wb.active, wb.create_sheet("Weights")
    ws.title = "Scorecard"
    for sh, t, n in ((ws, "Supplier scorecard", "Blue = data. Black/green = formulas. Synthetic data. Change weights on the Weights sheet."),
                     (w, "Scoring weights", "Edit the yellow cells. The check must read OK.")):
        sh["A1"], sh["A2"] = t, n
        sh["A1"].font, sh["A2"].font = Font(name=F, bold=True, size=14), Font(name=F, italic=True, color="666666")
        sh.sheet_view.showGridLines = False
    heads = ["Supplier", "Category", "Audit", "Spend (USD)", "OTIF", "Defect rate", "Contract share", "Category share",
             "Score", "Review?"]
    for sh, hs in ((ws, heads), (w, ["Criterion", "Weight"])):
        for i, h in enumerate(hs, 1):
            c = sh.cell(4, i, h)
            c.font, c.fill, c.alignment = Font(name=F, bold=True, color="FFFFFF"), HEAD, Alignment(wrap_text=True)
            sh.column_dimensions[L(i)].width = 18 if i < 3 else 13
        sh.freeze_panes = "A5"
    names = {"otif": "On time in full", "quality": "Quality", "contract": "Contract use", "audit": "Valid audit"}
    for i, (k, v) in enumerate(WEIGHTS.items(), 5):
        w.cell(i, 1, names[k]).font = Font(name=F)
        c = w.cell(i, 2, v)
        c.font, c.number_format, c.fill = Font(name=F, color="0000FF"), "0%", PatternFill("solid", fgColor="FFFF99")
    w["A9"], w["B9"] = "Check", '=IF(ABS(SUM(B5:B8)-1)<0.0001,"OK","Weights must total 100%")'
    w["A9"].font = w["B9"].font = Font(name=F, bold=True)
    for i, x in enumerate(s.itertuples(), 5):
        vals = [(x.supplier_id, "General"), (x.category, "General"), (x.audit_status, "General"), (round(x.spend, 0), "#,##0"),
                (round(x.otif, 5), "0.0%"), (round(x.defect_rate, 6), "0.0%"), (round(x.contract_share, 5), "0%"),
                (round(x.category_share, 5), "0%"),
                (f'=100*(MAX(0,MIN(1,(E{i}-0.8)/0.18))*Weights!$B$5+MAX(0,MIN(1,1-F{i}/0.04))*Weights!$B$6'
                 f'+G{i}*Weights!$B$7+IF(C{i}="Valid",1,0)*Weights!$B$8)', "0.0"),
                (f'=IF(OR(I{i}<50,AND(C{i}="Expired",H{i}>0.25)),"Yes","No")', "General")]
        for j, (v, fmt) in enumerate(vals, 1):
            c = ws.cell(i, j, v)
            c.number_format = fmt
            c.font = Font(name=F, color="0000FF" if 3 < j < 9 else "008000" if j == 9 else "000000")
    ws.auto_filter.ref = f"A4:J{4 + len(s)}"
    wb.save(path)
