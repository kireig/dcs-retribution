from PySide6.QtGui import QIcon, QStandardItem

from game.ato.flight import Flight
from game.ato.package import Package
from qt_ui.localization import t
from qt_ui.uiconstants import AIRCRAFT_ICONS


# TODO: Replace with QFlightList.
class QFlightItem(QStandardItem):
    def __init__(self, package: Package, flight: Flight):
        super(QFlightItem, self).__init__()
        self.package = package
        self.flight = flight

        if self.flight.unit_type.dcs_id in AIRCRAFT_ICONS:
            # Replace slashes with underscores because slashes are not allowed in filenames
            icon = QIcon(
                (AIRCRAFT_ICONS[self.flight.unit_type.dcs_id.replace("/", "_")])
            )
            self.setIcon(icon)
        self.setEditable(False)
        task = t(str(flight.flight_type))
        start_type = t(flight.start_type.value)
        flight_text = f"[{task}] {flight.count} x {flight.unit_type} - {start_type}"
        if flight.custom_name:
            flight_text = f"{flight.custom_name} - {flight_text}"
        self.setText(f"{flight_text} {t('at')} {flight.flight_plan.startup_time()}")
