from shutil import copyfile

from openpyxl import load_workbook

from .base import Doc


def read(path):
    workbook = load_workbook(path, rich_text=True)
    # Iterate materialized cells so a single distant cell does not fill a sheet-sized rectangle.
    cells = [
        cell
        for sheet in workbook.worksheets if sheet.sheet_state == "visible"
        for _, cell in sorted(sheet._cells.items())
        if cell.data_type == "s" and isinstance(cell.value, str) and cell.value.strip()
        and not cell.hyperlink
    ]
    return Doc(
        [cell.value for cell in cells], "xlsx",
        meta={
            "workbook": workbook, "cells": cells,
            "locations": [f"{cell.parent.title}!{cell.coordinate}" for cell in cells],
        },
    )


def write(doc, units, out):
    if units == doc.units:
        copyfile(doc.meta["src"], out)
        return
    workbook = doc.meta["workbook"]
    for cell, old, new in zip(doc.meta["cells"], doc.units, units, strict=True):
        if new != old:
            if len(new) > 32767:
                raise ValueError(f"rewritten cell {cell.coordinate} exceeds Excel's text limit")
            cell.value = new
            cell.data_type = "s"
    workbook.save(out)
