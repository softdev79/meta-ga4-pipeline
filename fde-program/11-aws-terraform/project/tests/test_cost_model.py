"""The cost model: is the file the one that the program makes, and has every number a source?"""
import importlib.util
from pathlib import Path

from openpyxl import load_workbook

COST = Path(__file__).parent.parent / "cost"
spec = importlib.util.spec_from_file_location("make_cost_model", COST / "make_cost_model.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def cells(book) -> dict:
    return {(sheet.title, cell.coordinate): cell.value for sheet in book for row in sheet.iter_rows() for cell in row if cell.value is not None}


def test_the_file_is_what_the_program_makes(tmp_path):
    model.build().save(tmp_path / "new.xlsx")
    assert cells(load_workbook(tmp_path / "new.xlsx")) == cells(load_workbook(COST / "meridian-cost-model.xlsx")), "run: python cost/make_cost_model.py"


def test_every_number_says_where_it_comes_from():
    assert all(source for *_, source in model.GENERAL + model.SCENARIO)
    assert all(page.startswith("aws.amazon.com/") and sure for *_, page, sure in model.PRICES)


def test_every_name_in_the_inputs_has_a_price():
    known = {name for name, *_ in model.PRICES}
    for key, _, unit, values, *_ in model.SCENARIO:
        if unit == "name":
            assert set(values) <= known, key


def test_no_calculated_cell_shows_an_error():
    shown = cells(load_workbook(COST / "meridian-cost-model.xlsx", data_only=True))
    formulas = [where for where, value in cells(load_workbook(COST / "meridian-cost-model.xlsx")).items() if str(value).startswith("=")]
    assert len(formulas) > 150
    assert not [where for where in formulas if where not in shown or str(shown[where]).startswith("#")]
