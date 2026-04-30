import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("900x600")
        
        # Файл для хранения данных
        self.data_file = "movies.json"
        
        # Загрузка данных
        self.movies = self.load_movies()
        
        # Создание интерфейса
        self.create_input_frame()
        self.create_filter_frame()
        self.create_table_frame()
        self.create_status_bar()
        
        # Обновление таблицы
        self.refresh_table()
        self.update_genre_filter()
    
    def create_input_frame(self):
        """Создание формы для ввода данных"""
        input_frame = tk.LabelFrame(self.root, text="Добавление фильма", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Поля ввода
        tk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5)
        self.title_entry = tk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky="w", padx=5)
        self.genre_entry = tk.Entry(input_frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(input_frame, text="Год выпуска:").grid(row=1, column=0, sticky="w", padx=5)
        self.year_entry = tk.Entry(input_frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w", padx=5)
        self.rating_entry = tk.Entry(input_frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # Кнопка добавления
        self.add_button = tk.Button(input_frame, text="Добавить фильм", command=self.add_movie,
                                   bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.add_button.grid(row=0, column=4, rowspan=2, padx=20, pady=5)
        
        # Кнопка удаления выбранного фильма
        self.delete_button = tk.Button(input_frame, text="Удалить выбранный", command=self.delete_movie,
                                      bg="#f44336", fg="white", font=("Arial", 10, "bold"))
        self.delete_button.grid(row=0, column=5, rowspan=2, padx=10, pady=5)
    
    def create_filter_frame(self):
        """Создание фильтров"""
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по жанру
        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, padx=5)
        self.genre_filter = ttk.Combobox(filter_frame, width=20)
        self.genre_filter.grid(row=0, column=1, padx=5)
        self.genre_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())
        
        # Кнопка сброса фильтра жанра
        self.clear_genre_btn = tk.Button(filter_frame, text="Очистить", command=self.clear_genre_filter,
                                        bg="#FF9800", fg="white")
        self.clear_genre_btn.grid(row=0, column=2, padx=5)
        
        # Фильтр по году
        tk.Label(filter_frame, text="Год выпуска:").grid(row=0, column=3, padx=5)
        self.year_filter = tk.Entry(filter_frame, width=10)
        self.year_filter.grid(row=0, column=4, padx=5)
        self.year_filter.bind("<KeyRelease>", lambda e: self.refresh_table())
        
        # Кнопка сброса фильтра года
        self.clear_year_btn = tk.Button(filter_frame, text="Очистить", command=self.clear_year_filter,
                                       bg="#FF9800", fg="white")
        self.clear_year_btn.grid(row=0, column=5, padx=5)
        
        # Кнопка сброса всех фильтров
        self.clear_all_btn = tk.Button(filter_frame, text="Сбросить все фильтры", command=self.clear_all_filters,
                                      bg="#2196F3", fg="white")
        self.clear_all_btn.grid(row=0, column=6, padx=20)
    
    def create_table_frame(self):
        """Создание таблицы для отображения фильмов"""
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        
        columns = ("ID", "Название", "Жанр", "Год", "Рейтинг")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Название", text="Название")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Год", text="Год")
        self.tree.heading("Рейтинг", text="Рейтинг")
        
        self.tree.column("ID", width=50)
        self.tree.column("Название", width=250)
        self.tree.column("Жанр", width=150)
        self.tree.column("Год", width=100)
        self.tree.column("Рейтинг", width=100)
        
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_status_bar(self):
        """Создание статусной строки"""
        self.status_bar = tk.Label(self.root, text="Готово", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_movies(self):
        """Загрузка фильмов из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_movies(self):
        """Сохранение фильмов в JSON файл"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)
        self.update_status(f"Сохранено {len(self.movies)} фильмов")
    
    def add_movie(self):
        """Добавление нового фильма"""
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()
        
        # Проверка на заполнение полей
        if not all([title, genre, year, rating]):
            messagebox.showerror("Ошибка", "Пожалуйста, заполните все поля!")
            return
        
        
        try:
            year_int = int(year)
            current_year = datetime.now().year
            if year_int < 1888 or year_int > current_year:
                messagebox.showerror("Ошибка", f"Год должен быть между 1888 и {current_year}!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
            return
        
        
        try:
            rating_float = float(rating)
            if rating_float < 0 or rating_float > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return
        
        # Добавление фильма
        movie = {
            "id": len(self.movies) + 1,
            "title": title,
            "genre": genre,
            "year": year_int,
            "rating": rating_float
        }
        
        self.movies.append(movie)
        self.save_movies()
        
        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)
        
        # Обновление интерфейса
        self.update_genre_filter()
        self.refresh_table()
        
        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен!")
    
    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите фильм для удаления!")
            return
        
        
        item = self.tree.item(selected[0])
        movie_id = item['values'][0]
        
        # Поиск и удаление фильма
        for i, movie in enumerate(self.movies):
            if movie['id'] == movie_id:
                title = movie['title']
                if messagebox.askyesno("Подтверждение", f"Удалить фильм '{title}'?"):
                    del self.movies[i]
                    self.save_movies()
                    self.update_genre_filter()
                    self.refresh_table()
                    messagebox.showinfo("Успех", f"Фильм '{title}' удален!")
                break
    
    def refresh_table(self):
        """Обновление таблицы с учетом фильтров"""
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Получение фильтров
        genre_filter = self.genre_filter.get()
        year_filter = self.year_filter.get()
        
        # Фильтрация фильмов
        filtered_movies = self.movies
        
        if genre_filter and genre_filter != "Все жанры":
            filtered_movies = [m for m in filtered_movies if m['genre'] == genre_filter]
        
        if year_filter:
            try:
                year_int = int(year_filter)
                filtered_movies = [m for m in filtered_movies if m['year'] == year_int]
            except:
                pass
        
        # Отображение фильмов
        for movie in filtered_movies:
            self.tree.insert("", "end", values=(
                movie['id'],
                movie['title'],
                movie['genre'],
                movie['year'],
                f"{movie['rating']:.1f}"
            ))
        
        self.update_status(f"Показано {len(filtered_movies)} из {len(self.movies)} фильмов")
    
    def update_genre_filter(self):
        """Обновление списка жанров в фильтре"""
        genres = sorted(set([movie['genre'] for movie in self.movies]))
        self.genre_filter['values'] = ["Все жанры"] + genres
        if not self.genre_filter.get():
            self.genre_filter.set("Все жанры")
    
    def clear_genre_filter(self):
        """Очистка фильтра по жанру"""
        self.genre_filter.set("Все жанры")
        self.refresh_table()
    
    def clear_year_filter(self):
        """Очистка фильтра по году"""
        self.year_filter.delete(0, tk.END)
        self.refresh_table()
    
    def clear_all_filters(self):
        """Сброс всех фильтров"""
        self.clear_genre_filter()
        self.clear_year_filter()
    
    def update_status(self, message):
        """Обновление статусной строки"""
        self.status_bar.config(text=message)

def main():
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()

if __name__ == "__main__":
    main()