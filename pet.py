import sys
import random
import os
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QMenu)
from PySide6.QtGui import QMovie, QAction
from PySide6.QtCore import Qt, QTimer, QPoint

class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()
        # 无边框、置顶、透明窗口
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        # 素材文件夹
        self.res_folder = "pet_res"
        self.pet_gif_list = self.load_all_gif()
        if not self.pet_gif_list:
            raise FileNotFoundError(f"请在程序同级目录创建 {self.res_folder} 并放入透明GIF素材！")

        self.current_pet_idx = 0

        # GIF显示图层
        self.pet_label = QLabel(self)
        self.movie = QMovie(self.pet_gif_list[self.current_pet_idx])
        self.pet_label.setMovie(self.movie)
        self.movie.start()
        self.resize(self.movie.currentImage().size())

        # 拖拽变量
        self.drag_flag = False
        self.drag_start_pos = QPoint()

        # 自动移动定时器
        self.move_timer = QTimer()
        self.move_timer.timeout.connect(self.random_move)
        self.move_timer.start(3000)

        self.is_hover = False

    def load_all_gif(self):
        gif_paths = []
        folder_path = os.path.join(os.getcwd(), self.res_folder)
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
        for file in os.listdir(folder_path):
            if file.lower().endswith(".gif"):
                full_path = os.path.join(folder_path, file)
                gif_paths.append(full_path)
        return gif_paths

    def enterEvent(self, event):
        self.is_hover = True
        self.move_timer.stop()

    def leaveEvent(self, event):
        self.is_hover = False
        self.move_timer.start(3000)

    def paintEvent(self, event):
        pass

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_flag = True
            global_pos = event.globalPosition().toPoint()
            self.drag_start_pos = global_pos - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self.drag_flag:
            global_pos = event.globalPosition().toPoint()
            self.move(global_pos - self.drag_start_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_flag = False

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        act_chat = QAction("聊天", self)
        act_switch = QAction("切换", self)
        act_exit = QAction("退出", self)

        act_chat.triggered.connect(self.chat_func)
        act_switch.triggered.connect(self.switch_pet)
        # 绑定自定义关闭函数，而非直接self.close()
        act_exit.triggered.connect(self.safe_quit)

        menu.addAction(act_chat)
        menu.addAction(act_switch)
        menu.addAction(act_exit)
        menu.exec(event.globalPos())

    def chat_func(self):
        pass

    def switch_pet(self):
        self.current_pet_idx = (self.current_pet_idx + 1) % len(self.pet_gif_list)
        self.movie.stop()
        self.movie = QMovie(self.pet_gif_list[self.current_pet_idx])
        self.pet_label.setMovie(self.movie)
        self.movie.start()
        self.resize(self.movie.currentImage().size())

    def random_move(self):
        current_x = self.x()
        current_y = self.y()
        offset_x = random.randint(-60, 60)
        new_x = current_x + offset_x

        screen_width = QApplication.primaryScreen().size().width()
        new_x = max(0, min(new_x, screen_width - self.width()))
        self.move(new_x, current_y)

    def safe_quit(self):
        """统一安全退出入口"""
        self.close()

    def closeEvent(self, event):
        # 核心：释放所有资源，彻底终止程序
        # 1. 停止定时器
        self.move_timer.stop()
        # 2. 停止GIF动画
        self.movie.stop()
        # 3. 接受关闭事件
        event.accept()
        # 4. 退出Qt应用循环
        QApplication.instance().quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    try:
        pet = DesktopPet()
        pet.show()
        sys.exit(app.exec())
    except FileNotFoundError as e:
        print(e)
        input("按回车关闭窗口...")
