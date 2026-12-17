import numpy as np


def main() -> None:
    rng = np.random.default_rng(42)

    students = [f"Студент_{i:02d}" for i in range(1, 23)]  # 22 студента
    subjects = ["Математика", "Программирование", "Физика", "Базы данных", "Английский"]

    # Матрица оценок (22 студента x 5 предметов), целые оценки от 2 до 5
    grades = rng.integers(2, 6, size=(len(students), len(subjects)))

    # 1. Средний балл каждого студента
    student_means = np.mean(grades, axis=1)

    print("=== Таблица успеваемости ===")
    header = f"{'Студент':<13} " + " ".join(f"{s[:6]:>6}" for s in subjects) + f" {'Средний':>8}"
    print(header)
    print("-" * len(header))
    for name, row, avg in zip(students, grades, student_means):
        scores = " ".join(f"{val:>6d}" for val in row)
        print(f"{name:<13} {scores} {avg:>8.2f}")

    # 2. Лучшие и худшие студенты
    max_avg = np.max(student_means)
    min_avg = np.min(student_means)
    best_students = [students[i] for i in np.where(np.isclose(student_means, max_avg))[0]]
    worst_students = [students[i] for i in np.where(np.isclose(student_means, min_avg))[0]]

    print("\n=== Лучшие и худшие студенты ===")
    print(f"Лучший средний балл ({max_avg:.2f}): {', '.join(best_students)}")
    print(f"Худший средний балл ({min_avg:.2f}): {', '.join(worst_students)}")

    # 3. Средний балл по предметам, самая простая и самая сложная дисциплина
    subject_means = np.mean(grades, axis=0)
    easiest_idx = int(np.argmax(subject_means))
    hardest_idx = int(np.argmin(subject_means))

    print("\n=== Средний балл по дисциплинам ===")
    for subj, s_avg in zip(subjects, subject_means):
        print(f"- {subj:<18}: {s_avg:.2f}")

    print(f"\nСамая простая дисциплина: {subjects[easiest_idx]} ({subject_means[easiest_idx]:.2f})")
    print(f"Самая сложная дисциплина: {subjects[hardest_idx]} ({subject_means[hardest_idx]:.2f})")

    # 4. Распределение стипендиального фонда
    # Условие допуска: средний балл >= 4.0 и отсутствие оценок ниже 3
    scholarship_fund = 100_000.0
    eligible_mask = (student_means >= 4.0) & np.all(grades >= 3, axis=1)

    print("\n=== Распределение стипендиального фонда ===")
    print(f"Фонд: {scholarship_fund:.2f}")
    if np.any(eligible_mask):
        weights = np.where(eligible_mask, student_means, 0.0)
        shares = (weights / np.sum(weights)) * scholarship_fund
        for idx in np.where(eligible_mask)[0]:
            print(
                f"- {students[idx]:<13} | средний: {student_means[idx]:.2f} | "
                f"выплата: {shares[idx]:.2f}"
            )
    else:
        print("Нет студентов, проходящих по критериям стипендии.")


if __name__ == "__main__":
    main()