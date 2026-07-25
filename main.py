import os
import threading
import customtkinter as ctk
from customtkinter import filedialog
from moviepy import VideoFileClip
import proglog


# Настройка стиля интерфейса
ctk.set_appearance_mode("System")  # Подстраивается под тему Windows (Темная/Светлая)
ctk.set_default_color_theme("blue")  # Синяя цветовая схема акцентов


class AudioExtractorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Извлечение аудио из видео")
        self.geometry(
            "500x380"
        )  # Немного увеличил высоту окна, чтобы статус-бар не перекрывал кнопки
        self.resizable(False, False)

        # Переменная для хранения пути к видео
        self.video_path = ""

        # --- Интерфейс ---
        # Заголовок
        self.label_title = ctk.CTkLabel(
            self, text="Конвертер Видео в MP3", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.label_title.pack(padx=20, pady=20)

        # Кнопка выбора файла
        self.btn_select = ctk.CTkButton(
            self, text="Выбрать видеофайл", command=self.select_video, height=40
        )
        self.btn_select.pack(padx=20, pady=10)

        # Текст с выбранным файлом
        self.label_file = ctk.CTkLabel(
            self, text="Файл не выбран", text_color="gray", wraplength=450
        )
        self.label_file.pack(padx=20, pady=10)

        # Кнопка Сделать МР3 (изначально отключена)
        self.btn_convert = ctk.CTkButton(
            self,
            text="Конвертировать в MP3",
            command=self.start_conversion,
            state="disabled",
            fg_color="#2ecc71",
            hover_color="#27ae60",
            height=45,
        )
        self.btn_convert.pack(padx=20, pady=15)

        # Статус-бар внизу (УБРАН .pack() С КОНЦА СТРОКИ И ДОБАВЛЕН ФОН)
        self.label_status = ctk.CTkLabel(
            self,
            text=" Готов к работе",
            text_color="#2ecc71",
            fg_color="#202020",
            height=30,
            anchor="w",
        )
        # Прижимаем жестко к самому низу окна
        self.label_status.pack(side="bottom", fill="x")

    def select_video(self):
        # Открытие диалогового окна выбора файла
        filetypes = [("Видео файлы", "*.mp4 *.avi *.mkv *.mov *.flv *.webm")]
        path = filedialog.askopenfilename(title="Выберите видео", filetypes=filetypes)

        if path:
            self.video_path = path
            filename = os.path.basename(path)
            self.label_file.configure(text=f"Выбран: {filename}", text_color="white")
            self.btn_convert.configure(state="normal")

            # ОБНОВЛЯЕМ СТАТУС-БАР ПОСЛЕ ВЫБОРА ФАЙЛА
            self.label_status.configure(
                text=" Файл успешно загружен. Можно конвертировать.",
                text_color="#2ecc71",
            )

    def start_conversion(self):
        # Запуск конвертации в отдельном потоке, чтобы интерфейс не зависал во время работы
        self.btn_convert.configure(state="disabled", text="Обработка...")
        self.btn_select.configure(state="disabled")

        # ОБНОВЛЯЕМ СТАТУС-БАР ПЕРЕД НАЧАЛОМ КОНВЕРТАЦИИ
        self.label_status.configure(
            text=" Запущена конвертация... Пожалуйста, подождите.", text_color="#f1c40f"
        )

        threading.Thread(target=self.convert_logic, daemon=True).start()

    def convert_logic(self):
        from pathlib import Path  # Импортируем внутри метода для надежности

        try:
            # Автоматически находим путь к Рабочему столу текущего пользователя
            desktop_path = Path.home() / "Desktop"

            # Получаем имя исходного видеофайла без расширения
            name_without_ext = os.path.splitext(os.path.basename(self.video_path))[0]

            # Собираем итоговый путь: Рабочий стол / Имя_файла.mp3
            output_mp3 = str(desktop_path / f"{name_without_ext}.mp3")

            # Ваша логика работы с MoviePy
            video = VideoFileClip(self.video_path)
            audio = video.audio
            audio.write_audiofile(output_mp3, logger="bar")

            # Закрываем файлы, чтобы очистить память
            audio.close()
            video.close()

            # Успешное завершение
            self.label_status.configure(
                text=f"Готово! Файл сохранен на Рабочий стол", text_color="#2ecc71"
            )
        except Exception as e:
            self.label_status.configure(text=f"Ошибка: {str(e)}", text_color="#e74c3c")
        finally:
            # Возвращаем кнопки в рабочее состояние
            self.btn_convert.configure(state="normal", text="Конвертировать в MP3")
            self.btn_select.configure(state="normal")


if __name__ == "__main__":
    app = AudioExtractorApp()
    app.mainloop()
