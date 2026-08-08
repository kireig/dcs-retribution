from PySide6.QtWidgets import QLabel, QGroupBox, QGridLayout

from qt_ui.uiconstants import AIRCRAFT_ICONS
from qt_ui.localization import t


class QFlightTypeTaskInfo(QGroupBox):
    def __init__(self, flight):
        super(QFlightTypeTaskInfo, self).__init__(t("Flight"))
        self.flight = flight

        layout = QGridLayout()

        self.aircraft_icon = QLabel()
        # Replace slashes with underscores because slashes are not allowed in filenames
        if self.flight.unit_type.dcs_id.replace("/", "_") in AIRCRAFT_ICONS:
            self.aircraft_icon.setPixmap(
                AIRCRAFT_ICONS[self.flight.unit_type.dcs_id.replace("/", "_")]
            )

        self.task = QLabel(t("Task:"))
        self.task_type = QLabel(t(str(flight.flight_type)))
        self.task_type.setProperty("style", flight.flight_type.name)

        layout.addWidget(self.aircraft_icon, 0, 0)

        layout.addWidget(self.task, 1, 0)
        layout.addWidget(self.task_type, 1, 1)

        self.setLayout(layout)
