import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class WeatherDiary:
    def __init__(self, master):
        self.master = master
        self.master.title("Weather Diary")
        self.records = []

        self.create_widgets()
        self.load_records()

    def create_widgets(self):
        # Ввод данных
        self.frame_input = ttk.Frame(self.master)
        self.frame_input.pack(padx=10, pady=10, fill='x')

        ttk.Label(self.frame_input, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky='w')
        self.date_entry = ttk.Entry(self.frame_input)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.frame_input, text="Температура (°C):").grid(row=1, column=0, sticky='w')
        self.temp_entry = ttk.Entry(self.frame_input)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.frame_input, text="Описание погоды:").grid(row=2, column=0, sticky='w')
        self.desc_entry = ttk.Entry(self.frame_input)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.frame_input, text="Осадки:").grid(row=3, column=0, sticky='w')
        self.rain_var = tk.BooleanVar()
        ttk.Radiobutton(self.frame_input, text="Да", variable=self.rain_var, value=True).grid(row=3, column=1, sticky='w')
        ttk.Radiobutton(self.frame_input, text="Нет", variable=self.rain_var, value=False).grid(row=3, column=2, sticky='w')

        # Кнопка добавления
        self.btn_add = ttk.Button(self.master, text="Добавить запись", command=self.add_record)
        self.btn_add.pack(pady=5)

        # Таблица/Дерево для отображения
        self.tree = ttk.Treeview(self.master, columns=('date', 'temp', 'desc', 'rain'), show='headings')
        self.tree.heading('date', text='Дата')
        self.tree.heading('temp', text='Температура')
        self.tree.heading('desc', text='Описание')
        self.tree.heading('rain', text='Осадки')
        self.tree.pack(padx=10, pady=10, fill='both', expand=True)

        # Фильтр
        self.frame_filter = ttk.Frame(self.master)
        self.frame_filter.pack(padx=10, pady=5, fill='x')

        ttk.Label(self.frame_filter, text="Фильтр по дате (ГГГГ-ММ-ДД):").grid(row=0, column=0)
        self.filter_date_entry = ttk.Entry(self.frame_filter)
        self.filter_date_entry.grid(row=0, column=1, padx=5)

        ttk.Label(self.frame_filter, text="Мин. температура:").grid(row=0, column=2)
        self.filter_temp_entry = ttk.Entry(self.frame_filter)
        self.filter_temp_entry.grid(row=0, column=3, padx=5)

        ttk.Button(self.frame_filter, text="Фильтровать", command=self.filter_records).grid(row=0, column=4, padx=5)
        ttk.Button(self.frame_filter, text="Сбросить фильтры", command=self.load_records).grid(row=0, column=5, padx=5)

        # Меню
        self.menu = tk.Menu(self.master)
        self.master.config(menu=self.menu)
        file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label='Файл', menu=file_menu)
        file_menu.add_command(label='Сохранить', command=self.save_records)
        file_menu.add_command(label='Загрузить', command=self.load_records)
        file_menu.add_separator()
        file_menu.add_command(label='Выход', command=self.master.destroy)

    def add_record(self):
        date_str = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        desc = self.desc_entry.get().strip()
        rain = self.rain_var.get()

        # Валидация
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный формат даты. Используйте ГГГГ-ММ-ДД.")
            return
        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом.")
            return
        if not desc:
            messagebox.showerror("Ошибка", "Описание погоды не должно быть пустым.")
            return

        record = {
            'date': date_str,
            'temp': temp,
            'desc': desc,
            'rain': rain
        }
        self.records.append(record)
        self.insert_record(record)
        self.clear_input()

    def insert_record(self, record):
        self.tree.insert('', 'end', values=(
            record['date'],
            record['temp'],
            record['desc'],
            'Да' if record['rain'] else 'Нет'
        ))

    def clear_input(self):
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.rain_var.set(False)

    def save_records(self):
        try:
            with open('records.json', 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Успех", "Данные сохранены.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка сохранения: {e}")

    def load_records(self):
        self.records = []
        self.tree.delete(*self.tree.get_children())
        try:
            with open('records.json', 'r', encoding='utf-8') as f:
                self.records = json.load(f)
            for rec in self.records:
                self.insert_record(rec)
        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Некорректный формат файла records.json.")

    def filter_records(self):
        date_filter = self.filter_date_entry.get().strip()
        temp_filter = self.filter_temp_entry.get().strip()

        self.tree.delete(*self.tree.get_children())

        filtered = self.records
        if date_filter:
            try:
                datetime.strptime(date_filter, '%Y-%m-%d')
                filtered = [rec for rec in filtered if rec['date'] == date_filter]
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректный формат даты для фильтра.")
                return
        if temp_filter:
            try:
                temp_thresh = float(temp_filter)
                filtered = [rec for rec in filtered if rec['temp'] >= temp_thresh]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура должна быть числом для фильтра.")
                return

        for rec in filtered:
            self.insert_record(rec)

if __name__ == '__main__':
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()