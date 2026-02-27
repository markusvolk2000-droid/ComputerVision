import cv2
import sys
import tkinter as tk
from tkinter import messagebox

class VideoApp:
    def __init__(self, video_source):
        self.video_source = video_source
        self.cap = None
        self.rectangles = []  # Список для хранения координат прямоугольников
        self.window_name = "Video Player"
        
        # Инициализация захвата видео
        self.open_video_source()
        
        # Создание tkinter окна для кнопки выхода
        self.root = tk.Tk()
        self.root.title("Управление")
        self.root.geometry("200x100")
        
        # Кнопка выхода
        self.quit_button = tk.Button(
            self.root, 
            text="Выйти (Q)", 
            command=self.quit_application,
            bg="red",
            fg="white",
            padx=10,
            pady=5
        )
        self.quit_button.pack(pady=20)
        
        # Обработчик закрытия окна tkinter
        self.root.protocol("WM_DELETE_WINDOW", self.quit_application)
        
    def open_video_source(self):
        """Открытие источника видео (камера или файл)"""
        try:
            # Попытка преобразовать в int (номер камеры)
            self.video_source = int(self.video_source)
            self.cap = cv2.VideoCapture(self.video_source)
        except ValueError:
            # Если не число, то это путь к файлу
            self.cap = cv2.VideoCapture(self.video_source)
        
        if not self.cap.isOpened():
            messagebox.showerror("Ошибка", "Не удалось открыть источник видео!")
            sys.exit(1)
    
    def mouse_callback(self, event, x, y, flags, param):
        """Обработчик событий мыши"""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Добавляем прямоугольник в список (размер 30x30 пикселей)
            rect_size = 30
            rect = (x - rect_size//2, y - rect_size//2, 
                   x + rect_size//2, y + rect_size//2)
            self.rectangles.append(rect)
            print(f"Клик мыши: ({x}, {y})")
    
    def draw_rectangles(self, frame):
        """Отрисовка всех сохраненных прямоугольников"""
        for rect in self.rectangles:
            x1, y1, x2, y2 = rect
            # Рисуем красный прямоугольник толщиной 2 пикселя
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        return frame
    
    def clear_rectangles(self):
        """Очистка всех прямоугольников"""
        self.rectangles = []
        print("Все отмеченные точки сброшены")
    
    def quit_application(self):
        """Завершение приложения"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()
        print("Приложение завершено")
        sys.exit(0)
    
    def run(self):
        """Основной цикл программы"""
        # Установка обработчика мыши
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)
        
        print("\nУправление:")
        print("  Левая кнопка мыши - отметить точку")
        print("  Клавиша 'C' - сбросить все точки")
        print("  Клавиша 'Q' - выйти из приложения")
        print("  Кнопка в окне tkinter - выйти из приложения\n")
        
        while True:
            ret, frame = self.cap.read()
            
            if not ret:
                # Если видео закончилось (для файла), начинаем сначала
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
                if not ret:
                    break
            
            # Отрисовка прямоугольников
            frame = self.draw_rectangles(frame)
            
            # Добавление информации о количестве точек
            info_text = f"Точек: {len(self.rectangles)}"
            cv2.putText(frame, info_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Отображение кадра
            cv2.imshow(self.window_name, frame)
            
            # Обработка нажатий клавиш
            key = cv2.waitKey(30) & 0xFF
            
            if key == ord('q') or key == ord('Q'):
                self.quit_application()
            elif key == ord('c') or key == ord('C'):
                self.clear_rectangles()
            
            # Обновление tkinter окна
            self.root.update_idletasks()
            self.root.update()
        
        # Освобождение ресурсов
        self.cap.release()
        cv2.destroyAllWindows()


def main():
    """Точка входа в программу"""
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python video_app.py <номер_камеры>  - для веб-камеры")
        print("  python video_app.py <путь_к_файлу>  - для видео файла")
        print("\nПримеры:")
        print("  python video_app.py 0              - первая камера")
        print("  python video_app.py video.mp4      - видео файл")
        sys.exit(1)
    
    video_source = sys.argv[1]
    app = VideoApp(video_source)
    app.run()


if __name__ == "__main__":
    main()