# SPDX-License-Identifier: GPL-2.0-or-later
import ssl
import certifi
import os

if ssl.get_default_verify_paths().cafile is None:
    os.environ['SSL_CERT_FILE'] = certifi.where()

import traceback

from PyQt5 import QtWidgets, QtCore
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QIcon

import json
import multiprocessing
import sys
from pathlib import Path

from main_window import MainWindow


# http://timlehr.com/python-exception-hooks-with-qt-message-box/
from util import init_logger


def show_exception_box(log_msg):
    if QtWidgets.QApplication.instance() is not None:
        errorbox = QtWidgets.QMessageBox()
        errorbox.setText(log_msg)
        errorbox.exec_()


class UncaughtHook(QtCore.QObject):
    _exception_caught = pyqtSignal(object)

    def __init__(self, *args, **kwargs):
        super(UncaughtHook, self).__init__(*args, **kwargs)

        # this registers the exception_hook() function as hook with the Python interpreter
        sys._excepthook = sys.excepthook
        sys.excepthook = self.exception_hook

        # connect signal to execute the message box function always on main thread
        self._exception_caught.connect(show_exception_box)

    def exception_hook(self, exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            # ignore keyboard interrupt to support console applications
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
        else:
            log_msg = '\n'.join([''.join(traceback.format_tb(exc_traceback)),
                                 '{0}: {1}'.format(exc_type.__name__, exc_value)])

            # trigger message box show
            self._exception_caught.emit(log_msg)
        sys._excepthook(exc_type, exc_value, exc_traceback)

class VialApplicationContext:
    def __init__(self):
        if getattr(sys, "frozen", False):
            self.resources = Path(sys._MEIPASS) / "resources"
            settings = self.resources / "base.json"
        else:
            self.resources = Path(__file__).resolve().parents[1] / "resources" / "base"
            settings = self.resources.parents[2] / "build" / "settings" / "base.json"

        self.build_settings = json.loads(settings.read_text(encoding="utf-8"))
        self.app = QtWidgets.QApplication(sys.argv)
        self.app.setApplicationName(self.build_settings["app_name"])
        self.app.setOrganizationDomain("vial.today")
        self.app.setApplicationVersion(self.build_settings["version"])
        if getattr(sys, "frozen", False):
            icon = self.resources / "256.png"
        else:
            icon_dir = "mac" if sys.platform == "darwin" else "linux"
            icon = self.resources.parents[1] / "icons" / icon_dir / "256.png"
        self.app.setWindowIcon(QIcon(str(icon)))

    def get_resource(self, name):
        return str(self.resources / name)


if __name__ == '__main__':
    multiprocessing.freeze_support()
    if len(sys.argv) == 2 and sys.argv[1] == "--linux-recorder":
        from linux_keystroke_recorder import linux_keystroke_recorder

        linux_keystroke_recorder()
    else:
        appctxt = VialApplicationContext()       # 1. Instantiate ApplicationContext
        init_logger()
        qt_exception_hook = UncaughtHook()
        window = MainWindow(appctxt)
        window.show()
        exit_code = appctxt.app.exec_()      # 2. Invoke appctxt.app.exec_()
        sys.exit(exit_code)
