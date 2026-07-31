from windows_control_center.ui.theme import build_application_stylesheet


def test_build_application_stylesheet_contains_core_ui_selectors() -> None:
    stylesheet = build_application_stylesheet("dark")

    assert "QMainWindow" in stylesheet
    assert "QPushButton:hover" in stylesheet
    assert "QTableView::item:hover" in stylesheet
    assert "QPushButton:disabled" in stylesheet
    assert "QMenu::item" in stylesheet
    assert "QHeaderView::section" in stylesheet
    assert "border-radius" in stylesheet


def test_build_application_stylesheet_has_light_and_dark_variants() -> None:
    light_sheet = build_application_stylesheet("light")
    dark_sheet = build_application_stylesheet("dark")

    assert "background-color: rgb(255, 255, 255)" in light_sheet
    assert "background-color: rgb(32, 32, 32)" in dark_sheet
