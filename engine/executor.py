import json
import time
import pyautogui
import pyperclip
import subprocess
import logging
import win32gui
import win32con
from datetime import datetime
from pathlib import Path

class TaskExecutor:
    def __init__(self, config_path: str):
        with open(config_path, encoding='utf-8') as f:
            self.config = json.load(f)
        self.logger = self._setup_logger()
        self.output_dir = Path("outputs") / datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _setup_logger(self):
        logger = logging.getLogger(self.config["name"])
        logger.setLevel(logging.INFO)
        Path("logs").mkdir(exist_ok=True)
        handler = logging.FileHandler(
            f"logs/{self.config['name'].replace(' ', '_')}.log",
            encoding='utf-8'
        )
        handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
        logger.addHandler(handler)
        return logger

    def run(self):
        self.logger.info("开始执行任务")
        for idx, step in enumerate(self.config["steps"], 1):
            self.logger.info(f"步骤 {idx}: {step}")
            self._execute(step)
        self.logger.info("任务完成")

    def _execute(self, step):
        stype = step["type"]
        if stype == "launch_app":
            self._launch_app(step["app"], step.get("wait", 15))
        elif stype == "hotkey":
            self._hotkey(step["keys"], step.get("wait", 1))
        elif stype == "click":
            self._click(step["image"], step.get("wait", 1))
        elif stype == "input":
            self._input(step["text"])
        elif stype == "wait":
            time.sleep(step["seconds"])
        elif stype == "screenshot":
            self._screenshot(step["name"])
        else:
            raise ValueError(f"未知步骤类型: {stype}")

    # ---------- 启动并置顶 ----------
    def _launch_app(self, app_name, wait_sec):
        if app_name == "电投壹":
            exe_path = r"C:\Program Files (x86)\WXWorkLocal\WXWorkLocal.exe"
            subprocess.Popen([exe_path])
            self.logger.info("已启动 电投壹")
            time.sleep(wait_sec)
            self._ensure_foreground("电投壹")
        else:
            raise ValueError(f"暂不支持的启动应用: {app_name}")

    def _ensure_foreground(self, title_part="电投壹"):
        def enum_cb(hwnd, _):
            if title_part.lower() not in win32gui.GetWindowText(hwnd).lower():
                return True
            # 先恢复窗口（防最小化）
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            # 置顶并设为前台
            win32gui.SetWindowPos(
                hwnd,
                win32con.HWND_TOPMOST,   # 置顶
                0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW
            )
            # 再取消最置顶，保留前台
            win32gui.SetWindowPos(
                hwnd,
                win32con.HWND_NOTOPMOST,
                0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW
            )
            return True
        win32gui.EnumWindows(enum_cb, None)
        self.logger.info(f"已将 {title_part} 置顶")

    # ---------- 通用操作 ----------
    def _hotkey(self, keys, wait):
        pyautogui.hotkey(*keys)
        time.sleep(wait)

    def _click(self, image_name, wait):
        path = Path("assets/images") / image_name
        location = pyautogui.locateCenterOnScreen(str(path), confidence=0.8)
        if not location:
            raise FileNotFoundError(f"找不到图片: {image_name}")
        pyautogui.click(location)
        time.sleep(wait)

    def _input(self, text):
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)

    def _screenshot(self, name):
        file_path = self.output_dir / f"{name}.png"
        pyautogui.screenshot(str(file_path))
        self.logger.info(f"截图保存: {file_path}")