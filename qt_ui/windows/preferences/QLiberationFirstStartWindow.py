from PySide6.QtGui import QIcon, Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QPushButton,
    QHBoxLayout,
    QTextEdit,
)

from qt_ui.windows.preferences.QLiberationPreferences import QLiberationPreferences


class QLiberationFirstStartWindow(QDialog):
    def __init__(self):
        super(QLiberationFirstStartWindow, self).__init__()

        self.setModal(True)
        self.setWindowTitle("首次启动配置")
        self.setMinimumSize(500, 200)
        self.setWindowIcon(QIcon("./resources/icon.png"))
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Dialog
            | Qt.WindowType.WindowTitleHint
        )
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.preferences = QLiberationPreferences()

        WARN_TEXT = """
        <strong>欢迎使用 DCS Retribution！</strong>
        <br/><br/>
        <strong>请花 30 秒阅读以下说明：</strong>

        <p>DCS Retribution 将修改 DCS 安装目录中的以下文件：</p>
        <br/>
        <strong>&lt;dcs_installation_directory&gt;/Scripts/MissionScripting.lua</strong><br/>

        <p>
        这会解除 DCS World Lua 脚本环境的一些安全限制，以便 DCS World 与 DCS Retribution 通信。
        但是，这个文件被修改后，恶意任务文件可能获得访问本机文件系统的权限。
        </p>

        <p>因此，在 DCS Retribution 运行期间，请不要加入不可信的服务器，也不要打开不可信的任务文件。</p>

        <p>DCS Retribution 关闭时会恢复原始的 MissionScripting 文件。</p>

        <p>
        如果 DCS Retribution 意外崩溃，原始文件可能无法自动恢复。
        此时可以使用 DCS Retribution 目录中的备份文件：
        </p>

        <br/>
        <strong>./resources/scripts/MissionScripting.original.lua</strong><br/>

        <p>将它复制到 DCS 安装目录，以替换当前文件：</p>

        <br/>
        <strong>&lt;dcs_installation_directory&gt;/Scripts/MissionScripting.lua</strong><br/>

        <p>点击下面的按钮后，程序会替换 DCS 安装目录中的文件。</p>

        <br/>
        <p>如果 DCS 安装目录留空，DCS Retribution 将无法自动替换 MissionScripting.lua，程序也无法正常工作！
        在这种情况下，需要手动完成修改。最简单的方法是用 dcs-retribution 发行包中的文件替换原文件：
        &lt;dcs_retribution_installation&gt;/resources/scripts/MissionScripting.lua。
        <br/><br/>更多手动修改方法请参考 GitHub 上 Retribution Wiki 的 Dedicated Server Guide 页面。</p>

        <br/><br/>
        <strong>感谢阅读！</strong>
        """
        self.warning_text = QTextEdit(WARN_TEXT)
        self.warning_text.setReadOnly(True)
        self.apply_button = QPushButton("我已阅读并接受")
        self.apply_button.clicked.connect(lambda: self.apply())
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.addWidget(self.preferences)
        layout.addWidget(self.warning_text)
        layout.addStretch()
        apply_btn_layout = QHBoxLayout()
        apply_btn_layout.addStretch()
        apply_btn_layout.addWidget(self.apply_button)
        layout.addLayout(apply_btn_layout)
        self.setLayout(layout)

    def apply(self):
        if self.preferences.apply():
            self.close()
