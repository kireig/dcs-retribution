"""Small runtime translation layer for the first Chinese UI build.

The project predates a localization system and most Qt strings are assigned directly
to widgets.  This module translates the visible controls at runtime without changing
the internal identifiers used by saves, campaign files, or DCS mission generation.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PySide6.QtCore import QEvent, QObject
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractButton,
    QComboBox,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
        QMenu,
        QMenuBar,
    QTabWidget,
    QToolBar,
    QWizardPage,
    QWidget,
)


_FALLBACK_TRANSLATIONS = {
    "Ready": "就绪",
    "New Game": "新建战役",
    "Open": "打开",
    "Save": "保存",
    "Save As": "另存为",
    "Preferences": "偏好设置",
    "Settings": "设置",
    "Stats": "统计",
    "Notes": "笔记",
    "Help": "帮助",
    "File": "文件",
    "Actions": "操作",
    "Links": "链接",
    "Exit": "退出",
    "Pass Turn": "跳过回合",
    "Begin Campaign": "开始战役",
    "Take off": "起飞",
    "Air Wing": "航空联队",
    "Transfers": "调动",
    "Misc": "其他",
    "Proceed": "继续",
    "Intel": "情报",
    "Flights": "飞行队",
    "Packages": "任务编组",
    "Edit": "编辑",
    "Clone": "克隆",
    "Cancel": "取消",
    "Abort": "中止",
    "Delete": "删除",
    "Apply": "应用",
    "Close": "关闭",
    "OK": "确定",
    "Yes": "是",
    "No": "否",
    "Accept": "接受",
    "Reject": "拒绝",
    "Buy": "购买",
    "Repair": "维修",
    "Sell": "出售",
    "Reset": "重置",
}


# Mission-planning strings are presentation-only.  The corresponding enum
# values, object names, and combo-box user data remain unchanged so campaign
# saves and DCS mission generation keep their original format.
_MISSION_TRANSLATIONS = {
    "Flight": "\u98de\u884c\u4efb\u52a1",
    "Task:": "\u4efb\u52a1\uff1a",
    "Aircraft:": "\u98de\u673a\uff1a",
    "Squadron:": "\u4e2d\u961f\uff1a",
    "Divert:": "\u5907\u964d\uff1a",
    "Size:": "\u7f16\u7ec4\u89c4\u6a21\uff1a",
    "Loadout:": "\u8f7d\u8377\uff1a",
    "Assigned pilots:": "\u5df2\u5206\u914d\u98de\u884c\u5458\uff1a",
    "Start type:": "\u8d77\u98de\u65b9\u5f0f\uff1a",
    "Custom Flight Name (Optional)": "\u81ea\u5b9a\u4e49\u98de\u884c\u4efb\u52a1\u540d\u79f0\uff08\u53ef\u9009\uff09",
    "General Flight settings": "\u98de\u884c\u4efb\u52a1\u5e38\u89c4\u8bbe\u7f6e",
    "Flight plan properties": "\u98de\u884c\u8ba1\u5212\u5c5e\u6027",
    "Payload": "\u8f7d\u8377",
    "Waypoints": "\u822a\u70b9",
    "Flight member:": "\u7f16\u7ec4\u6210\u5458\uff1a",
    "Use same loadout for all flight members": "\u6240\u6709\u7f16\u7ec4\u6210\u5458\u4f7f\u7528\u76f8\u540c\u8f7d\u8377",
    "Use same livery for all flight members": "\u6240\u6709\u7f16\u7ec4\u6210\u5458\u4f7f\u7528\u76f8\u540c\u6d82\u88c5",
    "Internal Fuel Quantity: ": "\u5185\u90e8\u71c3\u6cb9\u91cf\uff1a",
    "Preset laser code for weapons:": "\u6b66\u5668\u9884\u8bbe\u6fc0\u5149\u7801\uff1a",
    "Warning: AI flights should use the same loadout for all members.": "\u8b66\u544a\uff1aAI \u98de\u884c\u4efb\u52a1\u7684\u6240\u6709\u6210\u5458\u5e94\u4f7f\u7528\u76f8\u540c\u8f7d\u8377\u3002",
    "Equipped weapons will be pre-configured to the selected laser code at mission start.": "\u4efb\u52a1\u5f00\u59cb\u65f6\uff0c\u5df2\u88c5\u5907\u7684\u6b66\u5668\u5c06\u9884\u8bbe\u4e3a\u9009\u5b9a\u7684\u6fc0\u5149\u7801\u3002",
    "How to create your own default loadout": "\u5982\u4f55\u521b\u5efa\u81ea\u5b9a\u4e49\u9ed8\u8ba4\u8f7d\u8377",
    "Assigned TGP laser code:": "\u5df2\u5206\u914d\u7684 TGP \u6fc0\u5149\u7801\uff1a",
    "No loadouts available": "\u6ca1\u6709\u53ef\u7528\u8f7d\u8377",
    "No capable aircraft available": "\u6ca1\u6709\u53ef\u6267\u884c\u8be5\u4efb\u52a1\u7684\u98de\u673a",
    "No task selected": "\u672a\u9009\u62e9\u4efb\u52a1",
    "No aircraft selected": "\u672a\u9009\u62e9\u98de\u673a",
    "No aircraft": "\u65e0\u98de\u673a",
    "Unassigned": "\u672a\u5206\u914d",
    "Player": "\u73a9\u5bb6",
    "Aircraft count:": "\u98de\u673a\u6570\u91cf\uff1a",
    "Change Squadron": "\u66f4\u6362\u4e2d\u961f",
    "Slots": "\u7f16\u7ec4\u69fd\u4f4d",
    "Accept": "\u63a5\u53d7",
    "Mission Package": "\u4efb\u52a1\u5305",
    "Package Type:": "\u4efb\u52a1\u5305\u7c7b\u578b\uff1a",
    "Package Name:": "\u4efb\u52a1\u5305\u540d\u79f0\uff1a",
    "Time Over Target:": "\u76ee\u6807\u4e0a\u7a7a\u65f6\u95f4\uff1a",
    "Package TOT relative to mission TOT": "\u4efb\u52a1\u5305 TOT \u76f8\u5bf9\u4efb\u52a1 TOT",
    "ASAP": "\u5c3d\u5feb",
    "Add Flight": "\u6dfb\u52a0\u98de\u884c\u4efb\u52a1",
    "Delete Selected": "\u5220\u9664\u6240\u9009",
    "Auto Create": "\u81ea\u52a8\u521b\u5efa",
    "Delete package": "\u5220\u9664\u4efb\u52a1\u5305",
    "Done": "\u5b8c\u6210",
    "Invalid Package": "\u65e0\u6548\u4efb\u52a1\u5305",
    "Package cannot contain only escort flights.": "\u4efb\u52a1\u5305\u4e0d\u80fd\u53ea\u5305\u542b\u62a4\u822a\u98de\u884c\u4efb\u52a1\u3002",
    "Unable to plan package": "\u65e0\u6cd5\u89c4\u5212\u4efb\u52a1\u5305",
    "Auto-create package failed due to insufficient aircraft and/or pilots.": "\u7531\u4e8e\u53ef\u7528\u98de\u673a\u548c/\u6216\u98de\u884c\u5458\u4e0d\u8db3\uff0c\u81ea\u52a8\u521b\u5efa\u4efb\u52a1\u5305\u5931\u8d25\u3002",
    "Recreate as": "\u91cd\u65b0\u751f\u6210\u4e3a",
    "Generator :": "\u751f\u6210\u5668\uff1a",
    "AI compatible": "\u517c\u5bb9 AI",
    "Insert NAV point": "\u63d2\u5165 NAV \u822a\u70b9",
    "Advanced : ": "\u9ad8\u7ea7\uff1a",
    "Do not use for AI flights": "\u4e0d\u8981\u7528\u4e8e AI \u98de\u884c\u4efb\u52a1",
    "Add RTB Waypoint": "\u6dfb\u52a0\u8fd4\u822a\u822a\u70b9",
    "Add Waypoint": "\u6dfb\u52a0\u822a\u70b9",
    "Waypoint": "\u822a\u70b9",
    "Name : ": "\u540d\u79f0\uff1a",
    "Description : ": "\u63cf\u8ff0\uff1a",
    "Alt : ": "\u9ad8\u5ea6\uff1a",
    "Waypoint : ": "\u822a\u70b9\uff1a",
    "Include all objects from the same location : ": "\u5305\u542b\u540c\u4e00\u4f4d\u7f6e\u7684\u6240\u6709\u5bf9\u8c61\uff1a",
    "Add Predefined Waypoint": "\u6dfb\u52a0\u9884\u5b9a\u4e49\u822a\u70b9",
    "Failed to add NAV waypoint": "\u6dfb\u52a0 NAV \u822a\u70b9\u5931\u8d25",
    "Degrade flight-plan?": "\u964d\u7ea7\u98de\u884c\u8ba1\u5212\uff1f",
    "Regenerate flight?": "\u91cd\u65b0\u751f\u6210\u98de\u884c\u4efb\u52a1\uff1f",
    "Changing the flight type will reset its flight plan. Do you want to continue?": "\u66f4\u6539\u4efb\u52a1\u7c7b\u578b\u5c06\u91cd\u7f6e\u98de\u884c\u8ba1\u5212\u3002\u662f\u5426\u7ee7\u7eed\uff1f",
    "Flight TOT offset from package TOT": "\u98de\u884c\u4efb\u52a1 TOT \u76f8\u5bf9\u4efb\u52a1\u5305 TOT \u7684\u504f\u79fb",
    "TOT Offset (minutes:seconds)": "TOT \u504f\u79fb\uff08\u5206\u949f\uff1a\u79d2\uff09",
    "Ahead of package": "\u65e9\u4e8e\u4efb\u52a1\u5305",
    "Arrival:": "\u5230\u8fbe\uff1a",
    "Determined based on the package TOT. Edit the package to adjust the TOT.": "\u6839\u636e\u4efb\u52a1\u5305 TOT \u786e\u5b9a\u3002\u8bf7\u7f16\u8f91\u4efb\u52a1\u5305\u4ee5\u8c03\u6574 TOT\u3002",
    "Start type": "\u8d77\u98de\u65b9\u5f0f",
    "Cold": "\u51b7\u542f\u52a8",
    "Warm": "\u70ed\u542f\u52a8",
    "Runway": "\u8dd1\u9053",
    "In Flight": "\u7a7a\u4e2d",
    "Time Over Target": "\u76ee\u6807\u4e0a\u7a7a\u65f6\u95f4",
    "TARCAP": "\u76ee\u6807\u533a\u57df\u6218\u6597\u7a7a\u4e2d\u5de1\u903b",
    "BARCAP": "\u6218\u6597\u7a7a\u4e2d\u5de1\u903b",
    "CAS": "\u8fd1\u8ddd\u7a7a\u4e2d\u652f\u63f4",
    "Intercept": "\u62e6\u622a",
    "Strike": "\u6253\u51fb",
    "Anti-ship": "\u53cd\u8230",
    "SEAD": "\u538b\u5236\u654c\u65b9\u9632\u7a7a",
    "DEAD": "\u6467\u6bc1\u654c\u65b9\u9632\u7a7a",
    "Escort": "\u62a4\u822a",
    "SEAD Escort": "\u9632\u7a7a\u538b\u5236\u62a4\u822a",
    "BAI": "\u6218\u573a\u7a7a\u4e2d\u906e\u65ad",
    "Fighter sweep": "\u6218\u6597\u673a\u626b\u8361",
    "OCA/Runway": "\u8fdb\u653b\u6027\u53cd\u7a7a\u4f5c\u6218/\u8dd1\u9053",
    "OCA/Aircraft": "\u8fdb\u653b\u6027\u53cd\u7a7a\u4f5c\u6218/\u98de\u673a",
    "AEW&C": "\u7a7a\u4e2d\u9884\u8b66\u4e0e\u6307\u6325",
    "Transport": "\u8fd0\u8f93",
    "Refueling": "\u7a7a\u4e2d\u52a0\u6cb9",
    "Ferry": "\u8f6c\u573a",
    "Air Assault": "\u7a7a\u4e2d\u7a81\u51fb",
    "SEAD Sweep": "\u9632\u7a7a\u538b\u5236\u626b\u8361",
    "Cargo Transport": "\u8d27\u8fd0",
    "Armed Recon": "\u6b66\u88c5\u4fa6\u5bdf",
    "Recovery": "\u56de\u6536\u52a0\u6cb9\u673a",
    "No mission": "\u65e0\u4efb\u52a1",
    "OCA Strike": "\u8fdb\u653b\u6027\u53cd\u7a7a\u4f5c\u6218",
    "Name": "\u540d\u79f0",
    "Alt (ft)": "\u9ad8\u5ea6\uff08\u82f1\u5c3a\uff09",
    "Alt Type": "\u9ad8\u5ea6\u7c7b\u578b",
    "TOT/DEPART": "TOT/\u51fa\u53d1",
    "Depart ": "\u51fa\u53d1 ",
    "No Settings": "\u65e0\u53ef\u914d\u7f6e\u8bbe\u7f6e",
    "Reset to Defaults": "\u6062\u590d\u9ed8\u8ba4\u503c",
    "Reset Settings": "\u91cd\u7f6e\u8bbe\u7f6e",
    "Are you sure you want to reset all settings to their default values?": "\u786e\u5b9a\u8981\u5c06\u6240\u6709\u8bbe\u7f6e\u6062\u590d\u4e3a\u9ed8\u8ba4\u503c\u5417\uff1f",
    "Read-only": "\u53ea\u8bfb",
    "Save Payload": "\u4fdd\u5b58\u8f7d\u8377",
    "Create Backup": "\u521b\u5efa\u5907\u4efd",
    "Backup Payload": "\u5907\u4efd\u8f7d\u8377",
    "Payload Saved": "\u8f7d\u8377\u5df2\u4fdd\u5b58",
    "Save payload": "\u4fdd\u5b58\u8f7d\u8377",
    "Enter a name for the payload to be saved:": "\u8bf7\u8f93\u5165\u8981\u4fdd\u5b58\u7684\u8f7d\u8377\u540d\u79f0\uff1a",
    "Weapon Settings": "\u6b66\u5668\u8bbe\u7f6e",
    "Invalid Value": "\u65e0\u6548\u503c",
    "Create flight": "\u521b\u5efa\u98de\u884c\u4efb\u52a1",
    "Edit flight": "\u7f16\u8f91\u98de\u884c\u4efb\u52a1",
    "Auto-Create Package": "\u81ea\u52a8\u521b\u5efa\u4efb\u52a1\u5305",
    "Could not create flight": "\u65e0\u6cd5\u521b\u5efa\u98de\u884c\u4efb\u52a1",
    "Could not edit flight": "\u65e0\u6cd5\u7f16\u8f91\u98de\u884c\u4efb\u52a1",
    "Could not update flight plan": "\u65e0\u6cd5\u66f4\u65b0\u98de\u884c\u8ba1\u5212",
    "Could not recreate flight": "\u65e0\u6cd5\u91cd\u65b0\u751f\u6210\u98de\u884c\u4efb\u52a1",
    "You must select an aircraft type.": "\u5fc5\u987b\u9009\u62e9\u98de\u673a\u7c7b\u578b\u3002",
    "You must select a squadron.": "\u5fc5\u987b\u9009\u62e9\u4e2d\u961f\u3002",
    "Flight must have at least one aircraft.": "\u98de\u884c\u4efb\u52a1\u81f3\u5c11\u9700\u8981\u4e00\u67b6\u98de\u673a\u3002",
    "Cannot include | in flight name": "\u98de\u884c\u4efb\u52a1\u540d\u79f0\u4e0d\u80fd\u5305\u542b |",
    "Selects the start type for this flight.": "\u9009\u62e9\u6b64\u98de\u884c\u4efb\u52a1\u7684\u8d77\u98de\u65b9\u5f0f\u3002",
    "Any option other than Cold will make this flight non-targetable by OCA/Aircraft missions. This will affect game balance.": "\u9664\u4e86\u51b7\u542f\u52a8\u4ee5\u5916\uff0c\u5176\u4ed6\u9009\u9879\u4f1a\u4f7f\u8be5\u98de\u884c\u4efb\u52a1\u65e0\u6cd5\u6210\u4e3a OCA/\u98de\u673a\u4efb\u52a1\u7684\u76ee\u6807\u3002\u8fd9\u4f1a\u5f71\u54cd\u6e38\u620f\u5e73\u8861\u3002",
    "Any option other than Cold will make this flight non-targetable<br />by OCA/Aircraft missions. This will affect game balance.": "\u9664\u4e86\u51b7\u542f\u52a8\u4ee5\u5916\uff0c\u5176\u4ed6\u9009\u9879\u4f1a\u4f7f\u8be5\u98de\u884c\u4efb\u52a1\u65e0\u6cd5\u6210\u4e3a OCA/\u98de\u673a\u4efb\u52a1\u7684\u76ee\u6807\u3002\u8fd9\u4f1a\u5f71\u54cd\u6e38\u620f\u5e73\u8861\u3002",
    "Could not insert a new waypoint given the currently selected waypoint.\nPlease select a different waypoint to insert the new NAV waypoint.": "\u65e0\u6cd5\u6839\u636e\u5f53\u524d\u9009\u4e2d\u7684\u822a\u70b9\u63d2\u5165\u65b0\u822a\u70b9\u3002\n\u8bf7\u9009\u62e9\u53e6\u4e00\u4e2a\u822a\u70b9\u4ee5\u63d2\u5165\u65b0\u7684 NAV \u822a\u70b9\u3002",
    "Deleting the selected waypoint(s) will require degradation to a custom flight-plan. A custom flight-plan will no longer respect the TOTs of the package.<br><br><b>Are you sure you wish to continue?</b>": "\u5220\u9664\u9009\u4e2d\u822a\u70b9\u540e\uff0c\u5fc5\u987b\u5c06\u98de\u884c\u8ba1\u5212\u964d\u7ea7\u4e3a\u81ea\u5b9a\u4e49\u8ba1\u5212\u3002\u81ea\u5b9a\u4e49\u8ba1\u5212\u5c06\u4e0d\u518d\u9075\u5faa\u4efb\u52a1\u5305 TOT\u3002<br><br><b>\u786e\u5b9a\u8981\u7ee7\u7eed\u5417\uff1f</b>",
    "Changing the flight type will reset its flight plan. Do you want to continue?": "\u66f4\u6539\u4efb\u52a1\u7c7b\u578b\u5c06\u91cd\u7f6e\u98de\u884c\u8ba1\u5212\u3002\u662f\u5426\u7ee7\u7eed\uff1f",
    "Add": "\u6dfb\u52a0",
    "Create": "\u521b\u5efa",
    "Departing from": "\u51fa\u53d1\u5730\u70b9",
    "At ": "\u65f6\u95f4 ",
    "Sets the package TOT to the earliest time that all flights can arrive at the target.": "\u5c06\u4efb\u52a1\u5305 TOT \u8bbe\u7f6e\u4e3a\u6240\u6709\u98de\u884c\u4efb\u52a1\u80fd\u591f\u62b5\u8fbe\u76ee\u6807\u7684\u6700\u65e9\u65f6\u95f4\u3002",
    "Custom Name:": "\u81ea\u5b9a\u4e49\u540d\u79f0\uff1a",
    "Callsign:": "\u547c\u53f7\uff1a",
    "Assign Callsign": "\u5206\u914d\u547c\u53f7",
    "Assign TACAN": "\u5206\u914d TACAN",
    "TACAN:": "TACAN\uff1a",
    "Assign frequency": "\u5206\u914d\u9891\u7387",
    "FREQ (MHz):": "\u9891\u7387\uff08MHz\uff09\uff1a",
    "Assigned TGP laser code:": "\u5df2\u5206\u914d\u7684 TGP \u6fc0\u5149\u7801\uff1a",
    "Release": "\u91ca\u653e",
    "Assign": "\u5206\u914d",
    "Not assigned": "\u672a\u5206\u914d",
    "From": "\u6765\u81ea",
    "from": "\u6765\u81ea",
    "to": "\u81f3",
    "at": "\u4e8e",
    "Player Slots": "\u73a9\u5bb6\u69fd\u4f4d",
    "Missing pilots": "\u7f3a\u5c11\u98de\u884c\u5458",
    "TOT at": "TOT \u4e8e",
    "Menu": "\u83dc\u5355",
    "COMMs": "\u901a\u4fe1",
    "FREQ": "\u9891\u7387",
    "Callsign": "\u547c\u53f7",
    "Set FREQ": "\u8bbe\u7f6e\u9891\u7387",
    "Reset FREQ": "\u91cd\u7f6e\u9891\u7387",
    "Set Callsign": "\u8bbe\u7f6e\u547c\u53f7",
    "Reset Callsign": "\u91cd\u7f6e\u547c\u53f7",
    "Set ICLS": "\u8bbe\u7f6e ICLS",
    "Reset ICLS": "\u91cd\u7f6e ICLS",
    "Set LINK4": "\u8bbe\u7f6e LINK4",
    "Reset LINK4": "\u91cd\u7f6e LINK4",
    "Set TACAN": "\u8bbe\u7f6e TACAN",
    "Reset TACAN": "\u91cd\u7f6e TACAN",
    "Double booked frequency, verify that this was your intention.": "\u9891\u7387\u91cd\u590d\u5360\u7528\uff0c\u8bf7\u786e\u8ba4\u8fd9\u662f\u4f60\u7684\u610f\u56fe\u3002",
    "Double booked ICLS channel, verify that this was your intention.": "ICLS \u9891\u9053\u91cd\u590d\u5360\u7528\uff0c\u8bf7\u786e\u8ba4\u8fd9\u662f\u4f60\u7684\u610f\u56fe\u3002",
    "Double booked TACAN channel, verify that this was your intention.": "TACAN \u9891\u9053\u91cd\u590d\u5360\u7528\uff0c\u8bf7\u786e\u8ba4\u8fd9\u662f\u4f60\u7684\u610f\u56fe\u3002",
    "GUARD Freq. was assigned, verify that this was your intention.": "GUARD \u9891\u7387\u5df2\u88ab\u5206\u914d\uff0c\u8bf7\u786e\u8ba4\u8fd9\u662f\u4f60\u7684\u610f\u56fe\u3002",
    "Configure weapon settings": "\u914d\u7f6e\u6b66\u5668\u8bbe\u7f6e",
    "AI does not use laser codes": "AI \u4e0d\u4f7f\u7528\u6fc0\u5149\u7801",
    "Default (1688)": "\u9ed8\u8ba4\uff081688\uff09",
    "Use own code": "\u4f7f\u7528\u81ea\u8eab\u4ee3\u7801",
    "Use livery-set from squadron's yaml": "\u4f7f\u7528\u4e2d\u961f YAML \u4e2d\u7684\u6d82\u88c5\u96c6",
    "Use livery overrides": "\u4f7f\u7528\u6d82\u88c5\u8986\u76d6",
    "No available liveries (using DCS default)": "\u6ca1\u6709\u53ef\u7528\u6d82\u88c5\uff08\u4f7f\u7528 DCS \u9ed8\u8ba4\u6d82\u88c5\uff09",
    "No divert airfield": "\u4e0d\u8bbe\u7f6e\u5907\u964d\u573a",
    "Checked if this pilot is a player.": "\u52fe\u9009\u8868\u793a\u8be5\u98de\u884c\u5458\u4e3a\u73a9\u5bb6\u3002",
    "Payload file for ": "\u8f7d\u8377\u6587\u4ef6 ",
    " was backed up successfully.": " \u5df2\u6210\u529f\u5907\u4efd\u3002",
    "Payload for ": "\u8f7d\u8377 ",
    " was successfully saved.": " \u5df2\u6210\u529f\u4fdd\u5b58\u3002",
    "Location: ": "\u4f4d\u7f6e\uff1a",
    "Can't clone flight!": "\u65e0\u6cd5\u514b\u9686\u98de\u884c\u4efb\u52a1\uff01",
    "Insufficient aircraft to clone flight:": "\u6ca1\u6709\u8db3\u591f\u7684\u98de\u673a\u6765\u514b\u9686\u98de\u884c\u4efb\u52a1\uff1a",
    "Can't clone package!": "\u65e0\u6cd5\u514b\u9686\u4efb\u52a1\u5305\uff01",
    "Insufficient aircraft to clone package:": "\u6ca1\u6709\u8db3\u591f\u7684\u98de\u673a\u6765\u514b\u9686\u4efb\u52a1\u5305\uff1a",
    "To add flights to a package, double-click the package or use Edit.": "\u8981\u5411\u4efb\u52a1\u5305\u6dfb\u52a0\u98de\u884c\u4efb\u52a1\uff0c\u8bf7\u53cc\u51fb\u4efb\u52a1\u5305\u6216\u70b9\u51fb\u201c\u7f16\u8f91\u201d\u3002",
    "To add packages to the ATO, use the Add Package action.": "\u8981\u5411 ATO \u6dfb\u52a0\u4efb\u52a1\u5305\uff0c\u8bf7\u4f7f\u7528\u201c\u6dfb\u52a0\u4efb\u52a1\u5305\u201d\u64cd\u4f5c\u3002",
    "Show/Plan OPFOR's ATO: ": "\u663e\u793a/\u89c4\u5212\u654c\u65b9 ATO\uff1a",
    "ATO": "\u7a7a\u4e2d\u4efb\u52a1\u6307\u4ee4",
    "Completed": "\u5df2\u5b8c\u6210",
    "KIA": "\u9635\u4ea1",
    "Kia": "\u9635\u4ea1",
    "Starting Up": "\u542f\u52a8\u4e2d",
    "Taking Off": "\u8d77\u98de\u4e2d",
    "Taxiing": "\u6ed1\u884c\u4e2d",
    "AI does not use laser codes": "AI \u4e0d\u4f7f\u7528\u6fc0\u5149\u7801",
    "Use custom loadout": "\u4f7f\u7528\u81ea\u5b9a\u4e49\u8f7d\u8377",
    "Save": "\u4fdd\u5b58",
}


# Remaining application UI strings.  These are presentation-only labels and
# messages; aircraft, unit, airfield, target, pilot, and user-entered names are
# deliberately not included here.
_UI_TRANSLATIONS = {
    # Main menu and common dialogs.
    "&New Game": "&\u65b0\u5efa\u6218\u5f79",
    "&Open": "&\u6253\u5f00",
    "&Save": "&\u4fdd\u5b58",
    "Save &As": "\u53e6\u5b58\u4e3a",
    "&About DCS Retribution": "&\u5173\u4e8e DCS Retribution",
    "&Preferences": "&\u504f\u597d\u8bbe\u7f6e",
    "&Discord Server": "&Discord \u670d\u52a1\u5668",
    "&Github Repo": "&GitHub \u4ed3\u5e93",
    "&Ukraine": "&\u4e4c\u514b\u5170",
    "&DCS: Pretense": "&DCS\uff1aPretense",
    "&Generate a Pretense Campaign from the running campaign": "&\u4ece\u5f53\u524d\u6218\u5f79\u751f\u6210 Pretense \u6218\u5f79",
    "Show &logs": "\u663e\u793a\u65e5\u5fd7",
    "Import Layouts": "\u5bfc\u5165\u5e03\u5c40",
    "About DCS Retribution": "\u5173\u4e8e DCS Retribution",
    "Load Settings": "\u52a0\u8f7d\u8bbe\u7f6e",
    "Save Settings": "\u4fdd\u5b58\u8bbe\u7f6e",
    "Money Cheat": "\u91d1\u94b1\u4f5c\u5f0a",
    "Cheat ": "\u4f5c\u5f0a ",
    "AUTO": "\u81ea\u52a8",
    "Select aircraft type first": "\u8bf7\u5148\u9009\u62e9\u98de\u673a\u7c7b\u578b",
    "Time & Weather Conditions": "\u65f6\u95f4\u4e0e\u5929\u6c14\u6761\u4ef6",
    "REJECT": "\u62d2\u7edd",
    "ACCEPT": "\u63a5\u53d7",
    "Assign ICLS": "\u5206\u914d ICLS",
    "ICLS:": "ICLS\uff1a",

    # Time and weather.
    "Cloud Base: ": "\u4e91\u5e95\u9ad8\u5ea6\uff1a",
    "Density : ": "\u4e91\u91cf\uff1a",
    "Thickness : ": "\u4e91\u5c42\u539a\u5ea6\uff1a",
    "Precipitation : ": "\u964d\u6c34\uff1a",
    "Time & Date:": "\u65f6\u95f4\u4e0e\u65e5\u671f\uff1a",
    "WARNING: CHANGING TIME/DATE WILL RE-INITIALIZE THE TURN": "\u8b66\u544a\uff1a\u4fee\u6539\u65f6\u95f4/\u65e5\u671f\u5c06\u91cd\u65b0\u521d\u59cb\u5316\u56de\u5408",
    "Weather:": "\u5929\u6c14\uff1a",
    "Clouds:": "\u4e91\u5c42\uff1a",
    "Type": "\u7c7b\u578b",
    "Preset": "\u9884\u8bbe",
    "Custom": "\u81ea\u5b9a\u4e49",
    "Turn": "\u56de\u5408",
    "At GL": "\u5730\u9762\u9ad8\u5ea6",
    "At FL08": "FL08\u9ad8\u5ea6",
    "At FL26": "FL26\u9ad8\u5ea6",
    "No fog": "\u65e0\u96fe",
    "Rain": "\u964d\u96e8",
    "No rain": "\u65e0\u964d\u96e8",
    "Clear": "\u6674\u6717",
    "Partly Cloudy": "\u5c11\u4e91",
    "Mostly Cloudy": "\u591a\u4e91",
    "Totally Cloudy": "\u9634\u5929",
    "Thunderstorm": "\u96f7\u96e8",
    "Fog vis: ": "\u96fe\u80fd\u89c1\u5ea6\uff1a",

    # Air wing and squadrons.
    "Re-roll nickname": "\u91cd\u65b0\u968f\u673a\u751f\u6210\u6635\u79f0",
    "Remove Squadron": "\u79fb\u9664\u4e2d\u961f",
    "Replace with preset": "\u66ff\u6362\u4e3a\u9884\u8bbe\u4e2d\u961f",
    "Add Squadron": "\u6dfb\u52a0\u4e2d\u961f",
    "Air Wing Configuration": "\u7a7a\u519b\u8054\u961f\u914d\u7f6e",
    "Save Config": "\u4fdd\u5b58\u914d\u7f6e",
    "Load Config": "\u52a0\u8f7d\u914d\u7f6e",
    "Accept Changes": "\u63a5\u53d7\u66f4\u6539",
    "Reset Changes": "\u91cd\u7f6e\u66f4\u6539",
    "Add new Squadron": "\u6dfb\u52a0\u65b0\u4e2d\u961f",
    "Choose preset squadron": "\u9009\u62e9\u9884\u8bbe\u4e2d\u961f",
    "Mission Type": "\u4efb\u52a1\u7c7b\u578b",
    "Auto-Assign": "\u81ea\u52a8\u5206\u914d",
    "Name:": "\u540d\u79f0\uff1a",
    "Nickname:": "\u6635\u79f0\uff1a",
    "Livery:": "\u6d82\u88c5\uff1a",
    "Max size:": "\u6700\u5927\u7f16\u7ec4\u89c4\u6a21\uff1a",
    "Primary task:": "\u4e3b\u8981\u4efb\u52a1\uff1a",
    "Base:": "\u57fa\u5730\uff1a",
    "Player slots not available for opfor": "\u654c\u65b9\u4e0d\u63d0\u4f9b\u73a9\u5bb6\u4f4d",
    "Player slots not available for non-flyable aircraft": "\u4e0d\u53ef\u98de\u673a\u4e0d\u63d0\u4f9b\u73a9\u5bb6\u4f4d",
    "None (Random)": "\u65e0\uff08\u968f\u673a\uff09",
    "Aircraft:": "\u98de\u673a\uff1a",
    "Preset:": "\u9884\u8bbe\uff1a",
    "Unallocated only": "\u4ec5\u663e\u793a\u672a\u5206\u914d",
    "Show enemy info": "\u663e\u793a\u654c\u65b9\u4fe1\u606f",
    "Open Air Wing Config Dialog": "\u6253\u5f00\u7a7a\u519b\u8054\u961f\u914d\u7f6e",
    "Squadrons OWNFOR": "\u6211\u65b9\u4e2d\u961f",
    "Squadrons OPFOR": "\u654c\u65b9\u4e2d\u961f",
    "Faction OWNFOR": "\u6211\u65b9\u52bf\u529b",
    "Faction OPFOR": "\u654c\u65b9\u52bf\u529b",
    "Inventory": "\u5e93\u5b58",
    "Cheats": "\u4f5c\u5f0a\u9009\u9879",
    "Air Wing": "\u7a7a\u519b\u8054\u961f",

    # Airfield, ground forces, and transfers.
    "Planned Flights": "\u5df2\u89c4\u5212\u98de\u884c\u4efb\u52a1",
    "Purchasing aircraft at this airbase requires squadrons to be present. To transfer additional squadrons to this airbase, open<br />the air wing menu, double click the squadron to transfer, then select the transfer destination.": "\u5728\u6b64\u673a\u573a\u8d2d\u4e70\u98de\u673a\u9700\u8981\u5148\u914d\u7f6e\u4e2d\u961f\u3002\u8981\u5411\u6b64\u673a\u573a\u8c03\u5165\u5176\u4ed6\u4e2d\u961f\uff0c\u8bf7\u6253\u5f00\u7a7a\u519b\u8054\u961f\u83dc\u5355\uff0c\u53cc\u51fb\u8981\u8c03\u52a8\u7684\u4e2d\u961f\uff0c\u7136\u540e\u9009\u62e9\u8c03\u52a8\u76ee\u7684\u5730\u3002",
    "Attack": "\u653b\u51fb",
    "Attack airfield": "\u653b\u51fb\u673a\u573a",
    "Transfer Units": "\u8c03\u52a8\u5355\u4f4d",
    "CHEAT: Advance": "\u4f5c\u5f0a\uff1a\u524d\u8fdb",
    "CHEAT: Retreat": "\u4f5c\u5f0a\uff1a\u64a4\u9000",
    "CHEAT: Repair runway": "\u4f5c\u5f0a\uff1a\u4fee\u590d\u8dd1\u9053",
    "CHEAT: Destroy runway": "\u4f5c\u5f0a\uff1a\u6467\u6bc1\u8dd1\u9053",
    "Repairing...": "\u4fee\u590d\u4e2d\u2026",
    "Repair $M": "\u4fee\u590d $M",
    "Cannot afford repair $M": "\u65e0\u6cd5\u652f\u4ed8\u7ef4\u4fee\u8d39\u7528 $M",
    "Departing Convoys": "\u51fa\u53d1\u4e2d\u7684\u8f66\u961f",
    "Ground Forces HQ": "\u5730\u9762\u90e8\u961f\u53f8\u4ee4\u90e8",
    "Airfield Command": "\u673a\u573a\u6307\u6325",
    "Heliport": "\u76f4\u5347\u673a\u573a",
    "Create Transfer Order": "\u521b\u5efa\u8c03\u52a8\u8ba2\u5355",
    "Destination:": "\u76ee\u7684\u5730\uff1a",
    "Requested transport type:": "\u8bf7\u6c42\u7684\u8fd0\u8f93\u7c7b\u578b\uff1a",
    "Auto": "\u81ea\u52a8",
    "auto": "\u81ea\u52a8",
    "Airlift": "\u7a7a\u8fd0",
    "airlift": "\u7a7a\u8fd0",
    "Cancel Transfer": "\u53d6\u6d88\u8c03\u52a8",
    "Total parking slots available: ": "\u53ef\u7528\u505c\u673a\u4f4d\u603b\u6570\uff1a",
    "Parking slots required: ": "\u6240\u9700\u505c\u673a\u4f4d\u6570\uff1a",
    "Number of parking slots for ": "\u9002\u5408 ",
    " that fit: ": " \u6240\u9700\u505c\u673a\u4f4d\u6570\uff1a",
    "New unit transfer from ": "\u65b0\u5efa\u5355\u4f4d\u8c03\u52a8\uff0c\u51fa\u53d1\u5730\uff1a",
    "Location - ": "\u4f4d\u7f6e\uff1a",

    # Ground objects and finances.
    "Finances": "\u8d22\u52a1",
    "Not enough money to buy this group": "\u8d2d\u4e70\u8be5\u7f16\u961f\u7684\u8d44\u91d1\u4e0d\u8db3",
    "Armed Forces Group:": "\u6b66\u88c5\u90e8\u961f\u7f16\u961f\uff1a",
    "Layout:": "\u5e03\u5c40\uff1a",
    "Units :": "\u5355\u4f4d\uff1a",
    "Buildings :": "\u5efa\u7b51\uff1a",
    "Orientation :": "\u671d\u5411\uff1a",
    "Finances: ": "\u8d22\u52a1\uff1a",
    "Buy/Replace": "\u8d2d\u4e70/\u66ff\u6362",
    "Heading:": "\u822a\u5411\uff1a",
    "Head to conflict": "\u524d\u5f80\u51b2\u7a81\u533a",
    "Hidden on MFD:": "\u5728 MFD \u4e0a\u9690\u85cf\uff1a",
    "Repair [M]": "\u4fee\u590d [M]",
    "Available: ": "\u53ef\u7528\uff1a",
    "Receiving: ": "\u6536\u5230\uff1a",
    "Disband (+$": "\u89e3\u6563\uff08+$",
    "Buy the group for $": "\u8d2d\u4e70\u8be5\u7f16\u961f\u9700\u8981 $",

    # Intelligence, logs, notes, statistics, and mission results.
    "Economy": "\u7ecf\u6d4e",
    "Air forces": "\u7a7a\u519b\u90e8\u961f",
    "Ground forces": "\u5730\u9762\u90e8\u961f",
    "Intelligence": "\u60c5\u62a5",
    "Enemy Info": "\u654c\u65b9\u4fe1\u606f",
    "Logs": "\u65e5\u5fd7",
    "CLEAR": "\u6e05\u7a7a",
    "SAVE": "\u4fdd\u5b58",
    "SAVED": "\u5df2\u4fdd\u5b58",
    "Saved notes are available as a page in your kneeboard.": "\u5df2\u4fdd\u5b58\u7684\u7b14\u8bb0\u53ef\u5728\u98de\u884c\u624b\u518c\u4e2d\u67e5\u770b\u3002",
    "Debriefing": "\u6218\u540e\u8bb2\u8bc4",
    "Casualty report": "\u635f\u5931\u62a5\u544a",
    "Okay": "\u786e\u5b9a",
    "Waiting for mission completion.": "\u7b49\u5f85\u4efb\u52a1\u5b8c\u6210",
    "Actions :": "\u64cd\u4f5c\uff1a",
    "Manually Submit [Advanced users]": "\u624b\u52a8\u63d0\u4ea4\uff3b\u9ad8\u7ea7\u7528\u6237\uff3d",
    "Abort mission": "\u4e2d\u6b62\u4efb\u52a1",
    "Accept results": "\u63a5\u53d7\u7ed3\u679c",
    "Mission status": "\u4efb\u52a1\u72b6\u6001",
    "Mission is being played": "\u4efb\u52a1\u6b63\u5728\u8fdb\u884c",
    "Mission is over": "\u4efb\u52a1\u5df2\u7ed3\u675f",
    "Aircraft forces over time": "\u7a7a\u519b\u529b\u91cf\u968f\u65f6\u95f4\u53d8\u5316",
    "Combat vehicles over time": "\u6218\u6597\u8f66\u8f86\u968f\u65f6\u95f4\u53d8\u5316",
    "Armor": "\u88c5\u7532\u90e8\u961f",
    "Ground Objects destroyed": "\u88ab\u6467\u6bc1\u7684\u5730\u9762\u76ee\u6807",
    "Scenery Objects destroyed": "\u88ab\u6467\u6bc1\u7684\u5730\u666f\u7269\u4f53",
    "Base capture events": "\u57fa\u5730\u5360\u9886\u4e8b\u4ef6",
    "Aircraft destroyed": "\u88ab\u6467\u6bc1\u7684\u98de\u673a",
    "Front line units destroyed": "\u88ab\u6467\u6bc1\u7684\u524d\u7ebf\u5355\u4f4d",
    "Convoy units destroyed": "\u88ab\u6467\u6bc1\u7684\u8f66\u961f\u5355\u4f4d",
    "Shipping cargo destroyed": "\u88ab\u6467\u6bc1\u7684\u6d77\u8fd0\u8d27\u7269",
    "Airlift cargo destroyed": "\u88ab\u6467\u6bc1\u7684\u7a7a\u8fd0\u8d27\u7269",
    "New name: ": "\u65b0\u540d\u79f0\uff1a",
    "Convert to AI": "\u8f6c\u4e3a AI",
    "Convert to player": "\u8f6c\u4e3a\u73a9\u5bb6",

    # Runtime mission-launch prompts.
    "Continue without player pilots?": "\u6ca1\u6709\u73a9\u5bb6\u98de\u884c\u5458\u4ecd\u7136\u7ee7\u7eed\uff1f",
    "No player pilots have been assigned to flights.": "\u98de\u884c\u4efb\u52a1\u5c1a\u672a\u5206\u914d\u73a9\u5bb6\u98de\u884c\u5458\u3002",
    "Continuing will allow the AI to perform the mission, but players will be unable to participate.": "\u7ee7\u7eed\u540e\u5c06\u7531 AI \u6267\u884c\u4efb\u52a1\uff0c\u4f46\u73a9\u5bb6\u5c06\u65e0\u6cd5\u53c2\u4e0e\u3002",
    "To assign player pilots to a flight, select a package from the Packages panel on the left of the main window, and then a flight from the Flights panel below the Packages panel.": "\u8981\u4e3a\u98de\u884c\u4efb\u52a1\u5206\u914d\u73a9\u5bb6\u98de\u884c\u5458\uff0c\u8bf7\u5148\u5728\u4e3b\u7a97\u53e3\u5de6\u4fa7\u7684\u4efb\u52a1\u5305\u9762\u677f\u4e2d\u9009\u62e9\u4efb\u52a1\u5305\uff0c\u518d\u5728\u4e0b\u65b9\u7684\u98de\u884c\u4efb\u52a1\u9762\u677f\u4e2d\u9009\u62e9\u98de\u884c\u4efb\u52a1\u3002",
    "The edit button below the Flights panel will allow you to assign specific pilots to the flight.": "\u70b9\u51fb\u98de\u884c\u4efb\u52a1\u9762\u677f\u4e0b\u65b9\u7684\u7f16\u8f91\u6309\u94ae\u5373\u53ef\u4e3a\u8be5\u98de\u884c\u4efb\u52a1\u5206\u914d\u6307\u5b9a\u98de\u884c\u5458\u3002",
    "If you have no player pilots available, the checkbox next to the name will convert them to a player.": "\u5982\u679c\u6ca1\u6709\u53ef\u7528\u7684\u73a9\u5bb6\u98de\u884c\u5458\uff0c\u53ef\u52fe\u9009\u540d\u79f0\u65c1\u8fb9\u7684\u590d\u9009\u6846\u5c06\u5176\u8f6c\u4e3a\u73a9\u5bb6\u3002",
    "Click 'Yes' to continue with an AI only mission": "\u70b9\u51fb\u201c\u662f\u201d\u4ee5\u7ee7\u7eed\u6267\u884c\u4ec5\u6709 AI \u7684\u4efb\u52a1",
    "Click 'No' if you'd like to make more changes.": "\u5982\u9700\u8fdb\u4e00\u6b65\u4fee\u6539\uff0c\u8bf7\u70b9\u51fb\u201c\u5426\u201d\u3002",
    "Continue with past start times?": "\u4ecd\u7136\u4f7f\u7528\u5df2\u8fc7\u7684\u8d77\u98de\u65f6\u95f4\uff1f",
    "Some flights in the following packages have start times set earlier than mission start time:": "\u4ee5\u4e0b\u4efb\u52a1\u5305\u4e2d\u7684\u90e8\u5206\u98de\u884c\u4efb\u52a1\u8d77\u98de\u65f6\u95f4\u65e9\u4e8e\u4efb\u52a1\u5f00\u59cb\u65f6\u95f4\uff1a",
    "Flight start times are estimated based on the package TOT, so it is possible that not all flights will be able to reach the target area at their assigned times.": "\u98de\u884c\u4efb\u52a1\u7684\u8d77\u98de\u65f6\u95f4\u662f\u6839\u636e\u4efb\u52a1\u5305 TOT \u4f30\u7b97\u7684\uff0c\u56e0\u6b64\u53ef\u80fd\u4f1a\u6709\u98de\u884c\u4efb\u52a1\u65e0\u6cd5\u5728\u6307\u5b9a\u65f6\u95f4\u62b5\u8fbe\u76ee\u6807\u533a\u57df\u3002",
    "You can either continue with the mission as planned, with the misplanned flights potentially flying too fast and/or missing their rendezvous; automatically fix negative TOTs; or cancel mission start and fix the packages manually.": "\u4f60\u53ef\u4ee5\u6309\u8ba1\u5212\u7ee7\u7eed\u4efb\u52a1\uff0c\u4f46\u8d77\u98de\u8ba1\u5212\u6709\u8bef\u7684\u98de\u884c\u4efb\u52a1\u53ef\u80fd\u4f1a\u98de\u5f97\u8fc7\u5feb\u6216\u9519\u8fc7\u4f1a\u5408\uff1b\u4e5f\u53ef\u4ee5\u81ea\u52a8\u4fee\u590d\u8d1f TOT\uff0c\u6216\u53d6\u6d88\u4efb\u52a1\u5f00\u59cb\u5e76\u624b\u52a8\u4fee\u590d\u4efb\u52a1\u5305\u3002",
    "Fix TOTs automatically": "\u81ea\u52a8\u4fee\u590d TOT",
    "Continue without fixing": "\u4e0d\u4fee\u590d\u5e76\u7ee7\u7eed",
    "Flights are missing pilots": "\u98de\u884c\u4efb\u52a1\u7f3a\u5c11\u98de\u884c\u5458",
    "The following flights are missing one or more pilots:": "\u4ee5\u4e0b\u98de\u884c\u4efb\u52a1\u7f3a\u5c11\u4e00\u540d\u6216\u591a\u540d\u98de\u884c\u5458\uff1a",
    "You must either assign pilots to those flights or cancel those missions.": "\u5fc5\u987b\u4e3a\u8fd9\u4e9b\u98de\u884c\u4efb\u52a1\u5206\u914d\u98de\u884c\u5458\uff0c\u6216\u53d6\u6d88\u8fd9\u4e9b\u4efb\u52a1\u3002",
    "No flights planned": "\u672a\u89c4\u5212\u98de\u884c\u4efb\u52a1",
    "No flights are planned and fast forward to first contact is enabled. You must either plan flights or disable fast forward.": "\u5f53\u524d\u672a\u89c4\u5212\u98de\u884c\u4efb\u52a1\uff0c\u4f46\u5df2\u542f\u7528\u5feb\u8fdb\u81f3\u9996\u6b21\u63a5\u89e6\u3002\u8bf7\u89c4\u5212\u98de\u884c\u4efb\u52a1\u6216\u7981\u7528\u5feb\u8fdb\u3002",

    # New campaign wizard.
    "Has JTAC": "\u6709 JTAC",
    "Faction selection": "\u9635\u8425\u9009\u62e9",
    "Factions": "\u9635\u8423",
    "Player Faction :": "\u73a9\u5bb6\u9635\u8423\uff1a",
    "Enemy Faction :": "\u654c\u65b9\u9635\u8423\uff1a",
    "Save as new faction": "\u53e6\u5b58\u4e3a\u65b0\u9635\u8423",
    "Save new faction": "\u4fdd\u5b58\u65b0\u9635\u8423",
    "Author(s):": "\u4f5c\u8005\uff1a",
    "Default factions:": "\u9ed8\u8ba4\u9635\u8425\uff1a",
    "Requirements:": "\u9700\u6c42\uff1a",
    "Performance impact :": "\u6027\u80fd\u5f71\u54cd\uff1a",
    "This campaign was created for an unknown version": "\u6b64\u6218\u5f79\u521b\u5efa\u4e8e\u672a\u77e5\u7248\u672c",
    "This campaign was created for an older version": "\u6b64\u6218\u5f79\u521b\u5efa\u4e8e\u8f83\u65e9\u7248\u672c",
    "This campaign was created for a newer version": "\u6b64\u6218\u5f79\u521b\u5efa\u4e8e\u8f83\u65b0\u7248\u672c",
    "of DCS Retribution.": "\u7684 DCS Retribution \u7248\u672c\u3002",
    "You can still attempt to play this campaign but there may be game breaking": "\u4f60\u4ecd\u7136\u53ef\u4ee5\u5c1d\u8bd5\u6e38\u73a9\u6b64\u6218\u5f79\uff0c\u4f46\u53ef\u80fd\u5b58\u5728\u5bfc\u81f4\u6e38\u620f\u65e0\u6cd5\u6b63\u5e38\u8fd0\u884c\u7684",
    "bugs.": "\u9519\u8bef\u3002",
    "This campaign is up to date.": "\u6b64\u6218\u5f79\u5df2\u662f\u6700\u65b0\u7248\u672c\u3002",
    "This scenario is rather performance friendly.": "\u6b64\u573a\u666f\u5bf9\u6027\u80fd\u5f88\u53cb\u597d\u3002",
    "This scenario requires a very good computer to run.": "\u8fd0\u884c\u6b64\u573a\u666f\u9700\u8981\u6027\u80fd\u5f88\u597d\u7684\u7535\u8111\u3002",
    "This scenario is not performance friendly. The usage of the culling settings is recommended for most users.": "\u6b64\u573a\u666f\u5bf9\u6027\u80fd\u4e0d\u592a\u53cb\u597d\u3002\u5efa\u8bae\u5927\u591a\u6570\u7528\u6237\u542f\u7528\u5355\u4f4d\u6e05\u9664\u8bbe\u7f6e\u3002",
    "This theater is huge, and will generate very complex DCS missions with hundreds of units, pushing the limits of DCS engine.": "\u6b64\u6218\u533a\u975e\u5e38\u5e9e\u5927\uff0c\u5c06\u751f\u6210\u5305\u542b\u6570\u767e\u4e2a\u5355\u4f4d\u7684\u590d\u6742 DCS \u4efb\u52a1\uff0c\u63a5\u8fd1 DCS \u5f15\u64ce\u7684\u6781\u9650\u3002",
    "An insanely powerful computer will be necessary to run it.": "\u8fd0\u884c\u5b83\u9700\u8981\u6027\u80fd\u6781\u5f3a\u7684\u7535\u8111\u3002",
    "Usage of culling settings will probably be mandatory for decent FPS.": "\u8981\u83b7\u5f97\u53ef\u63a5\u53d7\u7684 FPS\uff0c\u53ef\u80fd\u5fc5\u987b\u4f7f\u7528\u5355\u4f4d\u6e05\u9664\u8bbe\u7f6e\u3002",
    "Note:": "\u6ce8\u610f\uff1a",
    "Backstory:": "\u80cc\u666f\u6545\u4e8b\uff1a",
    "This campaign does not represent any historical time period or events.": "\u6b64\u6218\u5f79\u4e0d\u4ee3\u8868\u4efb\u4f55\u7279\u5b9a\u7684\u5386\u53f2\u65f6\u671f\u6216\u4e8b\u4ef6\u3002",
    "This campaign was designed for helicopters.": "\u6b64\u6218\u5f79\u4e3a\u76f4\u5347\u673a\u8bbe\u8ba1\u3002",
    "This scenario is designed to be performance and helicopter friendly.": "\u6b64\u573a\u666f\u65e8\u5728\u517c\u987e\u6027\u80fd\u548c\u76f4\u5347\u673a\u53cb\u597d\u6027\u3002",
    "This is a light scenario on the Normandy map.": "\u8fd9\u662f\u8bfa\u66fc\u5e95\u5730\u56fe\u4e0a\u7684\u8f7b\u91cf\u7ea7\u573a\u666f\u3002",
    "The objective of this campaign is the capture of ": "\u6b64\u6218\u5f79\u7684\u76ee\u6807\u662f\u593a\u53d6",
    "This campaign requires a carrier-capable (or LHA-capable) BLUFOR faction to be able to field aircraft.": "\u6b64\u6218\u5f79\u9700\u8981\u53ef\u4f7f\u7528\u822a\u6bcd\uff08\u6216 LHA\uff09\u7684 BLUFOR \u9635\u8425\u624d\u80fd\u90e8\u7f72\u98de\u673a\u3002",
    "The campaign is mainly designed for a group of players using weasel tactics, but can also be played by a single player after adjusting some settings.": "\u6b64\u6218\u5f79\u4e3b\u8981\u4e3a\u4f7f\u7528\u9f20\u7fa4\u6218\u672f\u7684\u591a\u4eba\u5c0f\u7ec4\u8bbe\u8ba1\uff0c\u8c03\u6574\u90e8\u5206\u8bbe\u7f6e\u540e\u4e5f\u53ef\u4ee5\u5355\u4eba\u6e38\u73a9\u3002",
    "The enemy has a significant number of ground and air assets, making this a challenging campaign, but also providing a lot of targets to strike.": "\u654c\u65b9\u62e5\u6709\u5927\u91cf\u5730\u9762\u548c\u7a7a\u4e2d\u8d44\u4ea7\uff0c\u4f7f\u8be5\u6218\u5f79\u5177\u6709\u6311\u6218\u6027\uff0c\u540c\u65f6\u4e5f\u63d0\u4f9b\u4e86\u5927\u91cf\u53ef\u653b\u51fb\u76ee\u6807\u3002",
    "Recommended settings for a group of players:": "\u591a\u4eba\u5c0f\u7ec4\u63a8\u8350\u8bbe\u7f6e\uff1a",
    "Recommended settings for single player SEAD/DEAD missions:": "\u5355\u4eba SEAD/DEAD \u4efb\u52a1\u63a8\u8350\u8bbe\u7f6e\uff1a",
    "Recommended settings for single player Strike missions (with AI SEAD mssions):": "\u5355\u4eba\u6253\u51fb\u4efb\u52a1\uff08\u914d\u5408 AI SEAD \u4efb\u52a1\uff09\u63a8\u8350\u8bbe\u7f6e\uff1a",
    "This scenario is pretty simple, and is ideal if you want to run a short campaign to try Retribution.": "\u6b64\u573a\u666f\u6bd4\u8f83\u7b80\u5355\uff0c\u5982\u679c\u4f60\u60f3\u901a\u8fc7\u77ed\u6218\u5f79\u8bd5\u7528 Retribution\uff0c\u5b83\u975e\u5e38\u5408\u9002\u3002",
    "If your PC is not powerful, this is also the less performance heavy scenario.": "\u5982\u679c\u4f60\u7684\u7535\u8111\u6027\u80fd\u4e0d\u9ad8\uff0c\u8fd9\u4e5f\u662f\u8d1f\u8f7d\u8f83\u4f4e\u7684\u573a\u666f\u3002",
    "Doctrine:": "\u4f5c\u6218\u6761\u4ee4\uff1a",
    "Generator settings": "\u751f\u6210\u5668\u8bbe\u7f6e",
    "Generator Settings": "\u751f\u6210\u5668\u8bbe\u7f6e",
    "Squadrons start at full capacity": "\u4e2d\u961f\u4ee5\u6ee1\u7f16\u5236\u5f00\u59cb",
    "No Aircraft Carriers": "\u65e0\u822a\u6bcd",
    "No LHA": "\u65e0 LHA",
    "No Player Navy": "\u65e0\u73a9\u5bb6\u6d77\u519b",
    "No Enemy Navy": "\u65e0\u654c\u65b9\u6d77\u519b",
    "Mod Settings": "\u6a21\u7ec4\u8bbe\u7f6e",
    "No campaign selected": "\u672a\u9009\u62e9\u6218\u5f79",
    "Advanced IADS is not supported by this campaign": "\u8be5\u6218\u5f79\u4e0d\u652f\u6301\u9ad8\u7ea7 IADS",
    "Enable Advanced IADS": "\u542f\u7528\u9ad8\u7ea7 IADS",
    "Choose the two opposing factions and select the player side.": "\u9009\u62e9\u4e24\u4e2a\u5bf9\u7acb\u9635\u8425\uff0c\u5e76\u9009\u62e9\u73a9\u5bb6\u65b9\u3002",
    "Description:": "\u63cf\u8ff0\uff1a",
    "Options affecting the generation of the game.": "\u5f71\u54cd\u6e38\u620f\u751f\u6210\u7684\u9009\u9879\u3002",
    "AWACS:": "AWACS\uff1a",
    "Tankers:": "\u52a0\u6cb9\u673a\uff1a",
    "Frontlines vehicles:": "\u524d\u7ebf\u8f66\u8f86\uff1a",
    "Artillery units:": "\u70ae\u5175\u5355\u4f4d\uff1a",
    "Logistics units:": "\u540e\u52e4\u5355\u4f4d\uff1a",
    "Infantry units:": "\u6b65\u5175\u5355\u4f4d\uff1a",
    "Preset groups:": "\u9884\u8bbe\u7f16\u7ec4\uff1a",
    "Air defenses:": "\u9632\u7a7a\u5355\u4f4d\uff1a",
    "Naval units:": "\u6d77\u519b\u5355\u4f4d\uff1a",
    "Missile units:": "\u5bfc\u5f39\u5355\u4f4d\uff1a",
    "How to create your own faction": "\u5982\u4f55\u521b\u5efa\u81ea\u5b9a\u4e49\u9635\u8425",
    "Use this opportunity to customize the squadrons available to your coalition. You can make changes at a later stage if the \"Enable Air Wing adjustments\" cheat option is enabled.": "\u4f60\u53ef\u4ee5\u5229\u7528\u8fd9\u4e2a\u673a\u4f1a\u81ea\u5b9a\u4e49\u8054\u76df\u53ef\u7528\u7684\u4e2d\u961f\u3002\u5982\u679c\u542f\u7528\u4e86\u201c\u542f\u7528\u7a7a\u519b\u8054\u961f\u8c03\u6574\u201d\u4f5c\u5f0a\u9009\u9879\uff0c\u4e4b\u540e\u8fd8\u53ef\u4ee5\u7ee7\u7eed\u4fee\u6539\u3002",
    "To accept your changes and continue, close this window.": "\u8981\u63a5\u53d7\u66f4\u6539\u5e76\u7ee7\u7eed\uff0c\u8bf7\u5173\u95ed\u6b64\u7a97\u53e3\u3002",
    "Campaign will start with all squadrons at full strength given enough room at the airfield in question.": "\u5982\u679c\u76f8\u5173\u673a\u573a\u6709\u8db3\u591f\u7a7a\u95f4\uff0c\u6218\u5f79\u5c06\u4ee5\u6240\u6709\u4e2d\u961f\u6ee1\u7f16\u5f00\u59cb\u3002",
    "Each squadron's capacity can be defined during Air Wing Configuration.": "\u6bcf\u4e2a\u4e2d\u961f\u7684\u5bb9\u91cf\u53ef\u5728\u7a7a\u519b\u8054\u961f\u914d\u7f6e\u4e2d\u5b9a\u4e49\u3002",
    "Select the mods you have installed. If your chosen factions support them, you'll be able to use these mods in your campaign.": "\u9009\u62e9\u5df2\u5b89\u88c5\u7684\u6a21\u7ec4\u3002\u5982\u679c\u6240\u9009\u9635\u8425\u652f\u6301\u8fd9\u4e9b\u6a21\u7ec4\uff0c\u4f60\u5c31\u53ef\u4ee5\u5728\u6218\u5f79\u4e2d\u4f7f\u7528\u5b83\u4eec\u3002",
    "Want more campaigns? You can": "\u60f3\u8981\u66f4\u591a\u6218\u5f79\uff1f\u4f60\u53ef\u4ee5",
    "offer to help": "\u63d0\u4f9b\u5e2e\u52a9",
    "play a community campaign": "\u6e38\u73a9\u793e\u533a\u6218\u5f79",
    "create your own": "\u521b\u5efa\u81ea\u5df1\u7684\u6218\u5f79",

    # Unit and squadron details.
    "Unit Info: ": "\u5355\u4f4d\u4fe1\u606f\uff1a",
    "Country of Origin:": "\u539f\u59cb\u56fd\u5bb6\uff1a",
    "Role:": "\u4f5c\u7528\uff1a",
    "Variant Introduction:": "\u578b\u53f7\u5f15\u5165\u65f6\u95f4\uff1a",
    "In-Game Tasks:": "\u6e38\u620f\u5185\u4efb\u52a1\uff1a",
    "Auto-assignable mission types": "\u53ef\u81ea\u52a8\u5206\u914d\u7684\u4efb\u52a1\u7c7b\u578b",
    "Primary task": "\u4e3b\u8981\u4efb\u52a1",
    "Livery": "\u6d82\u88c5",
    "Rename pilot": "\u91cd\u547d\u540d\u98de\u884c\u5458",
    "No pilot selected": "\u672a\u9009\u62e9\u98de\u884c\u5458",
    "Pilot is dead": "\u98de\u884c\u5458\u5df2\u9635\u4ea1",
    "Not flyable": "\u4e0d\u53ef\u98de\u884c",
}


# Settings are built from metadata in ``game.settings`` rather than from
# literal widget constructors.  Keep their Chinese labels in a separate map so
# only the settings presentation is translated; the underlying setting keys,
# enum values, and saved values remain unchanged.
_SETTINGS_TRANSLATIONS = {
    "Difficulty": "\u96be\u5ea6",
    "AI Difficulty": "AI \u96be\u5ea6",
    "Mission Difficulty": "\u4efb\u52a1\u96be\u5ea6",
    "Mission Restrictions": "\u4efb\u52a1\u9650\u5236",
    "Campaign Doctrine": "\u6218\u5f79\u4f5c\u6218\u6761\u4ee4",
    "General": "\u5e38\u89c4",
    "Doctrine distances": "\u4f5c\u6218\u6761\u4ee4\u8ddd\u79bb",
    "Campaign Management": "\u6218\u5f79\u7ba1\u7406",
    "Pilots and Squadrons": "\u98de\u884c\u5458\u4e0e\u4e2d\u961f",
    "HQ Automation": "\u6307\u6325\u90e8\u81ea\u52a8\u5316",
    "Flight Planner Automation": "\u98de\u884c\u8ba1\u5212\u81ea\u52a8\u5316",
    "Mission Generator": "\u4efb\u52a1\u751f\u6210\u5668",
    "Gameplay": "\u6e38\u620f\u6027",
    "Performance": "\u6027\u80fd",
    "Pretense": "Pretense",
    "Average": "\u4e00\u822c",
    "Good": "\u826f\u597d",
    "High": "\u9ad8",
    "Excellent": "\u6781\u4f73",
    "Generate night and day missions": "\u751f\u6210\u663c\u591c\u4efb\u52a1",
    "Only generate day missions": "\u4ec5\u751f\u6210\u767d\u5929\u4efb\u52a1",
    "Only generate night missions": "\u4ec5\u751f\u6210\u591c\u95f4\u4efb\u52a1",
    "Full": "\u5b8c\u6574",
    "Abbreviated": "\u7f29\u5199",
    "Dot Only": "\u4ec5\u70b9\u6807\u8bb0",
    "Neutral Dot": "\u4e2d\u7acb\u70b9\u6807\u8bb0",
    "Off": "\u5173\u95ed",
    "All": "\u5168\u90e8",
    "Fog of war": "\u6218\u4e89\u8ff7\u96fe",
    "Allies only": "\u4ec5\u76df\u53cb",
    "Own aircraft only": "\u4ec5\u5df1\u65b9\u98de\u673a",
    "Map only": "\u4ec5\u5730\u56fe",
    "Player preference": "\u73a9\u5bb6\u504f\u597d",
    "Enforced on": "\u5f3a\u5236\u5f00\u542f",
    "Enforced off": "\u5f3a\u5236\u5173\u95ed",
    "Disabled": "\u7981\u7528",
    "Never assign player pilots": "\u4ece\u4e0d\u5206\u914d\u73a9\u5bb6\u98de\u884c\u5458",
    "No preference": "\u65e0\u504f\u597d",
    "Prefer player pilots": "\u4f18\u5148\u5206\u914d\u73a9\u5bb6\u98de\u884c\u5458",
    "Never": "\u4ece\u4e0d",
    "At startup time": "\u5728\u542f\u52a8\u65f6",
    "At taxi time": "\u5728\u6ed1\u884c\u65f6",
    "At takeoff time": "\u5728\u8d77\u98de\u65f6",
    "Cold": "\u51b7\u542f\u52a8",
    "Warm": "\u70ed\u673a",
    "Runway": "\u8dd1\u9053",
    "In Flight": "\u7a7a\u4e2d",
    "Blue navmesh": "\u84dd\u65b9\u5bfc\u822a\u7f51\u683c",
    "Red navmesh": "\u7ea2\u65b9\u5bfc\u822a\u7f51\u683c",
    "Player coalition skill": "\u73a9\u5bb6\u9635\u8425\u6280\u80fd",
    "Enemy coalition skill": "\u654c\u65b9\u9635\u8425\u6280\u80fd",
    "Enemy AA and vehicles skill": "\u654c\u65b9\u9632\u7a7a\u4e0e\u8f66\u8f86\u6280\u80fd",
    "Player income multiplier": "\u73a9\u5bb6\u6536\u5165\u500d\u6570",
    "Enemy income multiplier": "\u654c\u65b9\u6536\u5165\u500d\u6570",
    "Player pilots cannot be killed": "\u73a9\u5bb6\u98de\u884c\u5458\u4e0d\u4f1a\u88ab\u51fb\u6740",
    "Manpads on frontlines": "\u524d\u7ebf\u914d\u7f6e\u4fbf\u643a\u5f0f\u9632\u7a7a\u5bfc\u5f39",
    "Night/day mission options": "\u663c\u591c\u4efb\u52a1\u9009\u9879",
    "In game labels": "\u6e38\u620f\u5185\u6807\u7b7e",
    "Map visibility options": "\u5730\u56fe\u53ef\u89c1\u6027\u9009\u9879",
    "Allow external views": "\u5141\u8bb8\u5916\u90e8\u89c6\u89d2",
    "Easy Communication": "\u7b80\u6613\u901a\u4fe1",
    "Battle damage assessment": "\u6218\u6597\u635f\u4f24\u8bc4\u4f30",
    "Desired BARCAP on-station time": "\u6240\u9700 BARCAP \u9a7b\u7559\u65f6\u95f4",
    "Desired AWACS on-station time": "\u6240\u9700 AWACS \u9a7b\u7559\u65f6\u95f4",
    "Desired tanker on-station time": "\u6240\u9700\u52a0\u6cb9\u673a\u9a7b\u7559\u65f6\u95f4",
    "Auto-planner plans refueling flights for Strike packages": "\u81ea\u52a8\u89c4\u5212\u5668\u4e3a\u6253\u51fb\u4efb\u52a1\u5305\u89c4\u5212\u52a0\u6cb9\u4efb\u52a1",
    "Auto-planner plans refueling flights for OCA packages": "\u81ea\u52a8\u89c4\u5212\u5668\u4e3a OCA \u4efb\u52a1\u5305\u89c4\u5212\u52a0\u6cb9\u4efb\u52a1",
    "Auto-planner plans refueling flights for DEAD packages": "\u81ea\u52a8\u89c4\u5212\u5668\u4e3a DEAD \u4efb\u52a1\u5305\u89c4\u5212\u52a0\u6cb9\u4efb\u52a1",
    "Number of aircraft per recovery tanker": "\u6bcf\u67b6\u56de\u6536\u52a0\u6cb9\u673a\u5bf9\u5e94\u7684\u98de\u673a\u6570",
    "Minimum number of aircraft (at vulnerable airfields) for auto-planner to plan OCA packages against": "\u81ea\u52a8\u89c4\u5212\u5668\u9488\u5bf9\u8106\u5f31\u673a\u573a\u89c4\u5212 OCA \u4efb\u52a1\u5305\u6240\u9700\u7684\u6700\u5c11\u98de\u673a\u6570",
    "OWNFOR auto-planner aggressiveness (%)": "OWNFOR \u81ea\u52a8\u89c4\u5212\u5668\u653b\u51fb\u6027\uff08%\uff09",
    "OPFOR auto-planner aggressiveness (%)": "OPFOR \u81ea\u52a8\u89c4\u5212\u5668\u653b\u51fb\u6027\uff08%\uff09",
    "Helicopter combat altitude (feet AGL)": "\u76f4\u5347\u673a\u6218\u6597\u9ad8\u5ea6\uff08\u82f1\u5c3a AGL\uff09",
    "Helicopter cruise altitude (feet AGL)": "\u76f4\u5347\u673a\u5de1\u822a\u9ad8\u5ea6\uff08\u82f1\u5c3a AGL\uff09",
    "Auto-swap ATFLIR to LITENING": "\u81ea\u52a8\u5c06 ATFLIR \u66ff\u6362\u4e3a LITENING",
    "Enable AI empty fuel tank jettison": "\u542f\u7528 AI \u629b\u5f03\u7a7a\u6cb9\u7bb1",
    "AI helicopters use vertical takeoff and landing": "AI \u76f4\u5347\u673a\u4f7f\u7528\u5782\u76f4\u8d77\u964d",
    "Maximum randomized altitude offset (x1000 ft) for airplanes.": "\u98de\u673a\u6700\u5927\u968f\u673a\u9ad8\u5ea6\u504f\u79fb\u91cf\uff08x1000 \u82f1\u5c3a\uff09",
    "Player startup time": "\u73a9\u5bb6\u542f\u52a8\u65f6\u95f4",
    "Airbase threat range (NM)": "\u673a\u573a\u5a01\u80c1\u8303\u56f4\uff08NM\uff09",
    "Maxiumum threat range (NM)": "\u6700\u5927\u5a01\u80c1\u8303\u56f4\uff08NM\uff09",
    "CAS engagement range (NM)": "CAS \u4ea4\u6218\u8303\u56f4\uff08NM\uff09",
    "Armed Recon engagement range (NM)": "\u6b66\u88c5\u4fa6\u5bdf\u4ea4\u6218\u8303\u56f4\uff08NM\uff09",
    "SEAD Sweep engagement range (NM)": "SEAD \u626b\u8361\u4ea4\u6218\u8303\u56f4\uff08NM\uff09",
    "SEAD Escort/Sweep threat buffer distance (NM)": "SEAD \u62a4\u822a/\u626b\u8361\u5a01\u80c1\u7f13\u51b2\u8ddd\u79bb\uff08NM\uff09",
    "TARCAP threat buffer distance (NM)": "TARCAP \u5a01\u80c1\u7f13\u51b2\u8ddd\u79bb\uff08NM\uff09",
    "AEW&C threat buffer distance (NM)": "AEW&C \u5a01\u80c1\u7f13\u51b2\u8ddd\u79bb\uff08NM\uff09",
    "Theater tanker threat buffer distance (NM)": "\u6218\u533a\u52a0\u6cb9\u673a\u5a01\u80c1\u7f13\u51b2\u8ddd\u79bb\uff08NM\uff09",
    "Auto-planner maximum mission range for airplanes (NM)": "\u81ea\u52a8\u89c4\u5212\u5668\u7684\u98de\u673a\u6700\u5927\u4efb\u52a1\u534a\u5f84\uff08NM\uff09",
    "Auto-planner maximum mission range for helicopters (NM)": "\u81ea\u52a8\u89c4\u5212\u5668\u7684\u76f4\u5347\u673a\u6700\u5927\u4efb\u52a1\u534a\u5f84\uff08NM\uff09",
    "Percentage of randomly selected aircraft types (only for generated squadrons)": "\u968f\u673a\u9009\u62e9\u98de\u673a\u7c7b\u578b\u7684\u767e\u5206\u6bd4\uff08\u4ec5\u9650\u751f\u6210\u7684\u4e2d\u961f\uff09",
    "Restrict weapons by date (WIP)": "\u6309\u65e5\u671f\u9650\u5236\u6b66\u5668\uff08\u5f00\u53d1\u4e2d\uff09",
    "Apply target-based weapon settings to player loadouts": "\u5c06\u57fa\u4e8e\u76ee\u6807\u7684\u6b66\u5668\u8bbe\u7f6e\u5e94\u7528\u4e8e\u73a9\u5bb6\u8f7d\u8377",
    "Prefer squadrons with matching primary task when planning missions": "\u89c4\u5212\u4efb\u52a1\u65f6\u4f18\u5148\u9009\u62e9\u4e3b\u8981\u4efb\u52a1\u5339\u914d\u7684\u4e2d\u961f",
    "Use Bandit's clouds": "\u4f7f\u7528 Bandit \u7684\u4e91\u5c42",
    "Allow AI pilot leveling": "\u5141\u8bb8 AI \u98de\u884c\u5458\u5347\u7ea7",
    "Enable per-squadron pilot limits": "\u542f\u7528\u6bcf\u4e2a\u4e2d\u961f\u7684\u98de\u884c\u5458\u4e0a\u9650",
    "Maximum number of pilots per squadron": "\u6bcf\u4e2a\u4e2d\u961f\u7684\u6700\u5927\u98de\u884c\u5458\u6570",
    "Squadron pilot replenishment rate": "\u4e2d\u961f\u98de\u884c\u5458\u8865\u5145\u901f\u7387",
    "Enable per-squadron aircraft limits": "\u542f\u7528\u6bcf\u4e2a\u4e2d\u961f\u7684\u98de\u673a\u4e0a\u9650",
    "Automate runway repairs": "\u81ea\u52a8\u4fee\u590d\u8dd1\u9053",
    "Automate front-line purchases": "\u81ea\u52a8\u8d2d\u4e70\u524d\u7ebf\u5355\u4f4d",
    "Automate aircraft purchases": "\u81ea\u52a8\u8d2d\u4e70\u98de\u673a",
    "Automatic package planning behavior": "\u81ea\u52a8\u89c4\u5212\u4efb\u52a1\u5305\u7684\u884c\u4e3a",
    "Automatic AWACS package planning": "\u81ea\u52a8\u89c4\u5212 AWACS \u4efb\u52a1\u5305",
    "Automatic Theater tanker package planning": "\u81ea\u52a8\u89c4\u5212\u6218\u533a\u52a0\u6cb9\u673a\u4efb\u52a1\u5305",
    "Automatically generated packages with players are scheduled ASAP": "\u5305\u542b\u73a9\u5bb6\u7684\u81ea\u52a8\u751f\u6210\u4efb\u52a1\u5305\u5c3d\u5feb\u5b89\u6392",
    "Automatically manage front line stances": "\u81ea\u52a8\u7ba1\u7406\u524d\u7ebf\u6001\u52bf",
    "AI ground unit procurement budget ratio (%) for OWNFOR": "OWNFOR AI \u5730\u9762\u5355\u4f4d\u91c7\u8d2d\u9884\u7b97\u6bd4\u4f8b\uff08%\uff09",
    "AI ground unit front-line reserves factor (%) for OWNFOR": "OWNFOR AI \u5730\u9762\u5355\u4f4d\u524d\u7ebf\u9884\u5907\u500d\u6570\uff08%\uff09",
    "AI ground unit reserves procurement target for OWNFOR": "OWNFOR AI \u5730\u9762\u5355\u4f4d\u9884\u5907\u961f\u91c7\u8d2d\u76ee\u6807",
    "AI ground unit procurement budget ratio (%) for OPFOR": "OPFOR AI \u5730\u9762\u5355\u4f4d\u91c7\u8d2d\u9884\u7b97\u6bd4\u4f8b\uff08%\uff09",
    "AI ground unit front-line reserves factor (%) for OPFOR": "OPFOR AI \u5730\u9762\u5355\u4f4d\u524d\u7ebf\u9884\u5907\u500d\u6570\uff08%\uff09",
    "AI ground unit reserves procurement target for OPFOR": "OPFOR AI \u5730\u9762\u5355\u4f4d\u9884\u5907\u961f\u91c7\u8d2d\u76ee\u6807",
    "2-ship weight factor (WF2)": "2 \u673a\u7f16\u961f\u6743\u91cd\u56e0\u5b50\uff08WF2\uff09",
    "3-ship weight factor (WF3)": "3 \u673a\u7f16\u961f\u6743\u91cd\u56e0\u5b50\uff08WF3\uff09",
    "4-ship weight factor (WF4)": "4 \u673a\u7f16\u961f\u6743\u91cd\u56e0\u5b50\uff08WF4\uff09",
    "Primary task distance weight (NM)": "\u4e3b\u8981\u4efb\u52a1\u8ddd\u79bb\u6743\u91cd\uff08NM\uff09",
    "Fast forward mission to first contact (WIP)": "\u5feb\u8fdb\u4efb\u52a1\u81f3\u9996\u6b21\u63a5\u89e6\uff08\u5f00\u53d1\u4e2d\uff09",
    "Player missions interrupt fast forward": "\u73a9\u5bb6\u4efb\u52a1\u4e2d\u65ad\u5feb\u8fdb",
    "Auto-resolve combat during fast-forward (WIP)": "\u5feb\u8fdb\u65f6\u81ea\u52a8\u89e3\u51b3\u6218\u6597\uff08\u5f00\u53d1\u4e2d\uff09",
    "Use supercarrier module": "\u4f7f\u7528\u8d85\u7ea7\u822a\u6bcd\u6a21\u5757",
    "Use supercarrier deck-crew": "\u4f7f\u7528\u8d85\u7ea7\u822a\u6bcd\u7532\u677f\u52e4\u52a1\u7ec4",
    "Put objective markers on the map": "\u5728\u5730\u56fe\u4e0a\u663e\u793a\u76ee\u6807\u6807\u8bb0",
    "Enable EPLRS": "\u542f\u7528 EPLRS",
    "Generate dark kneeboard": "\u751f\u6210\u6df1\u8272\u98de\u884c\u624b\u518c",
    "Player flights ignore TOT and spawn immediately": "\u73a9\u5bb6\u98de\u884c\u4efb\u52a1\u5ffd\u7565 TOT \u5e76\u7acb\u5373\u751f\u6210",
    "Convert untasked OPFOR aircraft into client slots": "\u5c06\u672a\u5206\u914d\u4efb\u52a1\u7684 OPFOR \u98de\u673a\u8f6c\u4e3a\u5ba2\u6237\u4f4d",
    "Default start type for AI aircraft": "AI \u98de\u673a\u7684\u9ed8\u8ba4\u8d77\u59cb\u65b9\u5f0f",
    "Default start type for Player flights": "\u73a9\u5bb6\u98de\u884c\u4efb\u52a1\u7684\u9ed8\u8ba4\u8d77\u59cb\u65b9\u5f0f",
    "Force air-starts for aircraft at Nevatim and Ramon Airbase inoperable parking slots": "\u5f3a\u5236 Nevatim \u548c Ramon \u673a\u573a\u65e0\u6cd5\u4f7f\u7528\u505c\u673a\u4f4d\u7684\u98de\u673a\u7a7a\u4e2d\u51fa\u53d1",
    "Switch altitude type of waypoints to AMSL above seas for helicopters": "\u5c06\u76f4\u5347\u673a\u5728\u6d77\u9762\u4e0a\u65b9\u7684\u822a\u70b9\u9ad8\u5ea6\u7c7b\u578b\u5207\u6362\u4e3a AMSL",
    "Limit AI radio callouts": "\u9650\u5236 AI \u65e0\u7ebf\u7535\u547c\u53eb",
    "Suppress AI radio callouts": "\u6291\u5236 AI \u65e0\u7ebf\u7535\u547c\u53eb",
    "Use AI combat landing waypoint task": "\u4f7f\u7528 AI \u6218\u6597\u964d\u843d\u822a\u70b9\u4efb\u52a1",
    "Desired mission duration": "\u6240\u9700\u4efb\u52a1\u6301\u7eed\u65f6\u95f4",
    "Maximum frontline width (km)": "\u6700\u5927\u524d\u7ebf\u5bbd\u5ea6\uff08km\uff09",
    "Number of game masters": "\u6e38\u620f\u4e3b\u7ba1\u6570\u91cf",
    "Number of tactical commands": "\u6218\u672f\u6307\u6325\u5458\u6570\u91cf",
    "Number of JTAC controllers": "JTAC \u63a7\u5236\u5458\u6570\u91cf",
    "Number of observers": "\u89c2\u5bdf\u5458\u6570\u91cf",
    "AI fixed-wing aircraft can use roadbases / bases with only ground spawns": "AI \u56fa\u5b9a\u7ffc\u98de\u673a\u53ef\u4f7f\u7528\u516c\u8def\u57fa\u5730/\u4ec5\u6709\u5730\u9762\u751f\u6210\u70b9\u7684\u57fa\u5730",
    "Generate SCENERY REMOVE OBJECTS ZONE triggers at roadbase first waypoints": "\u5728\u516c\u8def\u57fa\u5730\u7b2c\u4e00\u4e2a\u822a\u70b9\u751f\u6210 SCENERY REMOVE OBJECTS ZONE \u89e6\u53d1\u5668",
    "Spawn trucks at ground spawns in airbases instead of FARP statics": "\u5728\u673a\u573a\u5730\u9762\u751f\u6210\u70b9\u751f\u6210\u5361\u8f66\uff0c\u4ee3\u66ff FARP \u9759\u6001\u7269",
    "Spawn trucks at ground spawns in roadbases instead of FARP statics": "\u5728\u516c\u8def\u57fa\u5730\u5730\u9762\u751f\u6210\u70b9\u751f\u6210\u5361\u8f66\uff0c\u4ee3\u66ff FARP \u9759\u6001\u7269",
    "Spawn ground power trucks at ground starts in airbases": "\u5728\u673a\u573a\u5730\u9762\u8d77\u59cb\u70b9\u751f\u6210\u5730\u9762\u7535\u6e90\u8f66",
    "Spawn ground power trucks at ground starts in roadbases": "\u5728\u516c\u8def\u57fa\u5730\u5730\u9762\u8d77\u59cb\u70b9\u751f\u6210\u5730\u9762\u7535\u6e90\u8f66",
    "Remove ground spawn statics, including invisible FARPs, at airbases": "\u79fb\u9664\u673a\u573a\u5730\u9762\u751f\u6210\u70b9\u9759\u6001\u7269\uff0c\u5305\u62ec\u9690\u5f62 FARP",
    "AI flights have unlimited fuel": "AI \u98de\u884c\u4efb\u52a1\u62e5\u6709\u65e0\u9650\u71c3\u6cb9",
    "Dynamic slots": "\u52a8\u6001\u4f4d",
    "Allow dynamic slot hot start": "\u5141\u8bb8\u52a8\u6001\u4f4d\u70ed\u673a\u542f\u52a8",
    "Dynamic cargo": "\u52a8\u6001\u8d27\u7269",
    "Player flights can spawn on the sixpack": "\u73a9\u5bb6\u98de\u884c\u4efb\u52a1\u53ef\u5728 sixpack \u4e0a\u751f\u6210",
    "Use DCS' automatic fog setting": "\u4f7f\u7528 DCS \u7684\u81ea\u52a8\u96fe\u8bbe\u7f6e",
    "Smoke visual effect on the front line": "\u524d\u7ebf\u70df\u96fe\u89c6\u89c9\u6548\u679c",
    "Smoke generator spacing (higher means less smoke)": "\u70df\u96fe\u751f\u6210\u5668\u95f4\u8ddd\uff08\u8d8a\u5927\u70df\u96fe\u8d8a\u5c11\uff09",
    "SAM starts in red alert mode": "SAM \u4ee5\u7ea2\u8272\u8b66\u6212\u6a21\u5f0f\u542f\u52a8",
    "Artillery strikes": "\u70ae\u51fb",
    "Generate fire tasks for missile sites": "\u4e3a\u5bfc\u5f39\u9635\u5730\u751f\u6210\u5f00\u706b\u4efb\u52a1",
    "Moving ground units": "\u79fb\u52a8\u5730\u9762\u5355\u4f4d",
    "Convoys drive the full distance between control points": "\u8f66\u961f\u5728\u63a7\u5236\u70b9\u4e4b\u95f4\u884c\u9a76\u5168\u7a0b",
    "Disable convoys": "\u7981\u7528\u8f66\u961f",
    "Disable shipping-convoys": "\u7981\u7528\u6d77\u8fd0\u8239\u961f",
    "Front line troops prefer roads": "\u524d\u7ebf\u90e8\u961f\u4f18\u5148\u4f7f\u7528\u9053\u8def",
    "Maximum ground units deployed per frontline by faction": "\u5404\u9635\u8425\u6bcf\u6761\u524d\u7ebf\u90e8\u7f72\u7684\u6700\u5927\u5730\u9762\u5355\u4f4d\u6570",
    "Generate infantry squads alongside vehicles": "\u4e0e\u8f66\u8f86\u4e00\u540c\u751f\u6210\u6b65\u5175\u73ed",
    "Generate carcasses for units destroyed in previous turns": "\u4e3a\u4e4b\u524d\u56de\u5408\u88ab\u6467\u6bc1\u7684\u5355\u4f4d\u751f\u6210\u6b8b\u9ab8",
    "Disable untasked OWNFOR aircraft at airfields": "\u7981\u7528\u673a\u573a\u4e0a\u672a\u5206\u914d\u4efb\u52a1\u7684 OWNFOR \u98de\u673a",
    "Disable untasked OPFOR aircraft at airfields": "\u7981\u7528\u673a\u573a\u4e0a\u672a\u5206\u914d\u4efb\u52a1\u7684 OPFOR \u98de\u673a",
    "Culling of distant units enabled": "\u542f\u7528\u8fdc\u8ddd\u79bb\u5355\u4f4d\u6e05\u9664",
    "Culling distance (km)": "\u6e05\u9664\u8ddd\u79bb\uff08km\uff09",
    "Do not cull threatening IADS": "\u4e0d\u6e05\u9664\u5177\u6709\u5a01\u80c1\u7684 IADS",
    "Do not cull carrier's surroundings": "\u4e0d\u6e05\u9664\u822a\u6bcd\u5468\u8fb9\u73af\u5883",
    "De-spawn AI in the air upon RTB": "AI \u8fd4\u822a\uff08RTB\uff09\u65f6\u5728\u7a7a\u4e2d\u6d88\u5931",
    "Max distance from front (km)": "\u8ddd\u79bb\u524d\u7ebf\u7684\u6700\u5927\u8ddd\u79bb\uff08km\uff09",
    "Controllable carrier": "\u53ef\u63a7\u822a\u6bcd",
    "Carriers steam into wind": "\u822a\u6bcd\u987a\u98ce\u822a\u884c",
    "Navmesh to use for Pretense carrier zones": "Pretense \u822a\u6bcd\u533a\u57df\u4f7f\u7528\u7684\u5bfc\u822a\u7f51\u683c",
    "Extra friendly zone connections": "\u989d\u5916\u53cb\u65b9\u533a\u57df\u8fde\u63a5\u6570",
    "Number of cargo planes per side": "\u5404\u65b9\u8d27\u8fd0\u673a\u6570",
    "Number of AI SEAD flights per control point / zone": "\u6bcf\u4e2a\u63a7\u5236\u70b9/\u533a\u57df\u7684 AI SEAD \u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI CAS flights per control point / zone": "\u6bcf\u4e2a\u63a7\u5236\u70b9/\u533a\u57df\u7684 AI CAS \u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI BAI flights per control point / zone": "\u6bcf\u4e2a\u63a7\u5236\u70b9/\u533a\u57df\u7684 AI BAI \u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI Strike flights per control point / zone": "\u6bcf\u4e2a\u63a7\u5236\u70b9/\u533a\u57df\u7684 AI \u6253\u51fb\u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI BARCAP flights per control point / zone": "\u6bcf\u4e2a\u63a7\u5236\u70b9/\u533a\u57df\u7684 AI BARCAP \u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI aircraft per flight": "\u6bcf\u4e2a\u98de\u884c\u4efb\u52a1\u7684 AI \u98de\u673a\u6570",
    "Number of player flights per aircraft type at each base": "\u6bcf\u4e2a\u57fa\u5730\u6bcf\u79cd\u98de\u673a\u7c7b\u578b\u7684\u73a9\u5bb6\u98de\u884c\u4efb\u52a1\u6570",
    "Number of AI cargo planes per side": "\u5404\u65b9 AI \u8d27\u8fd0\u673a\u6570",
    "Aircraft are vulnerable, but the player's pilot will be returned to the squadron at the end of the mission": "\u98de\u673a\u4ecd\u7136\u4f1a\u53d7\u635f\uff0c\u4f46\u73a9\u5bb6\u7684\u98de\u884c\u5458\u4f1a\u5728\u4efb\u52a1\u7ed3\u675f\u65f6\u56de\u5230\u4e2d\u961f",
    "Implicitly determines the number of BARCAPs planned by taking the mission duration and dividing it by the desired on-station time.": "\u4efb\u52a1\u6301\u7eed\u65f6\u95f4\u9664\u4ee5\u6240\u9700\u9a7b\u7559\u65f6\u95f4\uff0c\u4ee5\u6b64\u9690\u5f0f\u51b3\u5b9a\u89c4\u5212\u7684 BARCAP \u6570\u91cf\u3002",
    "Implicitly determines the number of AWACS flights planned by taking the mission duration and dividing it by the desired on-station time.": "\u4efb\u52a1\u6301\u7eed\u65f6\u95f4\u9664\u4ee5\u6240\u9700\u9a7b\u7559\u65f6\u95f4\uff0c\u4ee5\u6b64\u9690\u5f0f\u51b3\u5b9a\u89c4\u5212\u7684 AWACS \u98de\u884c\u4efb\u52a1\u6570\u91cf\u3002",
    "Implicitly determines the number of Tanker flights planned by taking the mission duration and dividing it by the desired on-station time.": "\u4efb\u52a1\u6301\u7eed\u65f6\u95f4\u9664\u4ee5\u6240\u9700\u9a7b\u7559\u65f6\u95f4\uff0c\u4ee5\u6b64\u9690\u5f0f\u51b3\u5b9a\u89c4\u5212\u7684\u52a0\u6cb9\u673a\u4efb\u52a1\u6570\u91cf\u3002",
    "If checked, the auto-planner will include tankers in Strike packages, provided the faction has access to them.": "\u52fe\u9009\u540e\uff0c\u5982\u679c\u9635\u8425\u53ef\u7528\u52a0\u6cb9\u673a\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u4f1a\u5728\u6253\u51fb\u4efb\u52a1\u5305\u4e2d\u52a0\u5165\u52a0\u6cb9\u673a\u3002",
    "If checked, the auto-planner will include tankers in OCA packages, provided the faction has access to them.": "\u52fe\u9009\u540e\uff0c\u5982\u679c\u9635\u8425\u53ef\u7528\u52a0\u6cb9\u673a\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u4f1a\u5728 OCA \u4efb\u52a1\u5305\u4e2d\u52a0\u5165\u52a0\u6cb9\u673a\u3002",
    "If checked, the auto-planner will include tankers in DEAD packages, provided the faction has access to them.": "\u52fe\u9009\u540e\uff0c\u5982\u679c\u9635\u8425\u53ef\u7528\u52a0\u6cb9\u673a\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u4f1a\u5728 DEAD \u4efb\u52a1\u5305\u4e2d\u52a0\u5165\u52a0\u6cb9\u673a\u3002",
    "A higher number will force the autoplanner to generate less recovery tankers.": "\u6570\u503c\u8d8a\u5927\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u751f\u6210\u7684\u56de\u6536\u52a0\u6cb9\u673a\u5c31\u8d8a\u5c11\u3002",
    "How many aircraft there has to be at an airfield for the auto-planner to plan an OCA strike against it.": "\u673a\u573a\u9700\u8981\u6709\u591a\u5c11\u67b6\u98de\u673a\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u624d\u4f1a\u9488\u5bf9\u8be5\u673a\u573a\u89c4\u5212 OCA \u6253\u51fb\u3002",
    "Ratio of the threat-radius that will be ignored by the OWNFOR AI-autoplanner. 0% means the entire threat-radius is considered, while 100% would have the autoplanner completely ignore OPFOR air defences.": "OWNFOR AI \u81ea\u52a8\u89c4\u5212\u5668\u5ffd\u7565\u7684\u5a01\u80c1\u534a\u5f84\u6bd4\u4f8b\u3002 0% \u8868\u793a\u8003\u8651\u5168\u90e8\u5a01\u80c1\u534a\u5f84\uff0c100% \u8868\u793a\u5b8c\u5168\u5ffd\u7565 OPFOR \u9632\u7a7a\u3002",
    "Ratio of the threat-radius that will be ignored by the OPFOR AI-autoplanner. 0% means the entire threat-radius is considered, while 100% would have the autoplanner completely ignore OWNFOR air defences.": "OPFOR AI \u81ea\u52a8\u89c4\u5212\u5668\u5ffd\u7565\u7684\u5a01\u80c1\u534a\u5f84\u6bd4\u4f8b\u3002 0% \u8868\u793a\u8003\u8651\u5168\u90e8\u5a01\u80c1\u534a\u5f84\uff0c100% \u8868\u793a\u5b8c\u5168\u5ffd\u7565 OWNFOR \u9632\u7a7a\u3002",
    "Altitude for helicopters in feet AGL while flying between combat waypoints. Combat waypoints are considered INGRESS, CAS, TGT, EGRESS & SPLIT. In campaigns in more mountainous areas, you might want to increase this setting to avoid the AI flying into the terrain.": "\u76f4\u5347\u673a\u5728\u6218\u6597\u822a\u70b9\u4e4b\u95f4\u98de\u884c\u65f6\u4f7f\u7528\u7684 AGL \u9ad8\u5ea6\u3002\u6218\u6597\u822a\u70b9\u5305\u62ec INGRESS\u3001CAS\u3001TGT\u3001EGRESS \u548c SPLIT\u3002\u5728\u5c71\u533a\u8f83\u591a\u7684\u6218\u5f79\u4e2d\uff0c\u53ef\u4ee5\u589e\u5927\u6b64\u8bbe\u7f6e\u4ee5\u907f\u514d AI \u649e\u5165\u5730\u5f62\u3002",
    "Altitude for helicopters in feet AGL while flying between non-combat waypoints. In campaigns in more mountainous areas, you might want to increase this setting to avoid the AI flying into the terrain.": "\u76f4\u5347\u673a\u5728\u975e\u6218\u6597\u822a\u70b9\u4e4b\u95f4\u98de\u884c\u65f6\u4f7f\u7528\u7684 AGL \u9ad8\u5ea6\u3002\u5728\u5c71\u533a\u8f83\u591a\u7684\u6218\u5f79\u4e2d\uff0c\u53ef\u4ee5\u589e\u5927\u6b64\u8bbe\u7f6e\u4ee5\u907f\u514d AI \u649e\u5165\u5730\u5f62\u3002",
    "Automatically swaps ATFLIR to LITENING pod for newly generated land-based F/A-18 flights without having to change the payload. <u>Takes effect after current turn!</u>": "\u4e3a\u65b0\u751f\u6210\u7684\u9646\u57fa F/A-18 \u98de\u884c\u4efb\u52a1\u81ea\u52a8\u5c06 ATFLIR \u540a\u8231\u66ff\u6362\u4e3a LITENING\uff0c\u65e0\u9700\u4fee\u6539\u8f7d\u8377\u3002<u>\u5f53\u524d\u56de\u5408\u7ed3\u675f\u540e\u751f\u6548\uff01</u>",
    "AI will jettison their fuel tanks as soon as they're empty.": "AI \u4f1a\u5728\u526f\u6cb9\u7bb1\u8017\u5c3d\u540e\u7acb\u5373\u629b\u5f03\u5b83\u4eec\u3002",
    "AI will use vertical takeoff and landing instead of combat takeoff and landing.": "AI \u5c06\u4f7f\u7528\u5782\u76f4\u8d77\u964d\uff0c\u800c\u4e0d\u662f\u6218\u6597\u8d77\u964d\u3002",
    "Creates a randomized altitude offset for airplanes.": "\u4e3a\u98de\u673a\u521b\u5efa\u968f\u673a\u9ad8\u5ea6\u504f\u79fb\u3002",
    "The startup time allocated to player flights (default : 10 minutes, AI is 2 minutes). Packages have to be planned again for this to take effect. ": "\u5206\u914d\u7ed9\u73a9\u5bb6\u98de\u884c\u4efb\u52a1\u7684\u542f\u52a8\u65f6\u95f4\uff08\u9ed8\u8ba4\uff1a10 \u5206\u949f\uff0cAI \u4e3a 2 \u5206\u949f\uff09\u3002\u5fc5\u987b\u91cd\u65b0\u89c4\u5212\u4efb\u52a1\u5305\u540e\u624d\u4f1a\u751f\u6548\u3002",
    "Will impact both defensive (BARCAP) and offensive flights. Also has a performance impact, lower threat range generally means less BARCAPs are planned.": "\u4f1a\u5f71\u54cd\u9632\u5b88\u6027\uff08BARCAP\uff09\u548c\u653b\u51fb\u6027\u98de\u884c\u4efb\u52a1\uff0c\u4e5f\u4f1a\u5f71\u54cd\u6027\u80fd\u3002\u5a01\u80c1\u8303\u56f4\u8d8a\u5c0f\uff0c\u901a\u5e38\u89c4\u5212\u7684 BARCAP \u5c31\u8d8a\u5c11\u3002",
    "Provides an upper limit to threat-ranges to avoid partial nav-meshes, which leads to errors. Lower this setting further if the map's bounds aren't covered by the nav-mesh.": "\u63d0\u4f9b\u5a01\u80c1\u8303\u56f4\u4e0a\u9650\u4ee5\u907f\u514d\u5bfc\u822a\u7f51\u683c\u4e0d\u5b8c\u6574\u800c\u5bfc\u81f4\u9519\u8bef\u3002\u5982\u679c\u5730\u56fe\u8fb9\u754c\u4e0d\u5728\u5bfc\u822a\u7f51\u683c\u8986\u76d6\u8303\u56f4\u5185\uff0c\u8bf7\u8fdb\u4e00\u6b65\u964d\u4f4e\u6b64\u8bbe\u7f6e\u3002",
    "Aircraft type selection is governed by the campaign and the squadron definitions available to Retribution. Squadrons are generated by Retribution if the faction does not have access to the campaign designer's squadron/aircraft definitions. Use the above to increase/decrease aircraft variety by making some selections random instead of picking aircraft types from a priority list.": "\u98de\u673a\u7c7b\u578b\u9009\u62e9\u53d7\u6218\u5f79\u4ee5\u53ca Retribution \u53ef\u7528\u7684\u4e2d\u961f\u5b9a\u4e49\u5f71\u54cd\u3002\u5982\u679c\u9635\u8425\u65e0\u6cd5\u4f7f\u7528\u6218\u5f79\u8bbe\u8ba1\u8005\u7684\u4e2d\u961f/\u98de\u673a\u5b9a\u4e49\uff0cRetribution \u4f1a\u751f\u6210\u4e2d\u961f\u3002\u53ef\u4ee5\u7528\u4e0a\u65b9\u8bbe\u7f6e\u589e\u52a0\u6216\u51cf\u5c11\u98de\u673a\u591a\u6837\u6027\uff0c\u8ba9\u90e8\u5206\u9009\u62e9\u6539\u4e3a\u968f\u673a\uff0c\u800c\u4e0d\u662f\u6309\u4f18\u5148\u7ea7\u5217\u8868\u9009\u62e9\u98de\u673a\u7c7b\u578b\u3002",
    "Restricts weapon availability based on the campaign date. Data is extremely incomplete so does not affect all weapons.": "\u6839\u636e\u6218\u5f79\u65e5\u671f\u9650\u5236\u6b66\u5668\u53ef\u7528\u6027\u3002\u7531\u4e8e\u6570\u636e\u6781\u4e0d\u5b8c\u6574\uff0c\u4e0d\u4f1a\u5f71\u54cd\u6240\u6709\u6b66\u5668\u3002",
    "When enabled, applies target-specific weapon settings from weapon configurations to player-controlled aircraft. AI aircraft always receive target-based settings. This includes settings for degraded loadouts.": "\u542f\u7528\u540e\uff0c\u5c06\u6b66\u5668\u914d\u7f6e\u4e2d\u9488\u5bf9\u76ee\u6807\u7684\u6b66\u5668\u8bbe\u7f6e\u5e94\u7528\u4e8e\u73a9\u5bb6\u63a7\u5236\u7684\u98de\u673a\u3002 AI \u98de\u673a\u59cb\u7ec8\u4f1a\u4f7f\u7528\u57fa\u4e8e\u76ee\u6807\u7684\u8bbe\u7f6e\uff0c\u5305\u62ec\u964d\u7ea7\u8f7d\u8377\u8bbe\u7f6e\u3002",
    "If checked, squadrons with a primary task matching the mission will be preferred even if there is a closer squadron capable of the mission as a secondary task. Expect longer flights, but squadrons will be more often assigned to their primary task.": "\u52fe\u9009\u540e\uff0c\u5373\u4f7f\u9644\u8fd1\u6709\u80fd\u4ee5\u6b21\u8981\u4efb\u52a1\u6267\u884c\u8be5\u4efb\u52a1\u7684\u4e2d\u961f\uff0c\u4e5f\u4f1a\u4f18\u5148\u9009\u62e9\u4e3b\u8981\u4efb\u52a1\u5339\u914d\u7684\u4e2d\u961f\u3002\u98de\u884c\u8ddd\u79bb\u53ef\u80fd\u66f4\u957f\uff0c\u4f46\u4e2d\u961f\u4f1a\u66f4\u591a\u5730\u6267\u884c\u5176\u4e3b\u8981\u4efb\u52a1\u3002",
    "If checked, Bandit's cloud presets will become available.": "\u52fe\u9009\u540e\u5c06\u53ef\u7528 Bandit \u7684\u4e91\u5c42\u9884\u8bbe\u3002",
    "Set whether or not AI pilots will level up after completing a number of sorties. Since pilot level affects the AI skill, you may wish to disable this, lest you face an Ace!": "\u8bbe\u7f6e AI \u98de\u884c\u5458\u5b8c\u6210\u4e00\u5b9a\u6b21\u6570\u51fa\u52a8\u540e\u662f\u5426\u5347\u7ea7\u3002\u98de\u884c\u5458\u7b49\u7ea7\u4f1a\u5f71\u54cd AI \u6280\u80fd\uff0c\u5982\u679c\u4e0d\u60f3\u9762\u5bf9\u738b\u724c\u98de\u884c\u5458\uff0c\u53ef\u4ee5\u7981\u7528\u6b64\u9009\u9879\u3002",
    "If set, squadrons will be limited to a maximum number of pilots and dead pilots will replenish at a fixed rate, each defined with the settings below. Auto-purchase may buy aircraft for which there are no pilotsavailable, so this feature is still a work-in-progress.": "\u542f\u7528\u540e\uff0c\u4e2d\u961f\u7684\u98de\u884c\u5458\u6570\u5c06\u53d7\u6700\u5927\u503c\u9650\u5236\uff0c\u9635\u4ea1\u98de\u884c\u5458\u4f1a\u6309\u56fa\u5b9a\u901f\u7387\u8865\u5145\uff0c\u5177\u4f53\u503c\u7531\u4e0b\u65b9\u8bbe\u7f6e\u5b9a\u4e49\u3002\u81ea\u52a8\u8d2d\u4e70\u53ef\u80fd\u4f1a\u8d2d\u4e70\u6ca1\u6709\u98de\u884c\u5458\u53ef\u7528\u7684\u98de\u673a\uff0c\u56e0\u6b64\u6b64\u529f\u80fd\u4ecd\u5728\u5f00\u53d1\u4e2d\u3002",
    "Sets the maximum number of pilots a squadron may have active. Changing this value will not have an immediate effect, but will alter replenishment for future turns.": "\u8bbe\u7f6e\u4e2d\u961f\u53ef\u62e5\u6709\u7684\u6700\u5927\u6d3b\u8dc3\u98de\u884c\u5458\u6570\u3002\u4fee\u6539\u6b64\u503c\u4e0d\u4f1a\u7acb\u5373\u751f\u6548\uff0c\u4f46\u4f1a\u5f71\u54cd\u540e\u7eed\u56de\u5408\u7684\u8865\u5145\u3002",
    "Sets the maximum number of pilots that will be recruited to each squadron at the end of each turn. Squadrons will not recruit new pilots beyond the pilot limit, but each squadron with room for more pilots will recruit this many pilots each turn up to the limit.": "\u8bbe\u7f6e\u6bcf\u4e2a\u56de\u5408\u7ed3\u675f\u65f6\u6bcf\u4e2a\u4e2d\u961f\u6700\u591a\u62db\u52df\u7684\u98de\u884c\u5458\u6570\u3002\u4e2d\u961f\u4e0d\u4f1a\u62db\u52df\u8d85\u8fc7\u4e0a\u9650\u7684\u98de\u884c\u5458\uff0c\u4f46\u6709\u7a7a\u4f59\u540d\u989d\u7684\u4e2d\u961f\u4f1a\u5728\u6bcf\u56de\u5408\u62db\u52df\u8fd9\u4e48\u591a\u4eba\uff0c\u76f4\u81f3\u8fbe\u5230\u4e0a\u9650\u3002",
    "If set, squadrons will not be able to buy more aircraft than the configured maximum.": "\u542f\u7528\u540e\uff0c\u4e2d\u961f\u65e0\u6cd5\u8d2d\u4e70\u8d85\u8fc7\u914d\u7f6e\u4e0a\u9650\u7684\u98de\u673a\u3002",
    "Aircraft auto-purchase is directed by the auto-planner, so disabling auto-planning disables auto-purchase.": "\u98de\u673a\u81ea\u52a8\u8d2d\u4e70\u7531\u81ea\u52a8\u89c4\u5212\u5668\u51b3\u5b9a\uff0c\u56e0\u6b64\u7981\u7528\u81ea\u52a8\u89c4\u5212\u4e5f\u4f1a\u7981\u7528\u81ea\u52a8\u8d2d\u4e70\u3002",
    "Ratio (larger number -> more budget for ground units) that indicates how the AI procurement planner should spend its budget.": "\u8868\u793a AI \u91c7\u8d2d\u89c4\u5212\u5668\u5e94\u5982\u4f55\u652f\u914d\u9884\u7b97\u7684\u6bd4\u4f8b\uff08\u6570\u503c\u8d8a\u5927 -> \u5730\u9762\u5355\u4f4d\u9884\u7b97\u8d8a\u591a\uff09\u3002",
    "Factor to be multiplied with the control point's unit count limit to calculate the procurement target for reserve troops at front-lines.": "\u4e0e\u63a7\u5236\u70b9\u5355\u4f4d\u6570\u91cf\u4e0a\u9650\u76f8\u4e58\uff0c\u7528\u4e8e\u8ba1\u7b97\u524d\u7ebf\u9884\u5907\u90e8\u961f\u7684\u91c7\u8d2d\u76ee\u6807\u3002",
    "The number of units that will be bought as reserves for applicable control points.": "\u4e3a\u9002\u7528\u7684\u63a7\u5236\u70b9\u8d2d\u4e70\u4f5c\u4e3a\u9884\u5907\u961f\u7684\u5355\u4f4d\u6570\u91cf\u3002",
    "Used as a distribution to randomize 2/3/4-ships for BARCAP, CAS, OCA & ANTI-SHIP flights. The weight W_i is calculated according to the following formula: &#10;&#13;W_i = WF_i / (WF2 + WF3 + WF4)": "\u7528\u4e8e\u5c06 BARCAP\u3001CAS\u3001OCA \u548c\u53cd\u8230\u4efb\u52a1\u968f\u673a\u5206\u914d\u4e3a 2/3/4 \u673a\u7f16\u961f\u3002\u6743\u91cd W_i \u6309\u4ee5\u4e0b\u516c\u5f0f\u8ba1\u7b97：&#10;&#13;W_i = WF_i / (WF2 + WF3 + WF4)",
    "See 2-ship weight factor (WF3)": "\u53c2\u89c1 2 \u673a\u7f16\u961f\u6743\u91cd\u56e0\u5b50\uff08WF3\uff09",
    "See 2-ship weight factor (WF4)": "\u53c2\u89c1 2 \u673a\u7f16\u961f\u6743\u91cd\u56e0\u5b50\uff08WF4\uff09",
    "A larger number will force the auto-planner to stick with squadrons that have a matching primary task. A smaller number will ignore squadrons with a matching primary task that are too far out.": "\u6570\u503c\u8d8a\u5927\uff0c\u81ea\u52a8\u89c4\u5212\u5668\u8d8a\u503e\u5411\u9009\u62e9\u4e3b\u8981\u4efb\u52a1\u5339\u914d\u7684\u4e2d\u961f\u3002\u6570\u503c\u8f83\u5c0f\u65f6\uff0c\u4f1a\u5ffd\u7565\u8ddd\u79bb\u8fc7\u8fdc\u7684\u5339\u914d\u4e2d\u961f\u3002",
    "If enabled, the mission will be generated at the point of first contact.": "\u542f\u7528\u540e\uff0c\u4efb\u52a1\u5c06\u5728\u9996\u6b21\u63a5\u89e6\u70b9\u751f\u6210\u3002",
    "Determines what player mission states will interrupt fast-forwarding to first contact, if enabled. If never is selected player missions will not impact simulation and player missions may be generated mid-flight. The other options will cause the mission to be generated as soon as a player mission reaches the set state or at first contact, whichever comes first.": "\u786e\u5b9a\u542f\u7528\u540e\u54ea\u4e9b\u73a9\u5bb6\u4efb\u52a1\u72b6\u6001\u4f1a\u4e2d\u65ad\u5feb\u8fdb\u81f3\u9996\u6b21\u63a5\u89e6\u3002\u9009\u62e9\u201c\u4ece\u4e0d\u201d\u65f6\uff0c\u73a9\u5bb6\u4efb\u52a1\u4e0d\u4f1a\u5f71\u54cd\u6a21\u62df\uff0c\u4e5f\u53ef\u80fd\u5728\u98de\u884c\u4e2d\u751f\u6210\u73a9\u5bb6\u4efb\u52a1\u3002\u5176\u4ed6\u9009\u9879\u4f1a\u5728\u73a9\u5bb6\u4efb\u52a1\u8fbe\u5230\u8bbe\u5b9a\u72b6\u6001\u6216\u53d1\u751f\u9996\u6b21\u63a5\u89e6\u65f6\u751f\u6210\u4efb\u52a1\uff0c\u53d6\u4e8c\u8005\u4e2d\u5148\u5230\u8005\u3002",
    "If enabled, aircraft entering combat during fast forward will have their combat auto-resolved after a period of time. This allows the simulation to advance further into the mission before requiring mission generation, but simulation is currently very rudimentary so may result in huge losses.": "\u542f\u7528\u540e\uff0c\u98de\u673a\u5728\u5feb\u8fdb\u671f\u95f4\u8fdb\u5165\u6218\u6597\u540e\uff0c\u5c06\u5728\u4e00\u6bb5\u65f6\u95f4\u540e\u81ea\u52a8\u89e3\u51b3\u6218\u6597\u3002\u8fd9\u53ef\u4ee5\u8ba9\u6a21\u62df\u5728\u9700\u8981\u751f\u6210\u4efb\u52a1\u524d\u8fdb\u4e00\u6b65\uff0c\u4f46\u5f53\u524d\u6a21\u62df\u975e\u5e38\u57fa\u7840\uff0c\u53ef\u80fd\u5bfc\u81f4\u5927\u91cf\u635f\u5931\u3002",
    "Dark kneeboard for night missions. This will likely make the kneeboard on the pilot leg unreadable.": "\u591c\u95f4\u4efb\u52a1\u4f7f\u7528\u6df1\u8272\u98de\u884c\u624b\u518c\u3002\u8fd9\u53ef\u80fd\u4f1a\u5bfc\u81f4\u98de\u884c\u5458\u817f\u4e0a\u7684\u98de\u884c\u624b\u518c\u65e0\u6cd5\u9605\u8bfb\u3002",
    "Does not adjust package waypoint times. Should not be used if players have runway or in-air starts.": "\u4e0d\u4f1a\u8c03\u6574\u4efb\u52a1\u5305\u822a\u70b9\u65f6\u95f4\u3002\u5982\u679c\u73a9\u5bb6\u4f7f\u7528\u8dd1\u9053\u6216\u7a7a\u4e2d\u8d77\u59cb\uff0c\u4e0d\u5e94\u4f7f\u7528\u3002",
    "Always spawns player aircraft immediately, even if their start time is more than 10 minutes after the start of the mission. <strong>This does not alter the timing of your mission. Your TOT will not change. This option only allows the player to wait on the ground.</strong>": "\u59cb\u7ec8\u7acb\u5373\u751f\u6210\u73a9\u5bb6\u98de\u673a\uff0c\u5373\u4f7f\u5176\u8d77\u59cb\u65f6\u95f4\u665a\u4e8e\u4efb\u52a1\u5f00\u59cb 10 \u5206\u949f\u4ee5\u4e0a\u3002<strong>\u8fd9\u4e0d\u4f1a\u6539\u53d8\u4efb\u52a1\u65f6\u5e8f\uff0c\u4e5f\u4e0d\u4f1a\u6539\u53d8 TOT\u3002\u6b64\u9009\u9879\u53ea\u5141\u8bb8\u73a9\u5bb6\u5728\u5730\u9762\u7b49\u5f85\u3002</strong>",
    "Warning: Enabling this will significantly reduce the number of targets available for OCA/Aircraft missions.": "\u8b66\u544a\uff1a\u542f\u7528\u6b64\u9009\u9879\u5c06\u663e\u8457\u51cf\u5c11 OCA/\u98de\u673a\u4efb\u52a1\u53ef\u7528\u7684\u76ee\u6807\u6570\u91cf\u3002",
    "Warning: Options other than Cold will significantly reduce the number of targets available for OCA/Aircraft missions, and OCA/Aircraft flights will not be included in automatically planned OCA packages.": "\u8b66\u544a\uff1a\u51b7\u542f\u52a8\u4ee5\u5916\u7684\u9009\u9879\u5c06\u663e\u8457\u51cf\u5c11 OCA/\u98de\u673a\u4efb\u52a1\u53ef\u7528\u7684\u76ee\u6807\u6570\u91cf\uff0c\u4e14 OCA/\u98de\u673a\u98de\u884c\u4efb\u52a1\u4e0d\u4f1a\u88ab\u52a0\u5165\u81ea\u52a8\u89c4\u5212\u7684 OCA \u4efb\u52a1\u5305\u3002",
    "Default start type for flights containing Player/Client slots.": "\u5305\u542b\u73a9\u5bb6/\u5ba2\u6237\u4f4d\u7684\u98de\u884c\u4efb\u52a1\u7684\u9ed8\u8ba4\u8d77\u59cb\u65b9\u5f0f\u3002",
    "Air-starts forced for all aircraft at Nevatim and Ramon Airbase except parking slots which are known to work as of DCS World 2.9.4.53990.": "\u5f3a\u5236 Nevatim \u548c Ramon \u673a\u573a\u6240\u6709\u98de\u673a\u7a7a\u4e2d\u8d77\u59cb\uff0c\u4f46 DCS World 2.9.4.53990 \u5df2\u77e5\u53ef\u7528\u7684\u505c\u673a\u4f4d\u9664\u5916\u3002",
    "AGL seems to reference the bottom of the sea which causes issues for helicopters trying to fly at altitudes lower than the sea-bottom.": "AGL \u4f3c\u4e4e\u53c2\u8003\u6d77\u5e95\uff0c\u5bfc\u81f4\u76f4\u5347\u673a\u8bd5\u56fe\u5728\u4f4e\u4e8e\u6d77\u5e95\u7684\u9ad8\u5ea6\u98de\u884c\u65f6\u51fa\u73b0\u95ee\u9898\u3002",
    "Avoids the target-detection callouts over the radio by AI. (except for AWACS flights)": "\u907f\u514d AI \u901a\u8fc7\u65e0\u7ebf\u7535\u62a5\u544a\u76ee\u6807\u63a2\u6d4b\u547c\u53eb\uff08AWACS \u4efb\u52a1\u9664\u5916\uff09",
    "Keeps the AI silent at all times for flights with human pilots. (except for AWACS flights)": "\u8ba9\u5305\u542b\u4eba\u7c7b\u98de\u884c\u5458\u7684\u98de\u884c\u4efb\u52a1\u4e2d\u7684 AI \u59cb\u7ec8\u4fdd\u6301\u9759\u9ed8\uff08AWACS \u4efb\u52a1\u9664\u5916\uff09",
    "Turns the combat landing flag on in the landing waypoint task.": "\u5728\u964d\u843d\u822a\u70b9\u4efb\u52a1\u4e2d\u5f00\u542f\u6218\u6597\u964d\u843d\u6807\u8bb0\u3002",
    "The number of game master slots to generate for each side. Game masters can see, control & direct all units in the mission.": "\u6bcf\u65b9\u751f\u6210\u7684\u6e38\u620f\u4e3b\u7ba1\u4f4d\u6570\u3002\u6e38\u620f\u4e3b\u7ba1\u53ef\u4ee5\u67e5\u770b\u3001\u63a7\u5236\u548c\u6307\u6325\u4efb\u52a1\u4e2d\u7684\u6240\u6709\u5355\u4f4d\u3002",
    "The number of tactical commander slots to generate for each side. Tactical commanders can control & direct friendly units.": "\u6bcf\u65b9\u751f\u6210\u7684\u6218\u672f\u6307\u6325\u5458\u4f4d\u6570\u3002\u6218\u672f\u6307\u6325\u5458\u53ef\u4ee5\u63a7\u5236\u548c\u6307\u6325\u53cb\u65b9\u5355\u4f4d\u3002",
    "The number of JTAC controller slots to generate for each side. JTAC operators can only control friendly units.": "\u6bcf\u65b9\u751f\u6210\u7684 JTAC \u63a7\u5236\u5458\u4f4d\u6570\u3002JTAC \u64cd\u4f5c\u5458\u53ea\u80fd\u63a7\u5236\u53cb\u65b9\u5355\u4f4d\u3002",
    "The number of observers slots to generate for each side. Use this to allow spectators when disabling \"Allow external views\".": "\u6bcf\u65b9\u751f\u6210\u7684\u89c2\u5bdf\u5458\u4f4d\u6570\u3002\u7981\u7528\u201c\u5141\u8bb8\u5916\u90e8\u89c6\u89d2\u201d\u65f6\uff0c\u53ef\u7528\u6b64\u9009\u9879\u5141\u8bb8\u89c2\u4f17\u89c2\u770b\u3002",
    "If enabled, AI can use roadbases or airbases which only have ground spawns. AI will always air-start from these bases (due to DCS limitation).": "\u542f\u7528\u540e\uff0cAI \u53ef\u4f7f\u7528\u516c\u8def\u57fa\u5730\u6216\u4ec5\u6709\u5730\u9762\u751f\u6210\u70b9\u7684\u673a\u573a\u3002\u7531\u4e8e DCS \u9650\u5236\uff0cAI \u59cb\u7ec8\u4ece\u8fd9\u4e9b\u57fa\u5730\u7a7a\u4e2d\u8d77\u59cb\u3002",
    "Can be used to remove lightposts and other obstacles from roadbase runways. Might not work in DCS multiplayer.": "\u53ef\u7528\u4e8e\u79fb\u9664\u516c\u8def\u57fa\u5730\u8dd1\u9053\u4e0a\u7684\u8def\u706f\u6746\u548c\u5176\u4ed6\u969c\u788d\u7269\u3002\u53ef\u80fd\u5728 DCS \u591a\u4eba\u6e38\u620f\u4e2d\u65e0\u6cd5\u5de5\u4f5c\u3002",
    "Might have a negative performance impact.": "\u53ef\u80fd\u5bf9\u6027\u80fd\u4ea7\u751f\u8d1f\u9762\u5f71\u54cd\u3002",
    "Needed to cold-start some aircraft types. Might have a performance impact.": "\u67d0\u4e9b\u98de\u673a\u7c7b\u578b\u51b7\u542f\u52a8\u65f6\u9700\u8981\u3002\u53ef\u80fd\u5bf9\u6027\u80fd\u4ea7\u751f\u5f71\u54cd\u3002",
    "Ammo and fuel statics and invisible FARPs should be unnecessary when creating additional spawns for players at airbases. This setting will disable them and potentially grant a marginal performance benefit.": "\u5728\u673a\u573a\u4e3a\u73a9\u5bb6\u521b\u5efa\u989d\u5916\u751f\u6210\u70b9\u65f6\uff0c\u5f39\u836f\u3001\u71c3\u6cb9\u9759\u6001\u7269\u548c\u9690\u5f62 FARP \u5e94\u4e0d\u518d\u5fc5\u9700\u3002\u6b64\u8bbe\u7f6e\u4f1a\u7981\u7528\u5b83\u4eec\uff0c\u5e76\u53ef\u80fd\u5e26\u6765\u8f7b\u5fae\u7684\u6027\u80fd\u6536\u76ca\u3002",
    "AI aircraft have unlimited fuel applied at start, removed at join/racetrack start, and reapplied at split/racetrack end for applicable flights. ": "AI \u98de\u673a\u5728\u8d77\u59cb\u65f6\u62e5\u6709\u65e0\u9650\u71c3\u6cb9\uff0c\u5728\u52a0\u5165\u6216\u8d77\u59cb\u8dd1\u9a6c\u9053\u65f6\u79fb\u9664\uff0c\u5e76\u5728\u5206\u79bb\u6216\u8dd1\u9a6c\u9053\u7ed3\u675f\u65f6\u5bf9\u9002\u7528\u4efb\u52a1\u91cd\u65b0\u5e94\u7528\u3002",
    "Enables dynamic slots. Please note that losses from dynamic slots won't be registered.": "\u542f\u7528\u52a8\u6001\u4f4d\u3002\u8bf7\u6ce8\u610f\uff0c\u52a8\u6001\u4f4d\u4ea7\u751f\u7684\u635f\u5931\u4e0d\u4f1a\u88ab\u8bb0\u5f55\u3002",
    "Enables hot start for dynamic slots.": "\u542f\u7528\u52a8\u6001\u4f4d\u7684\u70ed\u673a\u542f\u52a8\u3002",
    "Enables dynamic cargo for airfields, ships, FARPs & warehouses.": "\u4e3a\u673a\u573a\u3001\u8230\u8239\u3001FARP \u548c\u4ed3\u5e93\u542f\u7528\u52a8\u6001\u8d27\u7269\u3002",
    "If enabled, missile sites like V2s and Scuds will fire on random targets at the start of the mission.": "\u542f\u7528\u540e\uff0cV2 \u548c Scud \u7b49\u5bfc\u5f39\u9635\u5730\u4f1a\u5728\u4efb\u52a1\u5f00\u59cb\u65f6\u5411\u968f\u673a\u76ee\u6807\u5f00\u706b\u3002",
    "Max distance from front (km)": "\u8ddd\u79bb\u524d\u7ebf\u7684\u6700\u5927\u8ddd\u79bb\uff08km\uff09",
    "Zones farther away than this from the front line are switched into low activity state, but will still be there as functional parts of the economy. Use this to adjust performance.": "\u8ddd\u79bb\u524d\u7ebf\u8d85\u8fc7\u6b64\u503c\u7684\u533a\u57df\u4f1a\u5207\u6362\u4e3a\u4f4e\u6d3b\u52a8\u72b6\u6001\uff0c\u4f46\u4ecd\u4f1a\u4f5c\u4e3a\u7ecf\u6d4e\u7684\u529f\u80fd\u90e8\u5206\u5b58\u5728\u3002\u53ef\u7528\u6b64\u8c03\u6574\u6027\u80fd\u3002",
    "This can be used to enable or disable the native carrier support in Pretense. The Pretense carrier can be controlled through the communication menu (if the Pretense character has enough rank/CMD points) and the player can call in AI aerial and cruise missile missions using it.The controllable carriers in Pretense do not build and deploy AI missions autonomously, so if you prefer to have both sides deploy carrier aviation autonomously, you might want to disable this option. When this option is disabled, moving the carrier can only be done with the Retribution interface.": "\u53ef\u7528\u4e8e\u542f\u7528\u6216\u7981\u7528 Pretense \u7684\u539f\u751f\u822a\u6bcd\u652f\u6301\u3002Pretense \u822a\u6bcd\u53ef\u901a\u8fc7\u901a\u4fe1\u83dc\u5355\u63a7\u5236\uff08Pretense \u89d2\u8272\u9700\u62e5\u6709\u8db3\u591f\u7684\u7b49\u7ea7/CMD \u70b9\uff09\uff0c\u73a9\u5bb6\u4e5f\u53ef\u7528\u5b83\u8c03\u7528 AI \u7a7a\u4e2d\u548c\u5de1\u822a\u5bfc\u5f39\u4efb\u52a1\u3002Pretense \u4e2d\u7684\u53ef\u63a7\u822a\u6bcd\u4e0d\u4f1a\u81ea\u52a8\u5efa\u7acb\u548c\u90e8\u7f72 AI \u4efb\u52a1\uff0c\u5982\u679c\u5e0c\u671b\u53cc\u65b9\u81ea\u52a8\u90e8\u7f72\u822a\u6bcd\u822a\u7a7a\uff0c\u53ef\u4ee5\u7981\u7528\u6b64\u9009\u9879\u3002\u7981\u7528\u540e\uff0c\u53ea\u80fd\u901a\u8fc7 Retribution \u754c\u9762\u79fb\u52a8\u822a\u6bcd\u3002",
    "This setting controls whether carriers and their escorts will steam into wind. Disable to to ensure that the carriers stay within the carrier zone in Pretense, but note that doing so might limit carrier operations, takeoff weights and landings.": "\u6b64\u8bbe\u7f6e\u63a7\u5236\u822a\u6bcd\u53ca\u5176\u62a4\u822a\u8230\u662f\u5426\u987a\u98ce\u822a\u884c\u3002\u7981\u7528\u540e\u53ef\u786e\u4fdd\u822a\u6bcd\u7559\u5728 Pretense \u822a\u6bcd\u533a\u57df\u5185\uff0c\u4f46\u53ef\u80fd\u4f1a\u9650\u5236\u822a\u6bcd\u8fd0\u4f5c\u3001\u8d77\u98de\u91cd\u91cf\u548c\u964d\u843d\u3002",
    "Use the Retribution map interface options to compare the blue navmesh and the red navmesh.You can select which navmesh to use when generating the zones in which the controllable carrier(s) move and operate.": "\u4f7f\u7528 Retribution \u5730\u56fe\u754c\u9762\u9009\u9879\u6bd4\u8f83\u84dd\u65b9\u548c\u7ea2\u65b9\u5bfc\u822a\u7f51\u683c\u3002\u751f\u6210\u53ef\u63a7\u822a\u6bcd\u79fb\u52a8\u548c\u8fd0\u4f5c\u7684\u533a\u57df\u65f6\uff0c\u53ef\u4ee5\u9009\u62e9\u8981\u4f7f\u7528\u7684\u5bfc\u822a\u7f51\u683c\u3002",
    "Add connections from each zone to this many closest friendly zones,which don't have an existing supply route defined in the campaign.": "\u4ece\u6bcf\u4e2a\u533a\u57df\u5411\u6700\u8fd1\u7684\u53cb\u65b9\u533a\u57df\u6dfb\u52a0\u6307\u5b9a\u6570\u91cf\u7684\u8fde\u63a5\uff0c\u8fd9\u4e9b\u533a\u57df\u5728\u6218\u5f79\u4e2d\u5c1a\u672a\u5b9a\u4e49\u4f9b\u5e94\u8def\u7ebf\u3002",
}


def _load_translations() -> dict[str, str]:
    path = Path("resources/locales/zh_CN.json")
    try:
        with path.open(encoding="utf-8") as translation_file:
            data: Any = json.load(translation_file)
        if isinstance(data, dict):
            return {str(key): str(value) for key, value in data.items()}
    except (OSError, json.JSONDecodeError):
        pass
    return dict(_FALLBACK_TRANSLATIONS)


TRANSLATIONS = {
    **_FALLBACK_TRANSLATIONS,
    **_MISSION_TRANSLATIONS,
    **_UI_TRANSLATIONS,
    **_load_translations(),
}


def t(text: str) -> str:
    """Return the Chinese display text for an exact source string."""

    return TRANSLATIONS.get(text, text)


def translate_setting_text(text: str) -> str:
    """Translate settings metadata for display without changing its value."""

    if not text:
        return text
    translated = _SETTINGS_TRANSLATIONS.get(text)
    if translated is None:
        translated = _SETTINGS_TRANSLATIONS.get(text.rstrip(), text)
    return translate_html(translated)


def translate_html(text: str) -> str:
    """Translate known phrases inside a rich-text message.

    This intentionally uses an allow-list of UI phrases.  It must not translate
    arbitrary game data such as aircraft names, campaign names, or save identifiers.
    """

    translated = t(text)
    replacements = (
        ("is not owned by your coalition.", "\u4e0d\u5c5e\u4e8e\u4f60\u7684\u8054\u76df\u3002"),
        ("has no aircraft available.", "\u6ca1\u6709\u53ef\u7528\u98de\u673a\u3002"),
        ("has only ", "\u53ea\u6709 "),
        (" aircraft available.", " \u67b6\u53ef\u7528\u98de\u673a\u3002"),
        ("The weapon ", "\u6b66\u5668 "),
        (" has no configurable settings.", "\u6ca1\u6709\u53ef\u914d\u7f6e\u7684\u8bbe\u7f6e\u3002"),
        ("Could not set ", "\u65e0\u6cd5\u8bbe\u7f6e "),
        ("Frontline", "\u524d\u7ebf"),
        ("Friendly unit: ", "\u53cb\u519b\u5355\u4f4d\uff1a"),
        ("Enemy unit: ", "\u654c\u519b\u5355\u4f4d\uff1a"),
        ("Position of ", "\u4f4d\u7f6e\uff1a"),
        (" [Friendly Airbase]", " [\u53cb\u65b9\u673a\u573a]"),
        (" [Enemy Airbase]", " [\u654c\u65b9\u673a\u573a]"),
        (" (Aircraft Carrier Group)", " (\u822a\u6bcd\u7f16\u961f)"),
        (" (LHA Group)", " (LHA \u7f16\u961f)"),
        (" (Airbase)", " (\u673a\u573a)"),
        ("Do not show again", "不再显示"),
        ("Select game file to open", "选择要打开的战役文件"),
        ("The DCS Installation directory is not set correctly.", "DCS 安装目录未正确设置。"),
        ("This will prevent DCS Retribution from working properly", "这会导致 DCS Retribution 无法正常工作"),
        ("within the preferences menu", "在偏好设置菜单中"),
        ("You can also manually edit or replace the following file:", "你也可以手动编辑或替换以下文件："),
        ("The easiest way to do it is to replace the original file with the file in dcs-retribution distribution", "最简单的方法是用 dcs-retribution 发行包中的文件替换原文件"),
        ("No player pilots have been assigned to flights.", "飞行队中尚未分配玩家飞行员。"),
        ("Continue without player pilots?", "没有玩家飞行员，是否继续？"),
        ("Click 'Yes' to continue with an AI only mission", "点击“是”继续执行纯 AI 任务"),
        ("Click 'No' if you'd like to make more changes.", "如果需要继续修改，请点击“否”。"),
    )
    for source, target in replacements:
        translated = translated.replace(source, target)

    # Apply the presentation allow-list inside rich text and composed status
    # messages as well.  This keeps HTML tags, numbers, paths, and user/game
    # data intact while translating known UI phrases around them.
    presentation_translations = {
        **_MISSION_TRANSLATIONS,
        **_UI_TRANSLATIONS,
    }
    for source, target in sorted(
        presentation_translations.items(), key=lambda item: len(item[0]), reverse=True
    ):
        if source:
            translated = translated.replace(source, target)
    return translated


def _translate_action(action: QAction) -> None:
    action_text = action.text()
    translated = translate_html(t(action_text))
    if translated != action_text:
        action.setText(translated)
    if action.toolTip():
        action.setToolTip(translate_html(t(action.toolTip())))


def translate_widget_tree(root: QWidget) -> None:
    """Translate controls already created below *root*.

    The traversal is deliberately limited to presentation properties.  It never
    changes object names, enum values, model data, or persisted game state.
    """

    widgets = [root, *root.findChildren(QWidget)]
    for widget in widgets:
        if widget.windowTitle():
            widget.setWindowTitle(translate_html(t(widget.windowTitle())))
        if isinstance(widget, QAbstractButton):
            widget.setText(translate_html(t(widget.text())))
            widget.setToolTip(translate_html(t(widget.toolTip())))
        elif isinstance(widget, QLabel):
            widget.setText(translate_html(t(widget.text())))
            widget.setToolTip(translate_html(t(widget.toolTip())))

        if isinstance(widget, QGroupBox):
            widget.setTitle(translate_html(t(widget.title())))
        if isinstance(widget, QLineEdit):
            widget.setPlaceholderText(translate_html(t(widget.placeholderText())))
        if isinstance(widget, QComboBox):
            for index in range(widget.count()):
                widget.setItemText(index, translate_html(t(widget.itemText(index))))
            widget.setPlaceholderText(
                translate_html(t(widget.placeholderText()))
            )
        if isinstance(widget, QListWidget):
            for index in range(widget.count()):
                item = widget.item(index)
                item.setText(t(item.text()))
        if isinstance(widget, QTabWidget):
            for index in range(widget.count()):
                widget.setTabText(index, translate_html(t(widget.tabText(index))))
        if isinstance(widget, QMenu):
            widget.setTitle(translate_html(t(widget.title())))
        if isinstance(widget, QToolBar):
            widget.setWindowTitle(t(widget.windowTitle()))
        if isinstance(widget, QWizardPage):
            widget.setTitle(translate_html(t(widget.title())))
            widget.setSubTitle(translate_html(t(widget.subTitle())))

        for action in widget.findChildren(QAction):
            _translate_action(action)
        # ``actions`` is meaningful for menus/toolbars only.  Some PySide6
        # widget wrappers can expose a dynamic ``actions`` attribute (for
        # example on a QGroupBox), so do not call it on every QWidget.
        if isinstance(widget, (QMenu, QMenuBar, QToolBar)):
            try:
                actions = widget.actions()
            except (AttributeError, TypeError):
                actions = []
            for action in actions:
                _translate_action(action)


class ChineseTranslationFilter(QObject):
    """Translate dialogs and controls created after the main window."""

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self._busy = False

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if self._busy:
            return False

        # Do not translate on ChildAdded.  PySide6 may create a generic
        # QWidget wrapper for a newly-added QMenu before its concrete QMenu
        # wrapper is returned by QMenuBar.addMenu(), breaking menu methods
        # such as addSeparator(). Show/Polish happen after the concrete Qt
        # type is available and are sufficient for visible controls.
        if event.type() in {
            QEvent.Type.Show,
            QEvent.Type.Polish,
        } and isinstance(watched, QWidget):
            self._busy = True
            try:
                translate_widget_tree(watched)
            finally:
                self._busy = False
        return False


def install_chinese_translator(app: QObject) -> ChineseTranslationFilter:
    """Install the default Chinese UI translator and return its filter."""

    translation_filter = ChineseTranslationFilter(app)
    app.installEventFilter(translation_filter)
    return translation_filter
