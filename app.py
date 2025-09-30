"""
GUI приложение для системы бронирования
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, time, datetime
import backend


class BookingSystemApp:
    """Главное окно приложения"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Mini Booking System")
        self.root.geometry("1000x700")
        
        # Создаем notebook для вкладок
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Создаем вкладки
        self.create_users_tab()
        self.create_tables_tab()
        self.create_bookings_tab()
        
        # Обновляем данные при запуске
        self.refresh_all_data()
    
    def create_users_tab(self):
        """Создание вкладки для управления пользователями"""
        users_frame = ttk.Frame(self.notebook)
        self.notebook.add(users_frame, text="Пользователи")
        
        # Левая панель - форма
        form_frame = ttk.LabelFrame(users_frame, text="Добавить/Редактировать пользователя")
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Поля формы
        ttk.Label(form_frame, text="Email:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.user_email = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.user_email, width=30).grid(row=0, column=1, pady=5)
        
        ttk.Label(form_frame, text="Имя:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.user_first_name = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.user_first_name, width=30).grid(row=1, column=1, pady=5)
        
        ttk.Label(form_frame, text="Фамилия:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.user_last_name = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.user_last_name, width=30).grid(row=2, column=1, pady=5)
        
        ttk.Label(form_frame, text="Роль:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.user_role = tk.StringVar(value="customer")
        role_combo = ttk.Combobox(form_frame, textvariable=self.user_role, 
                                 values=["customer", "admin", "manager"], state="readonly")
        role_combo.grid(row=3, column=1, pady=5)
        
        ttk.Label(form_frame, text="Статус:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.user_status = tk.StringVar(value="active")
        status_combo = ttk.Combobox(form_frame, textvariable=self.user_status,
                                   values=["active", "inactive", "blocked"], state="readonly")
        status_combo.grid(row=4, column=1, pady=5)
        
        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Добавить", command=self.add_user).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Обновить", command=self.update_user).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear_user_form).pack(side=tk.LEFT, padx=5)
        
        # Правая панель - список пользователей
        list_frame = ttk.LabelFrame(users_frame, text="Список пользователей")
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Treeview для отображения пользователей
        columns = ("ID", "Email", "Имя", "Фамилия", "Роль", "Статус")
        self.users_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=100)
        
        # Скроллбар
        users_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=users_scrollbar.set)
        
        self.users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        users_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка событий
        self.users_tree.bind("<Double-1>", self.on_user_select)
        
        # Кнопки управления
        control_frame = ttk.Frame(list_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(control_frame, text="Обновить", command=self.refresh_users).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Удалить", command=self.delete_user).pack(side=tk.LEFT, padx=5)
    
    def create_tables_tab(self):
        """Создание вкладки для управления столами"""
        tables_frame = ttk.Frame(self.notebook)
        self.notebook.add(tables_frame, text="Столы")
        
        # Левая панель - форма
        form_frame = ttk.LabelFrame(tables_frame, text="Добавить/Редактировать стол")
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Поля формы
        ttk.Label(form_frame, text="Номер стола:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.table_number = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.table_number, width=30).grid(row=0, column=1, pady=5)
        
        ttk.Label(form_frame, text="Вместимость:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.table_capacity = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.table_capacity, width=30).grid(row=1, column=1, pady=5)
        
        ttk.Label(form_frame, text="Расположение:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.table_location = tk.StringVar(value="hall")
        location_combo = ttk.Combobox(form_frame, textvariable=self.table_location,
                                     values=["hall", "terrace", "vip_room"], state="readonly")
        location_combo.grid(row=2, column=1, pady=5)
        
        ttk.Label(form_frame, text="Статус:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.table_status = tk.StringVar(value="available")
        status_combo = ttk.Combobox(form_frame, textvariable=self.table_status,
                                   values=["available", "occupied", "maintenance"], state="readonly")
        status_combo.grid(row=3, column=1, pady=5)
        
        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Добавить", command=self.add_table).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Обновить", command=self.update_table).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear_table_form).pack(side=tk.LEFT, padx=5)
        
        # Правая панель - список столов
        list_frame = ttk.LabelFrame(tables_frame, text="Список столов")
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Treeview для отображения столов
        columns = ("ID", "Номер", "Вместимость", "Расположение", "Статус")
        self.tables_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tables_tree.heading(col, text=col)
            self.tables_tree.column(col, width=100)
        
        # Скроллбар
        tables_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tables_tree.yview)
        self.tables_tree.configure(yscrollcommand=tables_scrollbar.set)
        
        self.tables_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tables_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка событий
        self.tables_tree.bind("<Double-1>", self.on_table_select)
        
        # Кнопки управления
        control_frame = ttk.Frame(list_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(control_frame, text="Обновить", command=self.refresh_tables).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Удалить", command=self.delete_table).pack(side=tk.LEFT, padx=5)
    
    def create_bookings_tab(self):
        """Создание вкладки для управления бронированиями"""
        bookings_frame = ttk.Frame(self.notebook)
        self.notebook.add(bookings_frame, text="Бронирования")
        
        # Левая панель - форма
        form_frame = ttk.LabelFrame(bookings_frame, text="Добавить/Редактировать бронирование")
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Поля формы
        ttk.Label(form_frame, text="Пользователь:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.booking_user_id = tk.StringVar()
        self.user_combo = ttk.Combobox(form_frame, textvariable=self.booking_user_id, state="readonly")
        self.user_combo.grid(row=0, column=1, pady=5, sticky=tk.W+tk.E)
        
        ttk.Label(form_frame, text="Стол:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.booking_table_id = tk.StringVar()
        self.table_combo = ttk.Combobox(form_frame, textvariable=self.booking_table_id, state="readonly")
        self.table_combo.grid(row=1, column=1, pady=5, sticky=tk.W+tk.E)
        
        ttk.Label(form_frame, text="Дата:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.booking_date = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(form_frame, textvariable=self.booking_date, width=30).grid(row=2, column=1, pady=5)
        
        ttk.Label(form_frame, text="Время начала:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.booking_time_start = tk.StringVar(value="19:00")
        ttk.Entry(form_frame, textvariable=self.booking_time_start, width=30).grid(row=3, column=1, pady=5)
        
        ttk.Label(form_frame, text="Время окончания:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.booking_time_end = tk.StringVar(value="21:00")
        ttk.Entry(form_frame, textvariable=self.booking_time_end, width=30).grid(row=4, column=1, pady=5)
        
        ttk.Label(form_frame, text="Количество гостей:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.booking_guest_count = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.booking_guest_count, width=30).grid(row=5, column=1, pady=5)
        
        ttk.Label(form_frame, text="Статус:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.booking_status = tk.StringVar(value="confirmed")
        status_combo = ttk.Combobox(form_frame, textvariable=self.booking_status,
                                   values=["confirmed", "cancelled", "completed"], state="readonly")
        status_combo.grid(row=6, column=1, pady=5)
        
        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Добавить", command=self.add_booking).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Обновить", command=self.update_booking).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear_booking_form).pack(side=tk.LEFT, padx=5)
        
        # Кнопка проверки доступности
        ttk.Button(button_frame, text="Проверить доступность", 
                  command=self.check_availability).pack(side=tk.LEFT, padx=5)
        
        # Правая панель - список бронирований
        list_frame = ttk.LabelFrame(bookings_frame, text="Список бронирований")
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Treeview для отображения бронирований
        columns = ("ID", "Пользователь", "Стол", "Дата", "Время", "Гости", "Статус")
        self.bookings_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.bookings_tree.heading(col, text=col)
            self.bookings_tree.column(col, width=100)
        
        # Скроллбар
        bookings_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.bookings_tree.yview)
        self.bookings_tree.configure(yscrollcommand=bookings_scrollbar.set)
        
        self.bookings_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        bookings_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка событий
        self.bookings_tree.bind("<Double-1>", self.on_booking_select)
        
        # Кнопки управления
        control_frame = ttk.Frame(list_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(control_frame, text="Обновить", command=self.refresh_bookings).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Удалить", command=self.delete_booking).pack(side=tk.LEFT, padx=5)
    
    # ==================== Методы для работы с пользователями ====================
    
    def add_user(self):
        """Добавление нового пользователя"""
        try:
            user_id = backend.create_user(
                self.user_email.get(),
                self.user_first_name.get(),
                self.user_last_name.get(),
                self.user_role.get(),
                self.user_status.get()
            )
            if user_id:
                messagebox.showinfo("Успех", f"Пользователь создан с ID: {user_id}")
                self.clear_user_form()
                self.refresh_users()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при создании пользователя: {e}")
    
    def update_user(self):
        """Обновление пользователя"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите пользователя для обновления")
            return
        
        try:
            user_id = int(self.users_tree.item(selected[0])['values'][0])
            success = backend.update_user(
                user_id,
                self.user_email.get() if self.user_email.get() else None,
                self.user_first_name.get() if self.user_first_name.get() else None,
                self.user_last_name.get() if self.user_last_name.get() else None,
                self.user_role.get() if self.user_role.get() else None,
                self.user_status.get() if self.user_status.get() else None
            )
            if success:
                messagebox.showinfo("Успех", "Пользователь обновлен")
                self.clear_user_form()
                self.refresh_users()
            else:
                messagebox.showerror("Ошибка", "Ошибка при обновлении пользователя")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при обновлении пользователя: {e}")
    
    def delete_user(self):
        """Удаление пользователя"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите пользователя для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этого пользователя?"):
            try:
                user_id = int(self.users_tree.item(selected[0])['values'][0])
                success = backend.delete_user(user_id)
                if success:
                    messagebox.showinfo("Успех", "Пользователь удален")
                    self.refresh_users()
                else:
                    messagebox.showerror("Ошибка", "Ошибка при удалении пользователя")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении пользователя: {e}")
    
    def clear_user_form(self):
        """Очистка формы пользователя"""
        self.user_email.set("")
        self.user_first_name.set("")
        self.user_last_name.set("")
        self.user_role.set("customer")
        self.user_status.set("active")
    
    def on_user_select(self, event):
        """Обработка выбора пользователя"""
        selected = self.users_tree.selection()
        if selected:
            values = self.users_tree.item(selected[0])['values']
            self.user_email.set(values[1])
            self.user_first_name.set(values[2])
            self.user_last_name.set(values[3])
            self.user_role.set(values[4])
            self.user_status.set(values[5])
    
    def refresh_users(self):
        """Обновление списка пользователей"""
        try:
            # Очищаем дерево
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Загружаем данные
            users = backend.get_all_users()
            for user in users:
                self.users_tree.insert("", tk.END, values=(
                    user['id'], user['email'], user['first_name'], 
                    user['last_name'], user['role'], user['status']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке пользователей: {e}")
    
    # ==================== Методы для работы со столами ====================
    
    def add_table(self):
        """Добавление нового стола"""
        try:
            table_id = backend.create_table(
                self.table_number.get(),
                int(self.table_capacity.get()),
                self.table_location.get(),
                self.table_status.get()
            )
            if table_id:
                messagebox.showinfo("Успех", f"Стол создан с ID: {table_id}")
                self.clear_table_form()
                self.refresh_tables()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при создании стола: {e}")
    
    def update_table(self):
        """Обновление стола"""
        selected = self.tables_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите стол для обновления")
            return
        
        try:
            table_id = int(self.tables_tree.item(selected[0])['values'][0])
            success = backend.update_table(
                table_id,
                self.table_number.get() if self.table_number.get() else None,
                int(self.table_capacity.get()) if self.table_capacity.get() else None,
                self.table_location.get() if self.table_location.get() else None,
                self.table_status.get() if self.table_status.get() else None
            )
            if success:
                messagebox.showinfo("Успех", "Стол обновлен")
                self.clear_table_form()
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", "Ошибка при обновлении стола")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при обновлении стола: {e}")
    
    def delete_table(self):
        """Удаление стола"""
        selected = self.tables_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите стол для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот стол?"):
            try:
                table_id = int(self.tables_tree.item(selected[0])['values'][0])
                success = backend.delete_table(table_id)
                if success:
                    messagebox.showinfo("Успех", "Стол удален")
                    self.refresh_tables()
                else:
                    messagebox.showerror("Ошибка", "Ошибка при удалении стола")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении стола: {e}")
    
    def clear_table_form(self):
        """Очистка формы стола"""
        self.table_number.set("")
        self.table_capacity.set("")
        self.table_location.set("hall")
        self.table_status.set("available")
    
    def on_table_select(self, event):
        """Обработка выбора стола"""
        selected = self.tables_tree.selection()
        if selected:
            values = self.tables_tree.item(selected[0])['values']
            self.table_number.set(values[1])
            self.table_capacity.set(values[2])
            self.table_location.set(values[3])
            self.table_status.set(values[4])
    
    def refresh_tables(self):
        """Обновление списка столов"""
        try:
            # Очищаем дерево
            for item in self.tables_tree.get_children():
                self.tables_tree.delete(item)
            
            # Загружаем данные
            tables = backend.get_all_tables()
            for table in tables:
                self.tables_tree.insert("", tk.END, values=(
                    table['id'], table['number'], table['capacity'], 
                    table['location'], table['status']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке столов: {e}")
    
    # ==================== Методы для работы с бронированиями ====================
    
    def add_booking(self):
        """Добавление нового бронирования"""
        try:
            # Проверяем доступность стола
            table_id = int(self.booking_table_id.get())
            booking_date = datetime.strptime(self.booking_date.get(), "%Y-%m-%d").date()
            time_start = datetime.strptime(self.booking_time_start.get(), "%H:%M").time()
            time_end = datetime.strptime(self.booking_time_end.get(), "%H:%M").time()
            
            if not backend.check_table_availability(table_id, booking_date, time_start, time_end):
                messagebox.showerror("Ошибка", "Стол недоступен в указанное время")
                return
            
            booking_id = backend.create_booking(
                int(self.booking_user_id.get()),
                table_id,
                booking_date,
                time_start,
                time_end,
                int(self.booking_guest_count.get()),
                self.booking_status.get()
            )
            if booking_id:
                messagebox.showinfo("Успех", f"Бронирование создано с ID: {booking_id}")
                self.clear_booking_form()
                self.refresh_bookings()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при создании бронирования: {e}")
    
    def update_booking(self):
        """Обновление бронирования"""
        selected = self.bookings_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите бронирование для обновления")
            return
        
        try:
            booking_id = int(self.bookings_tree.item(selected[0])['values'][0])
            
            # Проверяем доступность стола (исключая текущее бронирование)
            table_id = int(self.booking_table_id.get())
            booking_date = datetime.strptime(self.booking_date.get(), "%Y-%m-%d").date()
            time_start = datetime.strptime(self.booking_time_start.get(), "%H:%M").time()
            time_end = datetime.strptime(self.booking_time_end.get(), "%H:%M").time()
            
            if not backend.check_table_availability(table_id, booking_date, time_start, time_end, booking_id):
                messagebox.showerror("Ошибка", "Стол недоступен в указанное время")
                return
            
            success = backend.update_booking(
                booking_id,
                int(self.booking_user_id.get()) if self.booking_user_id.get() else None,
                table_id if self.booking_table_id.get() else None,
                booking_date if self.booking_date.get() else None,
                time_start if self.booking_time_start.get() else None,
                time_end if self.booking_time_end.get() else None,
                int(self.booking_guest_count.get()) if self.booking_guest_count.get() else None,
                self.booking_status.get() if self.booking_status.get() else None
            )
            if success:
                messagebox.showinfo("Успех", "Бронирование обновлено")
                self.clear_booking_form()
                self.refresh_bookings()
            else:
                messagebox.showerror("Ошибка", "Ошибка при обновлении бронирования")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при обновлении бронирования: {e}")
    
    def delete_booking(self):
        """Удаление бронирования"""
        selected = self.bookings_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите бронирование для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить это бронирование?"):
            try:
                booking_id = int(self.bookings_tree.item(selected[0])['values'][0])
                success = backend.delete_booking(booking_id)
                if success:
                    messagebox.showinfo("Успех", "Бронирование удалено")
                    self.refresh_bookings()
                else:
                    messagebox.showerror("Ошибка", "Ошибка при удалении бронирования")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении бронирования: {e}")
    
    def clear_booking_form(self):
        """Очистка формы бронирования"""
        self.booking_user_id.set("")
        self.booking_table_id.set("")
        self.booking_date.set(date.today().strftime("%Y-%m-%d"))
        self.booking_time_start.set("19:00")
        self.booking_time_end.set("21:00")
        self.booking_guest_count.set("")
        self.booking_status.set("confirmed")
    
    def on_booking_select(self, event):
        """Обработка выбора бронирования"""
        selected = self.bookings_tree.selection()
        if selected:
            values = self.bookings_tree.item(selected[0])['values']
            # Находим ID пользователя и стола по именам
            user_name = values[1]
            table_name = values[2]
            
            # Заполняем форму
            self.booking_user_id.set(values[1])  # Временно используем имя
            self.booking_table_id.set(values[2])  # Временно используем номер
            self.booking_date.set(values[3])
            self.booking_time_start.set(values[4].split('-')[0])
            self.booking_time_end.set(values[4].split('-')[1])
            self.booking_guest_count.set(values[5])
            self.booking_status.set(values[6])
    
    def refresh_bookings(self):
        """Обновление списка бронирований"""
        try:
            # Очищаем дерево
            for item in self.bookings_tree.get_children():
                self.bookings_tree.delete(item)
            
            # Загружаем данные
            bookings = backend.get_all_bookings()
            for booking in bookings:
                time_str = f"{booking['time_start']}-{booking['time_end']}"
                self.bookings_tree.insert("", tk.END, values=(
                    booking['id'], 
                    f"{booking['first_name']} {booking['last_name']}",
                    booking['table_number'],
                    booking['date'],
                    time_str,
                    booking['guest_count'],
                    booking['status']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке бронирований: {e}")
    
    def check_availability(self):
        """Проверка доступности стола"""
        try:
            table_id = int(self.booking_table_id.get())
            booking_date = datetime.strptime(self.booking_date.get(), "%Y-%m-%d").date()
            time_start = datetime.strptime(self.booking_time_start.get(), "%H:%M").time()
            time_end = datetime.strptime(self.booking_time_end.get(), "%H:%M").time()
            
            is_available = backend.check_table_availability(table_id, booking_date, time_start, time_end)
            
            if is_available:
                messagebox.showinfo("Результат", "Стол доступен в указанное время!")
            else:
                messagebox.showwarning("Результат", "Стол занят в указанное время!")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при проверке доступности: {e}")
    
    def refresh_all_data(self):
        """Обновление всех данных"""
        self.refresh_users()
        self.refresh_tables()
        self.refresh_bookings()
        self.update_comboboxes()
    
    def update_comboboxes(self):
        """Обновление выпадающих списков"""
        try:
            # Обновляем список пользователей
            users = backend.get_all_users()
            user_values = [f"{user['id']} - {user['first_name']} {user['last_name']}" for user in users]
            self.user_combo['values'] = user_values
            
            # Обновляем список столов
            tables = backend.get_all_tables()
            table_values = [f"{table['id']} - {table['number']} ({table['capacity']} мест)" for table in tables]
            self.table_combo['values'] = table_values
            
        except Exception as e:
            print(f"Ошибка при обновлении списков: {e}")


def main():
    """Главная функция"""
    root = tk.Tk()
    app = BookingSystemApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

