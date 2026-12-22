from pathlib import Path


# --- Исключения ---
class FacultyError(Exception):
    """Базовое исключение системы управления факультетом."""


class StudentNotFoundError(FacultyError):
    """Студент с указанным ID не найден."""


class DisciplineNotFoundError(FacultyError):
    """Дисциплина не найдена."""


class SpecialtyMismatchError(FacultyError):
    """Направление/дисциплина не соответствует специальности студента или кафедре."""


class InvalidGradeError(FacultyError):
    """Некорректное значение оценки."""


class EnrollmentError(FacultyError):
    """Ошибка операции над студентом или дисциплиной."""


# --- Основные классы ---
class Discipline:
    def __init__(
        self,
        name: str,
        specialty: str,
        semester: int,
        hours: int = 72,
        department: "Department | None" = None,
    ):
        self.name = name
        self.specialty = specialty
        self.semester = semester
        self.hours = hours
        self.department = department
        # student_id -> оценка (float | None)
        self.students: dict[int, float | None] = {}

    def add_student(self, student_id: int) -> None:
        if student_id in self.students:
            raise EnrollmentError(f"Студент ID {student_id} уже записан на дисциплину '{self.name}'.")
        self.students[student_id] = None

    def remove_student(self, student_id: int) -> None:
        if student_id not in self.students:
            raise EnrollmentError(f"Студент ID {student_id} не записан на дисциплину '{self.name}'.")
        del self.students[student_id]

    def set_grade(self, student_id: int, grade: float) -> None:
        if student_id not in self.students:
            raise EnrollmentError(
                f"Нельзя выставить оценку: студент ID {student_id} не записан на дисциплину '{self.name}'."
            )
        if isinstance(grade, bool) or not isinstance(grade, (int, float)) or not (1 <= grade <= 10):
            raise InvalidGradeError("Оценка должна быть числом от 1 до 10.")
        self.students[student_id] = float(grade)

    def get_average_grade(self) -> float:
        grades = [g for g in self.students.values() if g is not None]
        return sum(grades) / len(grades) if grades else 0.0

    def __str__(self) -> str:
        dept = self.department.name if self.department else "не назначена"
        return (
            f"Дисциплина '{self.name}' | спец.: '{self.specialty}' | "
            f"семестр: {self.semester} | часы: {self.hours} | кафедра: {dept}"
        )


class Student:
    def __init__(self, student_id: int, full_name: str, specialty: str, semester: int = 1):
        self.student_id = student_id
        self.full_name = full_name
        self.specialty = specialty
        self.semester = semester
        self.is_expelled = False
        # discipline_name -> оценка (float | None)
        self.disciplines: dict[str, float | None] = {}

    def get_average_grade(self) -> float:
        grades = [g for g in self.disciplines.values() if g is not None]
        return sum(grades) / len(grades) if grades else 0.0

    def __str__(self) -> str:
        status = "Отчислен" if self.is_expelled else f"Обучается ({self.semester} сем.)"
        return f"ID {self.student_id} | {self.full_name} | спец.: '{self.specialty}' | {status}"


class Department:
    def __init__(self, name: str, head_name: str, room: str = ""):
        self.name = name
        self.head_name = head_name
        self.room = room
        # name -> Discipline
        self.disciplines: dict[str, Discipline] = {}

    def add_discipline(self, discipline: Discipline) -> None:
        discipline.department = self
        self.disciplines[discipline.name] = discipline

    def can_teach(self, discipline_name: str, specialty: str) -> bool:
        disc = self.disciplines.get(discipline_name)
        if disc is None:
            return False
        return disc.specialty.strip().lower() == specialty.strip().lower()

    def __str__(self) -> str:
        room_info = f", ауд. {self.room}" if self.room else ""
        return f"Кафедра '{self.name}' (зав. каф.: {self.head_name}{room_info})"


class Faculty:
    def __init__(self, name: str, dean: str = "", specialties: list[str] | None = None):
        self.name = name
        self.dean = dean
        self.specialties: list[str] = list(specialties) if specialties else []
        # department_name -> Department
        self.departments: dict[str, Department] = {}
        # student_id -> Student
        self.students: dict[int, Student] = {}
        self._next_student_id = 1

    def add_specialty(self, specialty: str) -> None:
        if specialty not in self.specialties:
            self.specialties.append(specialty)

    def add_department(self, department: Department) -> None:
        self.departments[department.name] = department
        for disc in department.disciplines.values():
            disc.department = department

    def get_student(self, student_id: int) -> Student:
        student = self.students.get(student_id)
        if student is None:
            raise StudentNotFoundError(f"Студент с ID {student_id} не найден.")
        return student

    def _find_discipline_for_specialty(self, discipline_name: str, specialty: str) -> Discipline | None:
        for dept in self.departments.values():
            if dept.can_teach(discipline_name, specialty):
                return dept.disciplines[discipline_name]
        return None

    def _find_any_discipline(self, discipline_name: str) -> Discipline | None:
        for dept in self.departments.values():
            if discipline_name in dept.disciplines:
                return dept.disciplines[discipline_name]
        return None

    # 1. Зачисление студента на определённую специальность факультета
    def enroll_student(self, full_name: str, specialty: str) -> Student:
        if not full_name.strip():
            raise ValueError("ФИО студента не может быть пустым.")
        matched_spec = next(
            (s for s in self.specialties if s.lower() == specialty.strip().lower()),
            None,
        )
        if matched_spec is None:
            raise SpecialtyMismatchError(
                f"Специальность '{specialty}' не предусмотрена на факультете '{self.name}'."
            )
        student = Student(
            student_id=self._next_student_id,
            full_name=full_name.strip(),
            specialty=matched_spec,
            semester=1,
        )
        self.students[student.student_id] = student
        self._next_student_id += 1
        return student

    # 2. Отчисление студента
    def expel_student(self, student_id: int) -> None:
        student = self.get_student(student_id)
        if student.is_expelled:
            raise EnrollmentError(f"Студент '{student.full_name}' (ID {student_id}) уже отчислен.")
        student.is_expelled = True

    # 3. Добавление студента для изучения дисциплины с проверкой кафедры и специальности
    def enroll_student_in_discipline(self, student_id: int, discipline_name: str) -> None:
        student = self.get_student(student_id)
        if student.is_expelled:
            raise EnrollmentError("Отчисленный студент не может записываться на дисциплины.")

        any_disc = self._find_any_discipline(discipline_name)
        if any_disc is None:
            raise DisciplineNotFoundError(f"Дисциплина '{discipline_name}' не найдена.")

        discipline = self._find_discipline_for_specialty(discipline_name, student.specialty)
        if discipline is None:
            raise SpecialtyMismatchError(
                f"Курс '{discipline_name}' не читается ни одной кафедрой для специальности "
                f"'{student.specialty}'."
            )

        discipline.add_student(student_id)
        student.disciplines[discipline.name] = None

    # 4. Удаление студента из списка изучающих дисциплину
    def remove_student_from_discipline(self, student_id: int, discipline_name: str) -> None:
        student = self.get_student(student_id)
        if discipline_name not in student.disciplines:
            raise EnrollmentError(
                f"Студент ID {student_id} не числится в списке изучающих дисциплину '{discipline_name}'."
            )

        discipline = self._find_any_discipline(discipline_name)
        if discipline is not None and student_id in discipline.students:
            discipline.remove_student(student_id)

        del student.disciplines[discipline_name]

    # 5. Выставление отметки студенту за изученную дисциплину
    def set_grade(self, student_id: int, discipline_name: str, grade: float) -> None:
        student = self.get_student(student_id)
        if student.is_expelled:
            raise EnrollmentError("Нельзя выставить оценку отчисленному студенту.")

        if discipline_name not in student.disciplines:
            raise EnrollmentError(
                f"Нельзя выставить оценку: студент ID {student_id} не записан на курс '{discipline_name}'."
            )

        discipline = self._find_discipline_for_specialty(discipline_name, student.specialty)
        if discipline is None:
            raise SpecialtyMismatchError(
                f"Курс '{discipline_name}' не соответствует специальности студента '{student.specialty}'."
            )

        discipline.set_grade(student_id, grade)
        student.disciplines[discipline_name] = float(grade)

    # 6. Перевод студента в следующий семестр при успешном изучении всех дисциплин
    def advance_semester(self, student_id: int, min_passing_grade: float = 4.0) -> int:
        student = self.get_student(student_id)
        if student.is_expelled:
            raise EnrollmentError("Отчисленный студент не может быть переведён в следующий семестр.")

        if not student.disciplines:
            raise EnrollmentError("У студента нет дисциплин для перевода в следующий семестр.")

        for disc_name, grade in student.disciplines.items():
            if grade is None:
                raise EnrollmentError(
                    f"Невозможно перевести в следующий семестр: по дисциплине '{disc_name}' нет оценки."
                )
            if grade < min_passing_grade:
                raise EnrollmentError(
                    f"Невозможно перевести в следующий семестр: оценка {grade} по дисциплине "
                    f"'{disc_name}' ниже проходного балла ({min_passing_grade})."
                )

        student.semester += 1
        return student.semester

    # Ведомость успеваемости по конкретному студенту -> текстовый файл
    def generate_student_report(self, student_id: int, output_dir: Path = Path("reports")) -> Path:
        student = self.get_student(student_id)
        output_dir.mkdir(parents=True, exist_ok=True)
        report_path = output_dir / f"statement_student_{student.student_id}.txt"

        lines = [
            f"ВЕДОМОСТЬ УСПЕВАЕМОСТИ СТУДЕНТА",
            f"Факультет: {self.name}",
            f"Студент: {student.full_name} (ID: {student.student_id})",
            f"Специальность: {student.specialty}",
            f"Текущий семестр: {student.semester}",
            f"Статус: {'Отчислен' if student.is_expelled else 'Обучается'}",
            "-" * 50,
            "Дисциплины и оценки:",
        ]

        if not student.disciplines:
            lines.append("  Дисциплины отсутствуют.")
        else:
            for disc_name, grade in student.disciplines.items():
                disc = self._find_discipline_for_specialty(disc_name, student.specialty) or self._find_any_discipline(disc_name)
                dept_name = disc.department.name if (disc and disc.department) else "Не указана"
                grade_text = f"{grade:.1f}" if grade is not None else "оценка не выставлена"
                lines.append(f"  - {disc_name} | Кафедра: {dept_name} | Оценка: {grade_text}")

        lines.append("-" * 50)
        lines.append(f"Средний балл: {student.get_average_grade():.2f}")

        with open(report_path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")

        return report_path


def create_sample_faculty() -> Faculty:
    faculty = Faculty(
        name="Факультет информационных технологий",
        dean="Смирнов В.П.",
        specialties=["Прикладная информатика", "Кибербезопасность"],
    )

    dept_it = Department("Кафедра программной инженерии", "Иванова Е.А.", "304")
    dept_sec = Department("Кафедра информационной безопасности", "Козлов Д.М.", "412")

    dept_it.add_discipline(Discipline("Программирование на Python", "Прикладная информатика", 1, 108))
    dept_it.add_discipline(Discipline("Алгоритмы и структуры данных", "Прикладная информатика", 1, 96))
    dept_it.add_discipline(Discipline("Базы данных", "Прикладная информатика", 2, 84))

    dept_sec.add_discipline(Discipline("Криптографические методы", "Кибербезопасность", 1, 108))
    dept_sec.add_discipline(Discipline("Безопасность компьютерных сетей", "Кибербезопасность", 1, 96))

    faculty.add_department(dept_it)
    faculty.add_department(dept_sec)

    st1 = faculty.enroll_student("Анна Волкова", "Прикладная информатика")
    faculty.enroll_student_in_discipline(st1.student_id, "Программирование на Python")
    faculty.set_grade(st1.student_id, "Программирование на Python", 9)

    return faculty


def prompt_student_id() -> int:
    raw = input("Введите ID студента: ").strip()
    if not raw.isdigit():
        raise ValueError("ID студента должен быть целым положительным числом.")
    return int(raw)


def prompt_grade() -> float:
    raw = input("Введите оценку: ").strip().replace(",", ".")
    try:
        return float(raw)
    except ValueError as exc:
        raise InvalidGradeError("Оценка должна быть числом.") from exc


def print_menu(student: Student | None) -> None:
    print("\n================ МЕНЮ ФАКУЛЬТЕТА ================")
    if student is not None:
        print(f"Текущий студент: {student}")
    else:
        print("Текущий студент: не выбран")
    print("1. Выбрать студента по ID")
    print("2. Зачислить нового студента на специальность")
    print("3. Отчислить студента")
    print("4. Записать студента на дисциплину")
    print("5. Удалить студента с дисциплины")
    print("6. Выставить оценку студенту за дисциплину")
    print("7. Перевести студента в следующий семестр")
    print("8. Сформировать ведомость успеваемости студента (.txt)")
    print("9. Показать всех студентов и доступные дисциплины")
    print("0. Выход")


def main() -> None:
    faculty = create_sample_faculty()
    selected_student_id: int | None = None

    while True:
        current_student = (
            faculty.students.get(selected_student_id)
            if selected_student_id is not None
            else None
        )
        print_menu(current_student)
        choice = input("Выберите пункт меню: ").strip()

        try:
            if choice == "0":
                print("Выход из программы.")
                break

            elif choice == "1":
                sid = prompt_student_id()
                student = faculty.get_student(sid)
                selected_student_id = student.student_id
                print(f"Выбран студент: {student}")

            elif choice == "2":
                full_name = input("Введите ФИО студента: ").strip()
                print("Специальности факультета:", ", ".join(faculty.specialties))
                specialty = input("Введите специальность: ").strip()
                student = faculty.enroll_student(full_name, specialty)
                selected_student_id = student.student_id
                print(f"Студент зачислен: {student}")

            elif choice in {"3", "4", "5", "6", "7", "8"}:
                if selected_student_id is None:
                    selected_student_id = prompt_student_id()
                student = faculty.get_student(selected_student_id)

                if choice == "3":
                    faculty.expel_student(student.student_id)
                    print(f"Студент {student.full_name} (ID {student.student_id}) отчислен.")

                elif choice == "4":
                    disc_name = input("Введите название дисциплины: ").strip()
                    faculty.enroll_student_in_discipline(student.student_id, disc_name)
                    print(f"Студент записан на дисциплину '{disc_name}'.")

                elif choice == "5":
                    disc_name = input("Введите название дисциплины: ").strip()
                    faculty.remove_student_from_discipline(student.student_id, disc_name)
                    print(f"Студент удалён с дисциплины '{disc_name}'.")

                elif choice == "6":
                    disc_name = input("Введите название дисциплины: ").strip()
                    grade = prompt_grade()
                    faculty.set_grade(student.student_id, disc_name, grade)
                    print(f"Студенту выставлена оценка {grade} по дисциплине '{disc_name}'.")

                elif choice == "7":
                    new_sem = faculty.advance_semester(student.student_id)
                    print(f"Студент переведён на {new_sem}-й семестр.")

                elif choice == "8":
                    path = faculty.generate_student_report(student.student_id)
                    print(f"Ведомость сохранена в файл: {path}")

            elif choice == "9":
                print("\n--- Студенты ---")
                if not faculty.students:
                    print("Студентов пока нет.")
                for st in faculty.students.values():
                    print(f"  {st} | Средний балл: {st.get_average_grade():.2f} | Курсы: {st.disciplines}")

                print("\n--- Кафедры и дисциплины ---")
                for dept in faculty.departments.values():
                    print(f"  {dept}")
                    for disc in dept.disciplines.values():
                        print(f"    - {disc}")

            else:
                print("Неверный выбор пункта меню.")

        except FacultyError as exc:
            print(f"Ошибка: {exc}")
        except ValueError as exc:
            print(f"Ошибка ввода: {exc}")


if __name__ == "__main__":
    main()