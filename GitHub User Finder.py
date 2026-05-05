import tkinter as tk
from tkinter import messagebox
import json
import os
import urllib.request
import urllib.error

def load_favorites():
    """Загрузить избранных из файла"""
    if os.path.exists("favorites.json"):
        with open("favorites.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_favorites(favorites):
    """Сохранить избранных в файл"""
    with open("favorites.json", "w", encoding="utf-8") as f:
        json.dump(favorites, f, ensure_ascii=False, indent=2)

def search():
    """Поиск пользователей"""
    username = entry.get().strip()
    
    # ПРОВЕРКА: поле не должно быть пустым
    if username == "":
        messagebox.showwarning("Ошибка", "Введите имя пользователя!")
        return
    
    # Очищаем список
    results_listbox.delete(0, tk.END)
    current_users.clear()
    
    status_label.config(text="Ищем...")
    
    try:
        # Ищем пользователей
        url = f"https://api.github.com/search/users?q={username}"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
        
        users = data.get("items", [])
        
        if not users:
            status_label.config(text="Ничего не найдено")
            messagebox.showinfo("Результат", "Пользователь не найден")
            return
        
        # Загружаем информацию о каждом
        for user in users[:10]:  # Только первых 10
            try:
                # Получаем детали
                user_url = f"https://api.github.com/users/{user['login']}"
                with urllib.request.urlopen(user_url) as response:
                    user_data = json.loads(response.read().decode())
                
                # Сохраняем данные
                current_users.append({
                    "login": user_data["login"],
                    "name": user_data.get("name", "Нет имени"),
                    "followers": user_data.get("followers", 0),
                    "repos": user_data.get("public_repos", 0),
                    "url": user_data["html_url"]
                })
                
                # Добавляем в список
                display = f"{user_data['login']}"
                if user_data.get("name"):
                    display += f" - {user_data['name']}"
                results_listbox.insert(tk.END, display)
            except:
                continue
        
        status_label.config(text=f"Найдено {len(current_users)} пользователей")
        
    except urllib.error.URLError:
        status_label.config(text="Ошибка соединения")
        messagebox.showerror("Ошибка", "Проверьте интернет")
    except Exception as e:
        status_label.config(text="Ошибка")
        messagebox.showerror("Ошибка", f"Что-то пошло не так: {str(e)}")

def add_to_favorites():
    """Добавить в избранное"""
    selection = results_listbox.curselection()
    if not selection:
        return
    
    index = selection[0]
    user = current_users[index]
    
    # Проверяем, есть ли уже
    for fav in favorites:
        if fav["login"] == user["login"]:
            messagebox.showinfo("Информация", "Уже в избранном!")
            return
    
    # Добавляем
    favorites.append(user)
    save_favorites(favorites)
    update_favorites_list()
    
    status_label.config(text=f"Добавлен {user['login']}")

def remove_from_favorites():
    """Удалить из избранного"""
    selection = fav_listbox.curselection()
    if not selection:
        return
    
    index = selection[0]
    user = favorites[index]
    
    favorites.pop(index)
    save_favorites(favorites)
    update_favorites_list()
    
    status_label.config(text=f"Удален {user['login']}")

def update_favorites_list():
    """Обновить список избранных"""
    fav_listbox.delete(0, tk.END)
    
    for fav in favorites:
        display = f"{fav['login']}"
        if fav['name'] != "Нет имени":
            display += f" - {fav['name']}"
        display += f" (⭐{fav['followers']})"
        fav_listbox.insert(tk.END, display)

def show_profile():
    """Показать профиль выбранного пользователя"""
    selection = results_listbox.curselection()
    if not selection:
        return
    
    index = selection[0]
    user = current_users[index]
    
    # Создаем новое окно
    profile_win = tk.Toplevel()
    profile_win.title(f"Профиль: {user['login']}")
    profile_win.geometry("400x350")
    
    tk.Label(profile_win, text=f"Логин: {user['login']}", font=("Arial", 14, "bold")).pack(pady=10)
    tk.Label(profile_win, text=f"Имя: {user['name']}", font=("Arial", 12)).pack(pady=5)
    tk.Label(profile_win, text=f"Подписчики: {user['followers']}", font=("Arial", 11)).pack(pady=5)
    tk.Label(profile_win, text=f"Репозитории: {user['repos']}", font=("Arial", 11)).pack(pady=5)
    
    # Ссылка
    link = tk.Label(profile_win, text="Открыть на GitHub", fg="blue", cursor="hand2")
    link.pack(pady=10)
    
    def open_github():
        import webbrowser
        webbrowser.open(user['url'])
    
    link.bind("<Button-1>", lambda e: open_github())
    
    tk.Button(profile_win, text="Закрыть", command=profile_win.destroy).pack(pady=10)

# ========== СОЗДАЕМ ОКНО ==========
window = tk.Tk()
window.title("GitHub User Finder")
window.geometry("850x600")

# Данные
favorites = load_favorites()
current_users = []

# ========== ВЕРХНЯЯ ПАНЕЛЬ ==========
top_frame = tk.Frame(window)
top_frame.pack(pady=10)

tk.Label(top_frame, text="Поиск:").pack(side=tk.LEFT, padx=5)
entry = tk.Entry(top_frame, width=40)
entry.pack(side=tk.LEFT, padx=5)
entry.bind("<Return>", lambda e: search())

search_btn = tk.Button(top_frame, text="Найти", command=search)
search_btn.pack(side=tk.LEFT, padx=5)

# ========== СРЕДНЯЯ ЧАСТЬ (ДВА СПИСКА) ==========
middle_frame = tk.Frame(window)
middle_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# ЛЕВЫЙ СПИСОК - результаты
left_frame = tk.LabelFrame(middle_frame, text="Результаты поиска")
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

results_listbox = tk.Listbox(left_frame, height=20)
results_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Кнопки для левого списка
left_buttons = tk.Frame(left_frame)
left_buttons.pack(fill=tk.X, padx=5, pady=5)

add_btn = tk.Button(left_buttons, text="Добавить в избранное", command=add_to_favorites)
add_btn.pack(side=tk.LEFT, padx=5)

profile_btn = tk.Button(left_buttons, text="Просмотр профиля", command=show_profile)
profile_btn.pack(side=tk.LEFT, padx=5)

# ПРАВЫЙ СПИСОК - избранное
right_frame = tk.LabelFrame(middle_frame, text="Избранное")
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

fav_listbox = tk.Listbox(right_frame, height=20)
fav_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Кнопки для правого списка
right_buttons = tk.Frame(right_frame)
right_buttons.pack(fill=tk.X, padx=5, pady=5)

remove_btn = tk.Button(right_buttons, text="Удалить из избранного", command=remove_from_favorites)
remove_btn.pack(side=tk.LEFT, padx=5)

# ========== СТАТУС ==========
status_label = tk.Label(window, text="Готов", relief=tk.SUNKEN, anchor=tk.W)
status_label.pack(side=tk.BOTTOM, fill=tk.X)

# Загружаем избранных при старте
update_favorites_list()

# ========== ЗАПУСК ==========
window.mainloop()