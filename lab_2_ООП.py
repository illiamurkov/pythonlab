class student:
    def __init__(self, student_id, name, specialty):
        self.student_id = student_id
        self.name = name
        self.specialty = specialty
        self.semester = 1  # т.к. учеба с первлго сема
        self.disciplines = {}  # словарь оценок
        self.is_expelled = False

class discipline:
    def __init__(self, name, department, specialty, semester):
        self.name = name
        self.department = department
        self.specialty = specialty
        self.semester = semester
        self.students = {}  # словарь под оценку студента по student_id

    def add_student(self, student_id):
        #Добавляем студента на дисциплину (без оценки)
        if student_id not in self.students:
            self.students[student_id] = None
    
    def set_grade(self, student_id, grade):
        #Выставляем оценку студенту
        if student_id not in self.students:
            raise ValueError(f"Студент #{student_id} не записан на дисциплину")
        self.students[student_id] = grade
    
    def get_average_grade(self):
        #Средний балл по дисциплине
        grades = [g for g in self.students.values() if g is not None]
        if not grades:
            return 0.0
        return sum(grades) / len(grades) 