import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

FAV_FILE = "favorites.json"

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("800x550")

        self.users = []
        self.favorites = []

        self.create_widgets()
        self.load_favorites()

    def create_widgets(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)

        tk.Label(top_frame, text="Введите имя пользователя:").pack(side="left")

        self.search_entry = tk.Entry(top_frame, width=30)
        self.search_entry.pack(side="left", padx=5)

        tk.Button(top_frame, text="Поиск", command=self.search_users).pack(side="left")

        self.tree = ttk.Treeview(self.root, columns=("login", "url"), show="headings")
        self.tree.heading("login", text="Логин")
        self.tree.heading("url", text="Профиль")

        self.tree.column("login", width=150)
        self.tree.column("url", width=450)

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Button(self.root, text="Добавить в избранное", command=self.add_to_favorites).pack(pady=5)

        tk.Label(self.root, text="Избранные пользователи:", font=("Arial", 12, "bold")).pack()

        self.fav_listbox = tk.Listbox(self.root)
        self.fav_listbox.pack(fill="both", expand=True, padx=10, pady=5)

    def search_users(self):
        query = self.search_entry.get().strip()

        if not query:
            messagebox.showerror("Ошибка", "Поле поиска не должно быть пустым.")
            return

        url = f"https://api.github.com/search/users?q={query}"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            self.users = data.get("items", [])
            self.update_table()

        except requests.exceptions.RequestException:
            messagebox.showerror("Ошибка", "Ошибка подключения к GitHub API.")

    def update_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        for user in self.users:
            self.tree.insert("", "end", values=(user["login"], user["html_url"]))

    def add_to_favorites(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя.")
            return

        item = self.tree.item(selected[0])
        login = item["values"][0]

        if login not in self.favorites:
            self.favorites.append(login)
            self.update_favorites()
            self.save_favorites()

    def update_favorites(self):
        self.fav_listbox.delete(0, tk.END)
        for user in self.favorites:
            self.fav_listbox.insert(tk.END, user)

    def save_favorites(self):
        with open(FAV_FILE, "w") as f:
            json.dump(self.favorites, f)

    def load_favorites(self):
        if os.path.exists(FAV_FILE):
            with open(FAV_FILE, "r") as f:
                self.favorites = json.load(f)
            self.update_favorites()


if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()
