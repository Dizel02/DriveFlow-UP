import hashlib
import mysql.connector

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "database": "autoschool_up_db",
    "user": "root",
    "password": ""
}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class Database:
    def __init__(self):
        self.config = DB_CONFIG

    def get_connection(self):
        return mysql.connector.connect(**self.config)

    def init_tables(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS Roles (
                id_role INT AUTO_INCREMENT PRIMARY KEY,
                role_name VARCHAR(50) NOT NULL UNIQUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Branches (
                id_branch INT AUTO_INCREMENT PRIMARY KEY,
                address VARCHAR(255) NOT NULL,
                phone VARCHAR(20)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Instructors (
                id_instructor INT AUTO_INCREMENT PRIMARY KEY,
                fio VARCHAR(150) NOT NULL,
                phone VARCHAR(20),
                experience_years INT CHECK (experience_years >= 0)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Users (
                id_user INT AUTO_INCREMENT PRIMARY KEY,
                login VARCHAR(50) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                id_role INT,
                fio VARCHAR(150) NOT NULL,
                id_instructor INT NULL,
                FOREIGN KEY (id_role) REFERENCES Roles(id_role) ON DELETE RESTRICT,
                FOREIGN KEY (id_instructor) REFERENCES Instructors(id_instructor) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Cars (
                id_car INT AUTO_INCREMENT PRIMARY KEY,
                model VARCHAR(100) NOT NULL,
                gov_number VARCHAR(20) NOT NULL UNIQUE,
                transmission_type VARCHAR(10) CHECK (transmission_type IN ('МКПП', 'АКПП'))
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS StudyGroups (
                id_group INT AUTO_INCREMENT PRIMARY KEY,
                group_name VARCHAR(50) NOT NULL UNIQUE,
                category VARCHAR(2) CHECK (category IN ('A', 'B', 'C', 'D')),
                id_instructor INT,
                id_car INT,
                start_date DATE NOT NULL,
                base_price DECIMAL(10, 2) NOT NULL CHECK (base_price >= 0),
                FOREIGN KEY (id_instructor) REFERENCES Instructors(id_instructor) ON DELETE SET NULL,
                FOREIGN KEY (id_car) REFERENCES Cars(id_car) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Students (
                id_student INT AUTO_INCREMENT PRIMARY KEY,
                fio VARCHAR(150) NOT NULL,
                phone VARCHAR(20),
                passport_data VARCHAR(50),
                id_group INT,
                FOREIGN KEY (id_group) REFERENCES StudyGroups(id_group) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Discounts (
                id_discount INT AUTO_INCREMENT PRIMARY KEY,
                discount_name VARCHAR(100) NOT NULL,
                percentage INT CHECK (percentage >= 0 AND percentage <= 100),
                is_active BOOLEAN DEFAULT TRUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS DrivingLessons (
                id_lesson INT AUTO_INCREMENT PRIMARY KEY,
                id_student INT,
                lesson_date DATE NOT NULL,
                lesson_time TIME NOT NULL,
                hours_count INT DEFAULT 2,
                status VARCHAR(20) DEFAULT 'Запланировано',
                FOREIGN KEY (id_student) REFERENCES Students(id_student) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS Payments (
                id_payment INT AUTO_INCREMENT PRIMARY KEY,
                id_student INT,
                amount DECIMAL(10, 2) NOT NULL,
                payment_date DATE NOT NULL,
                id_discount INT,
                payment_status VARCHAR(20),
                FOREIGN KEY (id_student) REFERENCES Students(id_student) ON DELETE CASCADE,
                FOREIGN KEY (id_discount) REFERENCES Discounts(id_discount) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        ]

        conn = self.get_connection()
        cur = conn.cursor()
        for q in queries:
            cur.execute(q)

        cur.execute("SELECT COUNT(*) FROM Roles;")
        (roles_count,) = cur.fetchone()
        if roles_count == 0:
            cur.execute("INSERT INTO Roles (role_name) VALUES ('Администратор'), ('Менеджер'), ('Инструктор');")
            cur.execute("INSERT INTO Branches (address, phone) VALUES ('г. Кострома, ул. Советская, д. 45', '+7 (4942) 31-22-10');")
            cur.execute("INSERT INTO Instructors (fio, phone, experience_years) VALUES ('Петров Сергей Иванович', '+79001112233', 12), ('Волков Алексей Николаевич', '+79002223344', 8), ('Морозова Елена Викторовна', '+79003334455', 10);")
            cur.execute("INSERT INTO Cars (model, gov_number, transmission_type) VALUES ('Hyundai Solaris', 'А123ВС44', 'МКПП'), ('Kia Rio', 'В456ОР44', 'АКПП'), ('Lada Granta', 'Е789КХ44', 'МКПП');")

            cur.execute("INSERT INTO Users (login, password_hash, id_role, fio, id_instructor) VALUES (%s, %s, 1, 'Столяров А.С.', NULL);", ("admin1", hash_password("admin123")))
            cur.execute("INSERT INTO Users (login, password_hash, id_role, fio, id_instructor) VALUES (%s, %s, 1, 'Завиялов П.Н.', NULL);", ("admin2", hash_password("admin123")))
            cur.execute("INSERT INTO Users (login, password_hash, id_role, fio, id_instructor) VALUES (%s, %s, 2, 'Козлова Е.П.', NULL);", ("user", hash_password("user123")))
            cur.execute("INSERT INTO Users (login, password_hash, id_role, fio, id_instructor) VALUES (%s, %s, 3, 'Петров Сергей Иванович', 1);", ("inst1", hash_password("inst123")))

            cur.execute("INSERT INTO StudyGroups (group_name, category, id_instructor, id_car, start_date, base_price) VALUES ('Группа Б-101', 'B', 1, 1, '2026-11-01', 35000), ('Группа Б-102 (АКПП)', 'B', 2, 2, '2026-11-15', 38000), ('Группа А-201', 'A', 3, 3, '2026-12-01', 22000);")
            cur.execute("INSERT INTO Discounts (discount_name, percentage, is_active) VALUES ('Студенческая', 10, TRUE), ('Приведи друга', 15, TRUE);")
            cur.execute("INSERT INTO Students (fio, phone, passport_data, id_group) VALUES ('Соколов Дмитрий Андреевич', '+79105554433', '3418 654321', 1), ('Бурков Роберт Владимирович', '+79109234537', '3415 345732', 1), ('Сукманов Матвей Евгеньевич', '+79101992345', '3412 432745', 3);")
            cur.execute("INSERT INTO DrivingLessons (id_student, lesson_date, lesson_time, status) VALUES (1, CURDATE(), '10:00:00', 'Запланировано'), (2, CURDATE(), '14:00:00', 'Запланировано'), (3, CURDATE(), '12:00:00', 'Проведено');")
            cur.execute("INSERT INTO Payments (id_student, amount, payment_date, id_discount, payment_status) VALUES (1, 15000.00, CURDATE(), NULL, 'Частичная оплата');")

        conn.commit()
        cur.close()
        conn.close()
    def check_auth(self, login, password):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id_role, fio, id_instructor FROM Users WHERE login = %s AND password_hash = %s;",
            (login, hash_password(password))
        )
        res = cur.fetchone()
        cur.close()
        conn.close()
        return res

    def register_user(self, fio, login, password, role_id=2):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM Users WHERE login = %s;", (login,))
        (cnt,) = cur.fetchone()
        if cnt > 0:
            cur.close()
            conn.close()
            return False, "Пользователь с таким логином уже существует!"

        inst_id = None
        if role_id == 3:
            cur.execute("INSERT INTO Instructors (fio, phone, experience_years) VALUES (%s, '', 1);", (fio,))
            inst_id = cur.lastrowid

        cur.execute(
            "INSERT INTO Users (login, password_hash, id_role, fio, id_instructor) VALUES (%s, %s, %s, %s, %s);",
            (login, hash_password(password), role_id, fio, inst_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        return True, "Регистрация прошла успешно! Теперь вы можете войти."

    def get_students_filtered(self, search_text="", group_filter="Все группы", sort_by="По ID"):
        conn = self.get_connection()
        cur = conn.cursor()
        query = """
            SELECT s.id_student, s.fio, s.phone, s.passport_data, COALESCE(g.group_name, 'Без группы'), s.id_group
            FROM Students s
            LEFT JOIN StudyGroups g ON s.id_group = g.id_group
            WHERE 1=1
        """
        params = []
        if search_text.strip():
            query += " AND (s.fio LIKE %s OR s.phone LIKE %s)"
            like_val = f"%{search_text.strip()}%"
            params.extend([like_val, like_val])

        if group_filter and group_filter != "Все группы":
            query += " AND g.group_name = %s"
            params.append(group_filter)

        order_map = {
            "По ID": "s.id_student ASC",
            "По ФИО (А -> Я)": "s.fio ASC",
            "По ФИО (Я -> А)": "s.fio DESC",
            "По группе": "g.group_name ASC, s.fio ASC"
        }
        query += f" ORDER BY {order_map.get(sort_by, 's.id_student ASC')};"

        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def get_groups_list(self):
        conn = self.get_connection()
        cur = conn.cursor()
        query = """
            SELECT g.id_group, g.group_name, g.base_price, g.category,
                   COALESCE(i.fio, 'Не назначен'), COALESCE(c.model, 'Без авто'), g.start_date
            FROM StudyGroups g
            LEFT JOIN Instructors i ON g.id_instructor = i.id_instructor
            LEFT JOIN Cars c ON g.id_car = c.id_car
            ORDER BY g.id_group ASC;
        """
        cur.execute(query)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def add_study_group(self, group_name, category, instructor_id, car_id, start_date, base_price):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO StudyGroups (group_name, category, id_instructor, id_car, start_date, base_price)
               VALUES (%s, %s, %s, %s, %s, %s);""",
            (group_name, category, instructor_id, car_id, start_date, base_price)
        )
        conn.commit()
        cur.close()
        conn.close()

    def get_instructors_and_cars(self):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id_instructor, fio, phone, experience_years FROM Instructors ORDER BY id_instructor;")
        instructors = cur.fetchall()
        cur.execute("SELECT id_car, model, gov_number, transmission_type FROM Cars ORDER BY id_car;")
        cars = cur.fetchall()
        cur.close()
        conn.close()
        return instructors, cars

    def add_student(self, fio, phone, passport, group_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Students (fio, phone, passport_data, id_group) VALUES (%s, %s, %s, %s);",
            (fio, phone, passport, group_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    def update_student(self, student_id, fio, phone, passport, group_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE Students SET fio = %s, phone = %s, passport_data = %s, id_group = %s WHERE id_student = %s;",
            (fio, phone, passport, group_id, student_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    def delete_student(self, student_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM Students WHERE id_student = %s;", (student_id,))
        conn.commit()
        cur.close()
        conn.close()
    def get_active_discounts(self):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id_discount, discount_name, percentage FROM Discounts WHERE is_active = TRUE;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def get_student_balance(self, student_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT COALESCE(g.base_price, 0), COALESCE(SUM(p.amount), 0)
            FROM Students s
            LEFT JOIN StudyGroups g ON s.id_group = g.id_group
            LEFT JOIN Payments p ON s.id_student = p.id_student
            WHERE s.id_student = %s
            GROUP BY s.id_student, g.base_price;
        """, (student_id,))
        res = cur.fetchone()
        cur.close()
        conn.close()
        if not res:
            return 0.0, 0.0, 0.0
        base_price, paid = float(res[0]), float(res[1])
        debt = max(0.0, base_price - paid)
        return base_price, paid, debt

    def register_payment_with_discount(self, student_id, final_amount, discount_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Payments (id_student, amount, payment_date, id_discount, payment_status) VALUES (%s, %s, CURDATE(), %s, 'Оплачено');",
            (student_id, final_amount, discount_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    def get_all_payments(self, search_student=""):
        conn = self.get_connection()
        cur = conn.cursor()
        query = """
            SELECT p.id_payment, s.fio, COALESCE(g.group_name, '-'), p.amount,
                   COALESCE(d.discount_name, 'Без скидки'), p.payment_date, p.payment_status
            FROM Payments p
            JOIN Students s ON p.id_student = s.id_student
            LEFT JOIN StudyGroups g ON s.id_group = g.id_group
            LEFT JOIN Discounts d ON p.id_discount = d.id_discount
            WHERE 1=1
        """
        params = []
        if search_student.strip():
            query += " AND s.fio LIKE %s"
            params.append(f"%{search_student.strip()}%")
        query += " ORDER BY p.id_payment DESC;"
        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def schedule_lesson_safe(self, student_id, date_str, time_str):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT g.id_instructor FROM Students s
            JOIN StudyGroups g ON s.id_group = g.id_group
            WHERE s.id_student = %s;
        """, (student_id,))
        res = cur.fetchone()
        if not res:
            cur.close()
            conn.close()
            return False, "Студент не прикреплен к группе с инструктором!"

        (instructor_id,) = res
        if not instructor_id:
            cur.close()
            conn.close()
            return False, "За группой не закреплен инструктор!"

        cur.execute("""
            SELECT COUNT(*) FROM DrivingLessons dl
            JOIN Students s ON dl.id_student = s.id_student
            JOIN StudyGroups g ON s.id_group = g.id_group
            WHERE g.id_instructor = %s AND dl.lesson_date = %s AND dl.lesson_time = %s AND dl.status != 'Отменено';
        """, (instructor_id, date_str, time_str))
        (conflicts,) = cur.fetchone()
        if conflicts > 0:
            cur.close()
            conn.close()
            return False, "Отказ: У инструктора уже назначено занятие на это время!"

        cur.execute(
            "INSERT INTO DrivingLessons (id_student, lesson_date, lesson_time, status) VALUES (%s, %s, %s, 'Запланировано');",
            (student_id, date_str, time_str)
        )
        conn.commit()
        cur.close()
        conn.close()
        return True, "Занятие успешно запланировано! Конфликтов нет."

    def get_lessons_filtered(self, instructor_filter="Все инструкторы", status_filter="Все статусы", sort_desc=True, only_instructor_id=None):
        conn = self.get_connection()
        cur = conn.cursor()
        query = """
            SELECT dl.id_lesson, s.fio, COALESCE(i.fio, 'Не назначен'), dl.lesson_date, dl.lesson_time, dl.status
            FROM DrivingLessons dl
            JOIN Students s ON dl.id_student = s.id_student
            LEFT JOIN StudyGroups g ON s.id_group = g.id_group
            LEFT JOIN Instructors i ON g.id_instructor = i.id_instructor
            WHERE 1=1
        """
        params = []
        if only_instructor_id is not None:
            query += " AND g.id_instructor = %s"
            params.append(only_instructor_id)
        elif instructor_filter and instructor_filter != "Все инструкторы":
            query += " AND i.fio = %s"
            params.append(instructor_filter)

        if status_filter and status_filter != "Все статусы":
            query += " AND dl.status = %s"
            params.append(status_filter)

        order_dir = "DESC" if sort_desc else "ASC"
        query += f" ORDER BY dl.lesson_date {order_dir}, dl.lesson_time {order_dir};"
        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def set_lesson_status(self, lesson_id, new_status):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE DrivingLessons SET status = %s WHERE id_lesson = %s;", (new_status, lesson_id))
        conn.commit()
        cur.close()
        conn.close()

    def get_all_users(self):
        conn = self.get_connection()
        cur = conn.cursor()
        query = """
            SELECT u.id_user, u.fio, u.login, r.role_name
            FROM Users u
            JOIN Roles r ON u.id_role = r.id_role
            ORDER BY u.id_user ASC;
        """
        cur.execute(query)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    def delete_user(self, user_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM Users WHERE id_user = %s AND id_role != 1;", (user_id,))
        conn.commit()
        cur.close()
        conn.close()

    def update_lesson_safe(self, lesson_id, new_date, new_time):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT g.id_instructor FROM DrivingLessons dl
            JOIN Students s ON dl.id_student = s.id_student
            JOIN StudyGroups g ON s.id_group = g.id_group
            WHERE dl.id_lesson = %s;
        """, (lesson_id,))
        res = cur.fetchone()
        if not res:
            cur.close()
            conn.close()
            return False, "Запись не найдена!"

        (instructor_id,) = res
        cur.execute("""
            SELECT COUNT(*) FROM DrivingLessons dl
            JOIN Students s ON dl.id_student = s.id_student
            JOIN StudyGroups g ON s.id_group = g.id_group
            WHERE g.id_instructor = %s AND dl.lesson_date = %s AND dl.lesson_time = %s
              AND dl.id_lesson != %s AND dl.status != 'Отменено';
        """, (instructor_id, new_date, new_time, lesson_id))
        (conflicts,) = cur.fetchone()
        if conflicts > 0:
            cur.close()
            conn.close()
            return False, "Отказ: У инструктора уже есть занятие на это новое время!"

        cur.execute(
            "UPDATE DrivingLessons SET lesson_date = %s, lesson_time = %s WHERE id_lesson = %s;",
            (new_date, new_time, lesson_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        return True, "Запись на вождение успешно перенесена!"

    def delete_lesson(self, lesson_id):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM DrivingLessons WHERE id_lesson = %s;", (lesson_id,))
        conn.commit()
        cur.close()
        conn.close()
