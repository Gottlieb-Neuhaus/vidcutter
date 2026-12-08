"""Smoke-test the installed GUI with a synthetic video under Xvfb."""
import pathlib
import sys
import time
import traceback

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QSurfaceFormat, QGuiApplication
from PyQt5.QtWidgets import QApplication, QMessageBox
import vidcutter
from vidcutter.__main__ import MainWindow

source = pathlib.Path(sys.argv[1]).resolve()
assert source.is_file(), source
assert pathlib.Path(vidcutter.__file__).is_relative_to("/usr/lib/vidcutter"), vidcutter.__file__
sys.argv = [sys.argv[0]]
QGuiApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
QGuiApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)
fmt = QSurfaceFormat()
fmt.setDepthBufferSize(24)
QSurfaceFormat.setDefaultFormat(fmt)
app = QApplication(sys.argv)
app.setApplicationName(vidcutter.__appname__)
app.setApplicationVersion(vidcutter.__version__)
app.setDesktopFileName(vidcutter.__desktopid__)
app.setOrganizationDomain(vidcutter.__domain__)
window = MainWindow()
window.stylename = app.style().objectName().lower()
app.aboutToQuit.connect(MainWindow.cleanup)
started = time.monotonic()
first_position = None
playing = False
passed = False

def fail(message):
    print(message, file=sys.stderr, flush=True)
    app.exit(1)

def check():
    global first_position, playing, passed
    try:
        if any(isinstance(w, QMessageBox) and w.isVisible() for w in app.topLevelWidgets()):
            fail("Unexpected modal message during graphical playback")
            return
        if time.monotonic() - started > 35:
            fail("Timed out waiting for rendered video and advancing playback")
            return
        cutter = window.cutter
        widget = cutter.mpvWidget
        if not cutter.mediaAvailable or not widget.isValid() or widget.opengl is None or cutter.seekSlider.maximum() < 5000:
            return
        try:
            pos = widget.property("time-pos")
        except widget.mpvError:
            return
        if pos is None:
            return
        if not playing:
            widget.property("mute", True)
            widget.property("pause", False)
            first_position = pos
            playing = True
            return
        if pos - first_position < 0.5:
            return
        frame = widget.grabFramebuffer()
        assert not frame.isNull(), "OpenGL framebuffer is empty"
        frame.save(str(source.parent / "playback-frame.png"))
        print(f"Installed GUI playback passed: position={pos:.2f}, framebuffer={frame.width()}x{frame.height()}", flush=True)
        passed = True
        timer.stop()
        window.close()
    except Exception:
        traceback.print_exc()
        fail("Graphical smoke test failed")

timer = QTimer()
timer.timeout.connect(check)
timer.start(200)
QTimer.singleShot(0, lambda: window.file_opener(str(source)))
result = app.exec_()
sys.exit(0 if passed and result == 0 else 1)
