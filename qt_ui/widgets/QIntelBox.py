from typing import Optional

from PySide6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
)

from game import Game
from game.income import Income
from game.theater import Player
from qt_ui.windows.intel import IntelWindow
from qt_ui.localization import t


class QIntelBox(QGroupBox):
    def __init__(self, game: Game) -> None:
        super().__init__(t("Intel"))
        self.setProperty("style", "IntelSummary")

        self.game = game

        columns = QHBoxLayout()
        self.setLayout(columns)

        summary = QGridLayout()
        summary.setContentsMargins(5, 5, 5, 5)

        air_superiority = QLabel(t("Air superiority:"))
        summary.addWidget(air_superiority, 0, 0)
        self.air_strength = QLabel()
        summary.addWidget(self.air_strength, 0, 1)

        front_line = QLabel(t("Front line:"))
        summary.addWidget(front_line, 1, 0)
        self.ground_strength = QLabel()
        summary.addWidget(self.ground_strength, 1, 1)

        economy = QLabel(t("Economic strength:"))
        summary.addWidget(economy, 2, 0)
        self.economic_strength = QLabel()
        summary.addWidget(self.economic_strength, 2, 1)

        self.details = QPushButton()
        self.details.setMinimumHeight(50)
        self.details.setMinimumWidth(210)
        self.details.setLayout(summary)
        columns.addWidget(self.details)
        self.details.clicked.connect(self.open_details_window)
        self.details.setEnabled(False)

        self.update_summary()

        self.details_window: Optional[IntelWindow] = None

    def set_game(self, game: Optional[Game]) -> None:
        self.game = game
        self.details.setEnabled(True)
        self.update_summary()

    @staticmethod
    def forces_strength_text(own: int, enemy: int) -> str:
        if not enemy:
            return t("enemy eliminated")

        ratio = own / enemy
        if ratio < 0.6:
            return t("outnumbered")
        if ratio < 0.8:
            return t("slightly outnumbered")
        if ratio < 1.2:
            return t("evenly matched")
        if ratio < 1.4:
            return t("slight advantage")
        return t("strong advantage")

    def economic_strength_text(self) -> str:
        assert self.game is not None
        own = Income(self.game, player=Player.BLUE).total
        enemy = Income(self.game, player=Player.RED).total

        if not enemy:
            return t("enemy economy ruined")

        ratio = own / enemy
        if ratio < 0.6:
            return t("strong disadvantage")
        if ratio < 0.8:
            return t("slight disadvantage")
        if ratio < 1.2:
            return t("evenly matched")
        if ratio < 1.4:
            return t("slight advantage")
        return t("strong advantage")

    def update_summary(self) -> None:
        if self.game is None:
            self.air_strength.setText(t("no data"))
            self.ground_strength.setText(t("no data"))
            self.economic_strength.setText(t("no data"))
            return

        data = self.game.game_stats.data_per_turn[-1]

        self.air_strength.setText(
            self.forces_strength_text(
                data.allied_units.aircraft_count, data.enemy_units.aircraft_count
            )
        )
        self.ground_strength.setText(
            self.forces_strength_text(
                data.allied_units.vehicles_count, data.enemy_units.vehicles_count
            )
        )
        self.economic_strength.setText(self.economic_strength_text())

        if self.game.turn == 0:
            self.air_strength.setText(t("gathering intel"))
            self.ground_strength.setText(t("gathering intel"))

    def open_details_window(self) -> None:
        self.details_window = IntelWindow(self.game)
        self.details_window.show()
