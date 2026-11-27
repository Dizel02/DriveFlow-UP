import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from reports import (
    export_table_txt,
    export_table_docx,
    export_table_pdf,
    export_payment_receipt_docx,
)

ctk.set_appearance_mode("light")


class StudentDialog(ctk.CTkToplevel):
    def __init__(self, parent, db, student_data=None, on_success=None):
        super().__init__(parent)
        self.db = db
        self.student_data = student_data
        self.on_success = on_success

        self.title("Редактировать ученика" if student_data else "Новый ученик")
        self.geometry("400x340")
        self.resizable(False, False)
        self.grab_set()
        self.init_ui()
    def init_ui(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="ФИО ученика:", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.ent_fio = ctk.CTkEntry(frame, width=360, placeholder_text="Иванов Иван Иванович")
        self.ent_fio.pack(pady=(2, 10))

        ctk.CTkLabel(frame, text="Телефон:", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.ent_phone = ctk.CTkEntry(frame, width=360, placeholder_text="+79001112233")
        self.ent_phone.pack(pady=(2, 10))

        ctk.CTkLabel(frame, text="Паспортные данные:", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.ent_passport = ctk.CTkEntry(frame, width=360, placeholder_text="3418 123456")
        self.ent_passport.pack(pady=(2, 10))

        ctk.CTkLabel(frame, text="Учебная группа:", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.groups = self.db.get_groups_list()
        self.group_map = {row[1]: row[0] for row in self.groups}

        group_names = list(self.group_map.keys()) or ["Нет групп"]
        self.cmb_group = ctk.CTkComboBox(frame, values=group_names, width=360, state="readonly")
        self.cmb_group.pack(pady=(2, 15))
        if self.groups:
            self.cmb_group.set(group_names[0])

        if self.student_data:
            _, fio, phone, passport, group_name, _ = self.student_data
            self.ent_fio.insert(0, fio)
            self.ent_phone.insert(0, phone or "")
            self.ent_passport.insert(0, passport or "")
            if group_name in self.group_map:
                self.cmb_group.set(group_name)

        btn_box = ctk.CTkFrame(frame, fg_color="transparent")
        btn_box.pack(fill="x")
        ctk.CTkButton(btn_box, text="Сохранить", fg_color="#1D4ED8", hover_color="#1E40AF", command=self.save_data).pack(side="left", expand=True, padx=(0, 5))
        ctk.CTkButton(btn_box, text="Отмена", fg_color="#64748B", hover_color="#475569", command=self.destroy).pack(side="right", expand=True, padx=(5, 0))

    def save_data(self):
        fio = self.ent_fio.get().strip()
        phone = self.ent_phone.get().strip()
        passport = self.ent_passport.get().strip()
        group_id = self.group_map.get(self.cmb_group.get())

        if not fio:
            messagebox.showwarning("Ошибка", "Поле ФИО не может быть пустым!", parent=self)
            return

        try:
            if self.student_data:
                st_id, _, _, _, _, _ = self.student_data
                self.db.update_student(st_id, fio, phone, passport, group_id)
            else:
                self.db.add_student(fio, phone, passport, group_id)
            if self.on_success:
                self.on_success()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка БД", str(e), parent=self)


class RegisterDialog(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("DriveFlow — Регистрация")
        self.geometry("380x350")
        self.resizable(False, False)
        self.grab_set()
        self.init_ui()

    def init_ui(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Регистрация сотрудника", font=("Segoe UI", 18, "bold"), text_color="#1D4ED8").pack(pady=(0, 12))

        self.ent_fio = ctk.CTkEntry(frame, width=340, placeholder_text="Ваше ФИО")
        self.ent_fio.pack(pady=5)

        self.ent_login = ctk.CTkEntry(frame, width=340, placeholder_text="Придумайте логин")
        self.ent_login.pack(pady=5)

        self.ent_password = ctk.CTkEntry(frame, width=340, placeholder_text="Придумайте пароль", show="*")
        self.ent_password.pack(pady=5)

        ctk.CTkLabel(frame, text="Выберите роль:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(6, 2))
        self.cmb_role = ctk.CTkComboBox(frame, width=340, values=["Менеджер", "Инструктор"], state="readonly")
        self.cmb_role.set("Менеджер")
        self.cmb_role.pack(pady=2)

        btn_box = ctk.CTkFrame(frame, fg_color="transparent")
        btn_box.pack(fill="x", pady=(15, 0))
        ctk.CTkButton(btn_box, text="Создать аккаунт", fg_color="#1D4ED8", hover_color="#1E40AF", command=self.do_register).pack(side="left", expand=True, padx=(0, 5))
        ctk.CTkButton(btn_box, text="Отмена", fg_color="#64748B", hover_color="#475569", command=self.destroy).pack(side="right", expand=True, padx=(5, 0))

    def do_register(self):
        fio = self.ent_fio.get().strip()
        login = self.ent_login.get().strip()
        password = self.ent_password.get().strip()
        role_id = 3 if self.cmb_role.get() == "Инструктор" else 2

        if not fio or not login or not password:
            messagebox.showwarning("Ошибка", "Заполните все поля!", parent=self)
            return

        try:
            ok, msg = self.db.register_user(fio, login, password, role_id=role_id)
            if ok:
                messagebox.showinfo("Успех", msg, parent=self)
                self.destroy()
            else:
                messagebox.showwarning("Ошибка", msg, parent=self)
        except Exception as e:
            messagebox.showerror("Ошибка БД", str(e), parent=self)
class LoginWindow(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.title("DriveFlow — Вход и регистрация")
        self.geometry("400x370")
        self.eval("tk::PlaceWindow . center")
        self.resizable(False, False)
        self.init_ui()

    def init_ui(self):
        card = ctk.CTkFrame(self, corner_radius=15, fg_color="white", border_width=1, border_color="#CBD5E1")
        card.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(card, text="DriveFlow", font=("Segoe UI", 28, "bold"), text_color="#1D4ED8").pack(pady=(15, 2))
        ctk.CTkLabel(card, text="Система автоматизации автошколы (УП 11.01)", font=("Segoe UI", 12), text_color="#475569").pack(pady=(0, 18))

        self.ent_login = ctk.CTkEntry(card, width=300, height=36, placeholder_text="Введите логин")
        self.ent_login.pack(pady=6)

        self.ent_password = ctk.CTkEntry(card, width=300, height=36, placeholder_text="Введите пароль", show="*")
        self.ent_password.pack(pady=6)

        btn_box = ctk.CTkFrame(card, fg_color="transparent")
        btn_box.pack(pady=18, padx=30, fill="x")

        ctk.CTkButton(btn_box, text="Войти", height=36, fg_color="#1D4ED8", hover_color="#1E40AF", font=("Segoe UI", 13, "bold"), command=self.handle_login).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(btn_box, text="Регистрация", height=36, fg_color="#475569", hover_color="#334155", font=("Segoe UI", 13, "bold"), command=self.open_register).pack(side="right", expand=True, fill="x", padx=(6, 0))

        ctk.CTkButton(card, text="Выход из программы", height=34, fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=self.destroy).pack(pady=(0, 15), padx=30, fill="x")

    def open_register(self):
        RegisterDialog(self, self.db)

    def handle_login(self):
        login = self.ent_login.get().strip()
        password = self.ent_password.get().strip()
        try:
            user = self.db.check_auth(login, password)
            if user:
                role_id, fio, instructor_id = user
                self.destroy()
                main_app = MainWindow(self.db, role_id, fio, instructor_id)
                main_app.mainloop()
            else:
                messagebox.showwarning("Ошибка входа", "Неверный логин или пароль!")
        except Exception as e:
            messagebox.showerror("Ошибка подключения", f"Не удалось подключиться к БД:\n{e}")


class MainWindow(ctk.CTk):
    def __init__(self, db, role_id, user_fio, instructor_id=None):
        super().__init__()
        self.db = db
        self.role_id = role_id
        self.user_fio = user_fio
        self.instructor_id = instructor_id
        self.students_map = {}
        self.payments_map = {}

        self.title("DriveFlow — Автоматизация работы автошколы")
        self.after(0, lambda: self.state("zoomed"))
        self.init_ui()
        self.refresh_all_data()
    def init_ui(self):
        header = ctk.CTkFrame(self, height=55, corner_radius=0, fg_color="#1E3A8A")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="DriveFlow", font=("Segoe UI", 22, "bold"), text_color="white").pack(side="left", padx=20, pady=10)

        ctk.CTkButton(header, text="Выйти", width=80, height=30, fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=self.logout).pack(side="right", padx=(0, 20), pady=12)

        role_names = {
            1: "Администратор (Полный доступ)",
            2: "Менеджер (Ограниченный доступ)",
            3: "Инструктор по вождению"
        }
        role_title = role_names.get(self.role_id, "Сотрудник")
        ctk.CTkLabel(header, text=f"Сотрудник: {self.user_fio}  |  {role_title}", font=("Segoe UI", 13, "bold"), text_color="#DBEAFE").pack(side="right", padx=15)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", foreground="#0F172A", fieldbackground="white", rowheight=30, font=("Segoe UI", 11))
        style.configure("Treeview.Heading", background="#EFF6FF", foreground="#1E3A8A", font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[("selected", "#2563EB")], foreground=[("selected", "white")])

        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color="#1D4ED8", segmented_button_selected_hover_color="#1E40AF")
        self.tabview.pack(fill="both", expand=True, padx=15, pady=10)

        if self.role_id == 3:
            tab_inst = self.tabview.add("Моё расписание")
            self._build_instructor_tab(tab_inst)
            return

        tab_st = self.tabview.add("Ученики (CRUD)")
        tab_biz = self.tabview.add("Бизнес-процессы")
        tab_pay = self.tabview.add("Журнал платежей")
        tab_ref = self.tabview.add("Справочники")
        tab_adm = self.tabview.add("Администрирование")

        self._build_students_tab(tab_st)
        self._build_business_tab(tab_biz)
        self._build_payments_tab(tab_pay)
        self._build_references_tab(tab_ref)
        self._build_admin_tab(tab_adm)

        if self.role_id != 1:
            self.btn_delete.configure(state="disabled")
            self.btn_delete_lesson.configure(state="disabled")
            self.tabview.delete("Администрирование")

    def _build_instructor_tab(self, parent):
        top = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, border_width=1, border_color="#CBD5E1")
        top.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(top, text="Статус:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(15, 5), pady=10)
        self.cmb_inst_status = ctk.CTkComboBox(top, width=160, values=["Все статусы", "Запланировано", "Проведено", "Отменено"], state="readonly", command=lambda _: self.refresh_instructor_lessons())
        self.cmb_inst_status.set("Все статусы")
        self.cmb_inst_status.pack(side="left", padx=5)

        ctk.CTkButton(top, text="Отметить: Проведено", fg_color="#047857", hover_color="#065F46", font=("Segoe UI", 12, "bold"), command=lambda: self.change_inst_lesson_status("Проведено")).pack(side="left", padx=10)
        ctk.CTkButton(top, text="Отменить занятие", fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=lambda: self.change_inst_lesson_status("Отменено")).pack(side="left", padx=5)

        ctk.CTkButton(top, text="Ведомость .PDF", width=115, fg_color="#1D4ED8", command=lambda: self.export_current_lessons("pdf")).pack(side="right", padx=(5, 15))
        ctk.CTkButton(top, text="Ведомость .TXT", width=115, fg_color="#475569", command=lambda: self.export_current_lessons("txt")).pack(side="right", padx=5)

        cols = ("ID", "Курсант", "Инструктор", "Дата", "Время", "Статус")
        self.tree_lessons = ttk.Treeview(parent, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree_lessons.heading(c, text=c)
            self.tree_lessons.column(c, width=60 if c == "ID" else 180, anchor="center" if c in ("ID", "Дата", "Время", "Статус") else "w")
        self.tree_lessons.pack(fill="both", expand=True)
    def _build_students_tab(self, tab_st):
        toolbar = ctk.CTkFrame(tab_st, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 8))

        ctk.CTkButton(toolbar, text="+ Добавить ученика", fg_color="#1D4ED8", hover_color="#1E40AF", font=("Segoe UI", 12, "bold"), command=self.open_add_student).pack(side="left", padx=(0, 6))
        ctk.CTkButton(toolbar, text="Редактировать", fg_color="#D97706", hover_color="#B45309", font=("Segoe UI", 12, "bold"), command=self.open_edit_student).pack(side="left", padx=6)
        self.btn_delete = ctk.CTkButton(toolbar, text="Удалить", fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=self.delete_student)
        self.btn_delete.pack(side="left", padx=6)

        ctk.CTkButton(toolbar, text="Экспорт .PDF", width=105, fg_color="#B91C1C", hover_color="#991B1B", font=("Segoe UI", 12, "bold"), command=lambda: self.export_students("pdf")).pack(side="right", padx=(4, 0))
        ctk.CTkButton(toolbar, text="Экспорт .DOCX", width=115, fg_color="#1D4ED8", hover_color="#1E40AF", font=("Segoe UI", 12, "bold"), command=lambda: self.export_students("docx")).pack(side="right", padx=4)
        ctk.CTkButton(toolbar, text="Экспорт .TXT", width=105, fg_color="#475569", hover_color="#334155", font=("Segoe UI", 12, "bold"), command=lambda: self.export_students("txt")).pack(side="right", padx=4)

        filter_bar = ctk.CTkFrame(tab_st, fg_color="white", corner_radius=10, border_width=1, border_color="#CBD5E1")
        filter_bar.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(filter_bar, text="Поиск (ФИО / тел.):", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(12, 5), pady=8)
        self.ent_st_search = ctk.CTkEntry(filter_bar, width=210, placeholder_text="Введите текст...")
        self.ent_st_search.pack(side="left", padx=5)
        self.ent_st_search.bind("<KeyRelease>", lambda _: self.refresh_students_table())

        ctk.CTkLabel(filter_bar, text="Группа:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(12, 5))
        self.cmb_st_group_filter = ctk.CTkComboBox(filter_bar, width=180, values=["Все группы"], state="readonly", command=lambda _: self.refresh_students_table())
        self.cmb_st_group_filter.set("Все группы")
        self.cmb_st_group_filter.pack(side="left", padx=5)

        ctk.CTkLabel(filter_bar, text="Сортировка:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(12, 5))
        self.cmb_st_sort = ctk.CTkComboBox(filter_bar, width=170, values=["По ID", "По ФИО (А -> Я)", "По ФИО (Я -> А)", "По группе"], state="readonly", command=lambda _: self.refresh_students_table())
        self.cmb_st_sort.set("По ID")
        self.cmb_st_sort.pack(side="left", padx=5)

        ctk.CTkButton(filter_bar, text="Сбросить", width=85, fg_color="#64748B", command=self.reset_student_filters).pack(side="right", padx=12)

        cols = ("ID", "ФИО студента", "Телефон", "Паспорт", "Учебная группа")
        self.tree_students = ttk.Treeview(tab_st, columns=cols, show="headings", selectmode="browse")
        for col in cols:
            self.tree_students.heading(col, text=col)
            self.tree_students.column(col, width=180 if col != "ID" else 60)
        self.tree_students.pack(fill="both", expand=True)
    def _build_business_tab(self, tab_biz):
        bf1 = ctk.CTkFrame(tab_biz, corner_radius=12, fg_color="white", border_width=1, border_color="#CBD5E1")
        bf1.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=5)

        ctk.CTkLabel(bf1, text="Бизнес-функция №1: Оплата со скидкой", font=("Segoe UI", 16, "bold"), text_color="#1E3A8A").pack(pady=(12, 10))

        ctk.CTkLabel(bf1, text="Выберите ученика:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=25)
        self.cmb_pay_student = ctk.CTkComboBox(bf1, width=360, state="readonly", command=lambda _: self.update_student_balance_label())
        self.cmb_pay_student.pack(pady=(2, 8), padx=25, fill="x")

        self.lbl_debt_info = ctk.CTkLabel(bf1, text="Остаток долга по курсу: 0.00 руб.", font=("Segoe UI", 12, "bold"), text_color="#B45309")
        self.lbl_debt_info.pack(anchor="w", padx=25, pady=(0, 8))

        ctk.CTkLabel(bf1, text="Сумма к расчёту (руб.):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=25)
        self.ent_base_price = ctk.CTkEntry(bf1)
        self.ent_base_price.insert(0, "35000")
        self.ent_base_price.pack(pady=(2, 10), padx=25, fill="x")

        ctk.CTkLabel(bf1, text="Применить акцию / скидку:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=25)
        self.cmb_discount = ctk.CTkComboBox(bf1, width=360, state="readonly")
        self.cmb_discount.pack(pady=(2, 12), padx=25, fill="x")

        self.lbl_final_sum = ctk.CTkLabel(bf1, text="Итого к оплате: 35000.00 руб.", font=("Segoe UI", 16, "bold"), text_color="#047857")
        self.lbl_final_sum.pack(pady=8)

        ctk.CTkButton(bf1, text="Рассчитать сумму", fg_color="#475569", hover_color="#334155", font=("Segoe UI", 13, "bold"), command=self.calculate_discount).pack(pady=5, padx=25, fill="x")
        ctk.CTkButton(bf1, text="Провести оплату в БД", fg_color="#047857", hover_color="#065F46", font=("Segoe UI", 13, "bold"), command=self.process_payment).pack(pady=5, padx=25, fill="x")

        bf2 = ctk.CTkFrame(tab_biz, corner_radius=12, fg_color="white", border_width=1, border_color="#CBD5E1")
        bf2.pack(side="right", fill="both", expand=True, padx=(8, 0), pady=5)

        ctk.CTkLabel(bf2, text="Бизнес-функция №2: Расписание вождения", font=("Segoe UI", 16, "bold"), text_color="#1E3A8A").pack(pady=(12, 8))

        ctk.CTkLabel(bf2, text="Выберите ученика:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20)
        self.cmb_lesson_student = ctk.CTkComboBox(bf2, width=360, state="readonly")
        self.cmb_lesson_student.pack(pady=(2, 8), padx=20, fill="x")

        dt_row = ctk.CTkFrame(bf2, fg_color="transparent")
        dt_row.pack(fill="x", padx=20, pady=4)
        self.ent_date = ctk.CTkEntry(dt_row, placeholder_text="ГГГГ-ММ-ДД")
        self.ent_date.insert(0, date.today().strftime("%Y-%m-%d"))
        self.ent_date.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.ent_time = ctk.CTkEntry(dt_row, placeholder_text="ЧЧ:ММ")
        self.ent_time.insert(0, "10:00")
        self.ent_time.pack(side="right", expand=True, fill="x", padx=(5, 0))

        ctk.CTkButton(bf2, text="Записать на вождение (проверка накладок)", fg_color="#1D4ED8", hover_color="#1E40AF", font=("Segoe UI", 12, "bold"), command=self.book_driving_lesson).pack(pady=8, padx=20, fill="x")

        l_filt = ctk.CTkFrame(bf2, fg_color="#F8FAFC")
        l_filt.pack(fill="x", padx=20, pady=(0, 6))
        self.cmb_les_inst = ctk.CTkComboBox(l_filt, width=165, values=["Все инструкторы"], state="readonly", command=lambda _: self.refresh_lessons_table())
        self.cmb_les_inst.set("Все инструкторы")
        self.cmb_les_inst.pack(side="left", padx=4, pady=4)

        self.cmb_les_status = ctk.CTkComboBox(l_filt, width=140, values=["Все статусы", "Запланировано", "Проведено", "Отменено"], state="readonly", command=lambda _: self.refresh_lessons_table())
        self.cmb_les_status.set("Все статусы")
        self.cmb_les_status.pack(side="left", padx=4)

        self.cmb_les_sort = ctk.CTkComboBox(l_filt, width=130, values=["Сначала новые", "Сначала старые"], state="readonly", command=lambda _: self.refresh_lessons_table())
        self.cmb_les_sort.set("Сначала новые")
        self.cmb_les_sort.pack(side="right", padx=4)

        l_cols = ("ID", "Студент", "Инструктор", "Дата", "Время", "Статус")
        self.tree_lessons = ttk.Treeview(bf2, columns=l_cols, show="headings", height=6)
        col_widths = {"ID": 35, "Студент": 135, "Инструктор": 135, "Дата": 80, "Время": 55, "Статус": 95}
        for col in l_cols:
            self.tree_lessons.heading(col, text=col)
            self.tree_lessons.column(col, width=col_widths[col], anchor="center" if col in ("ID", "Дата", "Время", "Статус") else "w")
        self.tree_lessons.pack(fill="both", expand=True, padx=20, pady=(0, 6))

        l_btn_row = ctk.CTkFrame(bf2, fg_color="transparent")
        l_btn_row.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkButton(l_btn_row, text="Перенести", width=110, fg_color="#D97706", hover_color="#B45309", font=("Segoe UI", 12, "bold"), command=self.edit_driving_lesson).pack(side="left", padx=(0, 4))
        self.btn_delete_lesson = ctk.CTkButton(l_btn_row, text="Удалить", width=100, fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=self.remove_driving_lesson)
        self.btn_delete_lesson.pack(side="left", padx=4)
        ctk.CTkButton(l_btn_row, text="График .DOCX", width=110, fg_color="#1D4ED8", font=("Segoe UI", 12, "bold"), command=lambda: self.export_current_lessons("docx")).pack(side="right", padx=(4, 0))
        ctk.CTkButton(l_btn_row, text="График .PDF", width=105, fg_color="#475569", font=("Segoe UI", 12, "bold"), command=lambda: self.export_current_lessons("pdf")).pack(side="right", padx=4)
    def _build_payments_tab(self, tab_pay):
        top = ctk.CTkFrame(tab_pay, fg_color="white", corner_radius=10, border_width=1, border_color="#CBD5E1")
        top.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(top, text="Фильтр по ФИО курсанта:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(12, 5), pady=8)
        self.ent_pay_search = ctk.CTkEntry(top, width=220, placeholder_text="Фамилия курсанта...")
        self.ent_pay_search.pack(side="left", padx=5)
        self.ent_pay_search.bind("<KeyRelease>", lambda _: self.refresh_payments_table())

        ctk.CTkButton(top, text="Квитанция .DOCX", fg_color="#047857", hover_color="#065F46", font=("Segoe UI", 12, "bold"), command=self.export_selected_receipt).pack(side="right", padx=(5, 12))
        ctk.CTkButton(top, text="Реестр платежей .PDF", fg_color="#1D4ED8", font=("Segoe UI", 12, "bold"), command=lambda: self.export_payments_list("pdf")).pack(side="right", padx=5)
        ctk.CTkButton(top, text="Реестр .TXT", fg_color="#475569", font=("Segoe UI", 12, "bold"), command=lambda: self.export_payments_list("txt")).pack(side="right", padx=5)

        p_cols = ("ID", "Курсант", "Группа", "Сумма (руб.)", "Скидка", "Дата", "Статус")
        self.tree_payments = ttk.Treeview(tab_pay, columns=p_cols, show="headings", selectmode="browse")
        for c in p_cols:
            self.tree_payments.heading(c, text=c)
            self.tree_payments.column(c, width=60 if c == "ID" else 155, anchor="center" if c in ("ID", "Сумма (руб.)", "Дата", "Статус") else "w")
        self.tree_payments.pack(fill="both", expand=True)

    def _build_references_tab(self, tab_ref):
        form = ctk.CTkFrame(tab_ref, fg_color="white", corner_radius=10, border_width=1, border_color="#CBD5E1")
        form.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(form, text="Новая группа:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(12, 4), pady=8)
        self.ent_grp_name = ctk.CTkEntry(form, width=140, placeholder_text="Группа Б-103")
        self.ent_grp_name.pack(side="left", padx=4)

        self.cmb_grp_cat = ctk.CTkComboBox(form, width=65, values=["A", "B", "C", "D"], state="readonly")
        self.cmb_grp_cat.set("B")
        self.cmb_grp_cat.pack(side="left", padx=4)

        self.cmb_grp_inst = ctk.CTkComboBox(form, width=185, state="readonly")
        self.cmb_grp_inst.pack(side="left", padx=4)

        self.cmb_grp_car = ctk.CTkComboBox(form, width=155, state="readonly")
        self.cmb_grp_car.pack(side="left", padx=4)

        self.ent_grp_price = ctk.CTkEntry(form, width=90, placeholder_text="36000")
        self.ent_grp_price.insert(0, "36000")
        self.ent_grp_price.pack(side="left", padx=4)

        ctk.CTkButton(form, text="+ Создать группу", fg_color="#1D4ED8", font=("Segoe UI", 12, "bold"), command=self.create_new_group).pack(side="right", padx=12)

        g_cols = ("ID", "Название группы", "Категория", "Инструктор", "Учебный автомобиль", "Дата старта", "Цена (руб.)")
        self.tree_groups = ttk.Treeview(tab_ref, columns=g_cols, show="headings")
        for c in g_cols:
            self.tree_groups.heading(c, text=c)
            self.tree_groups.column(c, width=55 if c == "ID" else 145)
        self.tree_groups.pack(fill="both", expand=True)

    def _build_admin_tab(self, tab_adm):
        adm_bar = ctk.CTkFrame(tab_adm, fg_color="transparent")
        adm_bar.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(adm_bar, text="Зарегистрированные сотрудники системы:", font=("Segoe UI", 15, "bold"), text_color="#1E3A8A").pack(side="left")
        ctk.CTkButton(adm_bar, text="Удалить сотрудника", fg_color="#DC2626", hover_color="#B91C1C", font=("Segoe UI", 12, "bold"), command=self.delete_selected_user).pack(side="right")

        u_cols = ("ID", "ФИО сотрудника", "Логин", "Роль в системе")
        self.tree_users = ttk.Treeview(tab_adm, columns=u_cols, show="headings", selectmode="browse")
        for col in u_cols:
            self.tree_users.heading(col, text=col)
            self.tree_users.column(col, width=180 if col != "ID" else 60)
        self.tree_users.pack(fill="both", expand=True)
    def logout(self):
        self.destroy()
        login_win = LoginWindow(self.db)
        login_win.mainloop()

    def refresh_all_data(self):
        if self.role_id == 3:
            self.refresh_instructor_lessons()
            return
        try:
            groups = self.db.get_groups_list()
            grp_names = ["Все группы"] + [g[1] for g in groups]
            self.cmb_st_group_filter.configure(values=grp_names)

            instructors, cars = self.db.get_instructors_and_cars()
            self.inst_map = {f"{i[1]}": i[0] for i in instructors}
            self.car_map = {f"{c[1]} ({c[2]})": c[0] for c in cars}
            self.cmb_les_inst.configure(values=["Все инструкторы"] + list(self.inst_map.keys()))

            if self.inst_map:
                self.cmb_grp_inst.configure(values=list(self.inst_map.keys()))
                self.cmb_grp_inst.set(list(self.inst_map.keys())[0])
            if self.car_map:
                self.cmb_grp_car.configure(values=list(self.car_map.keys()))
                self.cmb_grp_car.set(list(self.car_map.keys())[0])

            for item in self.tree_groups.get_children():
                self.tree_groups.delete(item)
            for g in groups:
                g_id, g_name, price, cat, inst_f, car_m, st_d = g
                self.tree_groups.insert("", "end", values=(g_id, g_name, cat, inst_f, car_m, str(st_d), f"{price:.2f}"))

            self.refresh_students_table()

            self.discount_map = {"Без скидки (0%)": (None, 0)}
            for d_id, d_name, perc in self.db.get_active_discounts():
                self.discount_map[f"{d_name} (-{perc}%)"] = (d_id, perc)
            disc_labels = list(self.discount_map.keys())
            self.cmb_discount.configure(values=disc_labels)
            self.cmb_discount.set(disc_labels[0])

            self.refresh_lessons_table()
            self.refresh_payments_table()

            if self.role_id == 1:
                for item in self.tree_users.get_children():
                    self.tree_users.delete(item)
                for u_id, u_fio, u_login, u_role in self.db.get_all_users():
                    self.tree_users.insert("", "end", iid=str(u_id), values=(u_id, u_fio, u_login, u_role))
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Ошибка загрузки данных:\n{e}")

    def refresh_students_table(self):
        students = self.db.get_students_filtered(
            search_text=self.ent_st_search.get(),
            group_filter=self.cmb_st_group_filter.get(),
            sort_by=self.cmb_st_sort.get(),
        )
        for item in self.tree_students.get_children():
            self.tree_students.delete(item)

        self.students_map = {}
        self.student_combo_map = {}
        for st in students:
            st_id, fio, phone, passport, group_name, _ = st
            self.students_map[str(st_id)] = st
            self.tree_students.insert("", "end", iid=str(st_id), values=(st_id, fio, phone or "", passport or "", group_name))
            label = f"{fio} ({group_name})"
            self.student_combo_map[label] = st_id

        st_labels = list(self.student_combo_map.keys()) or ["Нет учеников"]
        self.cmb_pay_student.configure(values=st_labels)
        self.cmb_lesson_student.configure(values=st_labels)
        if self.cmb_pay_student.get() not in st_labels:
            self.cmb_pay_student.set(st_labels[0])
        if self.cmb_lesson_student.get() not in st_labels:
            self.cmb_lesson_student.set(st_labels[0])
        self.update_student_balance_label()

    def reset_student_filters(self):
        self.ent_st_search.delete(0, "end")
        self.cmb_st_group_filter.set("Все группы")
        self.cmb_st_sort.set("По ID")
        self.refresh_students_table()

    def update_student_balance_label(self):
        st_label = self.cmb_pay_student.get()
        st_id = self.student_combo_map.get(st_label)
        if not st_id:
            return
        base_p, paid, debt = self.db.get_student_balance(st_id)
        self.lbl_debt_info.configure(text=f"Стоимость курса: {base_p:.0f} руб. | Оплачено: {paid:.0f} руб. | Долг: {debt:.0f} руб.")

    def refresh_lessons_table(self):
        rows = self.db.get_lessons_filtered(
            instructor_filter=self.cmb_les_inst.get(),
            status_filter=self.cmb_les_status.get(),
            sort_desc=(self.cmb_les_sort.get() == "Сначала новые"),
        )
        for item in self.tree_lessons.get_children():
            self.tree_lessons.delete(item)
        for les in rows:
            l_id, st_fio, inst_fio, l_date, l_time, status = les
            self.tree_lessons.insert("", "end", values=(l_id, st_fio, inst_fio, str(l_date), str(l_time)[:5], status))

    def refresh_instructor_lessons(self):
        rows = self.db.get_lessons_filtered(
            status_filter=self.cmb_inst_status.get(),
            only_instructor_id=self.instructor_id,
        )
        for item in self.tree_lessons.get_children():
            self.tree_lessons.delete(item)
        for les in rows:
            l_id, st_fio, inst_fio, l_date, l_time, status = les
            self.tree_lessons.insert("", "end", values=(l_id, st_fio, inst_fio, str(l_date), str(l_time)[:5], status))

    def change_inst_lesson_status(self, new_status):
        sel = self.tree_lessons.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите занятие в таблице!")
            return
        vals = self.tree_lessons.item(sel[0], "values")
        self.db.set_lesson_status(int(vals[0]), new_status)
        self.refresh_instructor_lessons()
        messagebox.showinfo("Статус обновлен", f"Занятие №{vals[0]} переведено в статус «{new_status}».")

    def refresh_payments_table(self):
        rows = self.db.get_all_payments(self.ent_pay_search.get())
        for item in self.tree_payments.get_children():
            self.tree_payments.delete(item)
        self.payments_map = {}
        for p in rows:
            p_id, st_fio, grp, amt, disc, p_date, status = p
            fmt = (p_id, st_fio, grp, f"{amt:.2f}", disc, str(p_date), status)
            self.payments_map[str(p_id)] = fmt
            self.tree_payments.insert("", "end", iid=str(p_id), values=fmt)
    def open_add_student(self):
        StudentDialog(self, self.db, on_success=self.refresh_all_data)

    def open_edit_student(self):
        selected = self.tree_students.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите ученика в таблице!")
            return
        StudentDialog(self, self.db, student_data=self.students_map[selected[0]], on_success=self.refresh_all_data)

    def delete_student(self):
        selected = self.tree_students.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите ученика для удаления!")
            return
        st_id, st_fio, _, _, _, _ = self.students_map[selected[0]]
        if messagebox.askyesno("Подтверждение", f"Удалить ученика {st_fio}?"):
            self.db.delete_student(st_id)
            self.refresh_all_data()

    def calculate_discount(self):
        try:
            base = float(self.ent_base_price.get())
            _, perc = self.discount_map[self.cmb_discount.get()]
            final = base - (base * (perc / 100.0))
            self.lbl_final_sum.configure(text=f"Итого к оплате: {final:.2f} руб.")
            return final
        except ValueError:
            messagebox.showwarning("Ошибка", "Введите корректную сумму!")
            return None

    def process_payment(self):
        final_amount = self.calculate_discount()
        if final_amount is None:
            return
        student_id = self.student_combo_map.get(self.cmb_pay_student.get())
        if not student_id:
            return
        discount_id, _ = self.discount_map[self.cmb_discount.get()]
        self.db.register_payment_with_discount(student_id, final_amount, discount_id)
        messagebox.showinfo("Оплата проведена", f"Платеж на сумму {final_amount:.2f} руб. сохранен в БД!")
        self.refresh_all_data()

    def book_driving_lesson(self):
        student_id = self.student_combo_map.get(self.cmb_lesson_student.get())
        if not student_id:
            return
        date_str = self.ent_date.get().strip()
        time_str = self.ent_time.get().strip() + ":00"
        success, message = self.db.schedule_lesson_safe(student_id, date_str, time_str)
        if success:
            messagebox.showinfo("Запись подтверждена", message)
            self.refresh_lessons_table()
        else:
            messagebox.showwarning("Конфликт расписания", message)

    def edit_driving_lesson(self):
        selected = self.tree_lessons.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись в таблице для переноса!")
            return
        vals = self.tree_lessons.item(selected[0], "values")
        ok, msg = self.db.update_lesson_safe(int(vals[0]), self.ent_date.get().strip(), self.ent_time.get().strip() + ":00")
        if ok:
            messagebox.showinfo("Перенесено", msg)
            self.refresh_lessons_table()
        else:
            messagebox.showwarning("Конфликт расписания", msg)

    def remove_driving_lesson(self):
        selected = self.tree_lessons.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления!")
            return
        vals = self.tree_lessons.item(selected[0], "values")
        if messagebox.askyesno("Подтверждение", f"Удалить занятие курсанта {vals[1]}?"):
            self.db.delete_lesson(int(vals[0]))
            self.refresh_lessons_table()

    def create_new_group(self):
        g_name = self.ent_grp_name.get().strip()
        if not g_name:
            messagebox.showwarning("Ошибка", "Введите название группы!")
            return
        try:
            price = float(self.ent_grp_price.get().strip())
            inst_id = self.inst_map.get(self.cmb_grp_inst.get())
            car_id = self.car_map.get(self.cmb_grp_car.get())
            self.db.add_study_group(g_name, self.cmb_grp_cat.get(), inst_id, car_id, date.today().strftime("%Y-%m-%d"), price)
            self.ent_grp_name.delete(0, "end")
            self.refresh_all_data()
            messagebox.showinfo("Успех", f"Учебная группа «{g_name}» добавлена!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать группу:\n{e}")

    def delete_selected_user(self):
        selected = self.tree_users.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите сотрудника в таблице!")
            return
        vals = self.tree_users.item(selected[0], "values")
        if vals[3] == "Администратор":
            messagebox.showwarning("Защита", "Нельзя удалить учетную запись Администратора!")
            return
        if messagebox.askyesno("Подтверждение", f"Удалить учетную запись {vals[1]}?"):
            self.db.delete_user(int(selected[0]))
            self.refresh_all_data()

    def _save_and_export(self, fmt, default_name, title, headers, rows):
        ext_map = {"txt": ("Текстовый файл", "*.txt"), "docx": ("Документ Word", "*.docx"), "pdf": ("Документ PDF", "*.pdf")}
        path = filedialog.asksaveasfilename(defaultextension=f".{fmt}", initialfile=default_name, filetypes=[ext_map[fmt]])
        if not path:
            return
        try:
            if fmt == "txt":
                export_table_txt(path, title, self.user_fio, headers, rows)
            elif fmt == "docx":
                export_table_docx(path, title, self.user_fio, headers, rows)
            elif fmt == "pdf":
                export_table_pdf(path, title, self.user_fio, headers, rows)
            messagebox.showinfo("Документ сформирован", f"Файл успешно сохранён:\n{path}")
        except Exception as e:
            messagebox.showerror("Ошибка экспорта", str(e))

    def export_students(self, fmt):
        headers = ["ID", "ФИО курсанта", "Телефон", "Паспорт", "Учебная группа"]
        rows = [self.tree_students.item(i, "values") for i in self.tree_students.get_children()]
        self._save_and_export(fmt, f"Список_курсантов_{date.today()}", "Ведомость контингента курсантов", headers, rows)

    def export_current_lessons(self, fmt):
        headers = ["ID", "Курсант", "Инструктор", "Дата", "Время", "Статус"]
        rows = [self.tree_lessons.item(i, "values") for i in self.tree_lessons.get_children()]
        self._save_and_export(fmt, f"Расписание_вождения_{date.today()}", "График практических занятий по вождению", headers, rows)

    def export_payments_list(self, fmt):
        headers = ["ID", "Курсант", "Группа", "Сумма (руб.)", "Скидка", "Дата", "Статус"]
        rows = [self.tree_payments.item(i, "values") for i in self.tree_payments.get_children()]
        self._save_and_export(fmt, f"Реестр_платежей_{date.today()}", "Ведомость финансовых поступлений", headers, rows)

    def export_selected_receipt(self):
        sel = self.tree_payments.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите платёж в таблице для формирования квитанции!")
            return
        pdata = self.payments_map[sel[0]]
        path = filedialog.asksaveasfilename(defaultextension=".docx", initialfile=f"Квитанция_№{pdata[0]}", filetypes=[("Документ Word", "*.docx")])
        if not path:
            return
        export_payment_receipt_docx(path, pdata, self.user_fio)
        messagebox.showinfo("Квитанция сформирована", f"Квитанция сохранена:\n{path}")
