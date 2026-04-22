import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "expenses.json"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("850x500")
        self.expenses = self.load_data()
        
        # Поля ввода
        fields = ttk.Frame(root)
        fields.pack(pady=5)
        ttk.Label(fields, text="Сумма:").grid(row=0, column=0)
        self.amount = ttk.Entry(fields, width=12)
        self.amount.grid(row=0, column=1, padx=5)
        
        ttk.Label(fields, text="Категория:").grid(row=0, column=2)
        self.category = ttk.Combobox(fields, values=["Еда","Транспорт","Развлечения","Другое"], width=12)
        self.category.grid(row=0, column=3, padx=5)
        
        ttk.Label(fields, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4)
        self.date = ttk.Entry(fields, width=12)
        self.date.grid(row=0, column=5, padx=5)
        
        ttk.Button(fields, text="Добавить", command=self.add).grid(row=0, column=6, padx=10)
        
        # Фильтры
        filters = ttk.Frame(root)
        filters.pack(pady=5)
        ttk.Label(filters, text="Фильтр категория:").grid(row=0, column=0)
        self.filter_cat = ttk.Combobox(filters, values=["Все","Еда","Транспорт","Развлечения","Другое"], width=10)
        self.filter_cat.grid(row=0, column=1, padx=5)
        self.filter_cat.set("Все")
        
        ttk.Label(filters, text="Дата от:").grid(row=0, column=2)
        self.date_from = ttk.Entry(filters, width=10)
        self.date_from.grid(row=0, column=3, padx=5)
        
        ttk.Label(filters, text="до:").grid(row=0, column=4)
        self.date_to = ttk.Entry(filters, width=10)
        self.date_to.grid(row=0, column=5, padx=5)
        
        ttk.Button(filters, text="Фильтр", command=self.refresh).grid(row=0, column=6, padx=10)
        
        # Сумма и таблица
        self.total_label = ttk.Label(root, text="Сумма за период: 0.00 руб", font=("Arial", 11, "bold"))
        self.total_label.pack(pady=5)
        
        self.tree = ttk.Treeview(root, columns=("ID","Дата","Категория","Сумма"), show="headings", height=15)
        for col, w in [("ID",40),("Дата",100),("Категория",100),("Сумма",100)]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w)
        self.tree.pack(padx=10, pady=5)
        
        ttk.Button(root, text="Удалить", command=self.delete).pack(pady=5)
        self.refresh()
    
    def load_data(self):
        return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else []
    
    def save(self):
        json.dump(self.expenses, open(DATA_FILE, "w"), indent=2)
    
    def add(self):
        try:
            amount = float(self.amount.get())
            if amount <= 0: raise ValueError
            cat = self.category.get()
            if not cat: raise ValueError
            date = self.date.get()
            datetime.strptime(date, "%Y-%m-%d")
            self.expenses.append({"id": len(self.expenses)+1, "amount": amount, "category": cat, "date": date})
            self.save()
            self.amount.delete(0, tk.END)
            self.date.delete(0, tk.END)
            self.refresh()
            messagebox.showinfo("Расход добавлен")
        except:
            messagebox.showerror("Сумма > 0, категория выбрана, дата ГГГГ-ММ-ДД")
    
    def delete(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Выберите запись")
        self.expenses = [e for e in self.expenses if e["id"] != int(self.tree.item(sel[0])["values"][0])]
        self.save()
        self.refresh()
    
    def refresh(self):
        # Фильтрация
        filtered = self.expenses[:]
        if self.filter_cat.get() != "Все":
            filtered = [e for e in filtered if e["category"] == self.filter_cat.get()]
        if self.date_from.get():
            filtered = [e for e in filtered if e["date"] >= self.date_from.get()]
        if self.date_to.get():
            filtered = [e for e in filtered if e["date"] <= self.date_to.get()]
        
        # Обновление таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        for e in filtered:
            self.tree.insert("", "end", values=(e["id"], e["date"], e["category"], f"{e['amount']:.2f}"))
        
        # Обновление суммы
        total = sum(e["amount"] for e in filtered)
        self.total_label.config(text=f"Сумма за период: {total:.2f} руб")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()