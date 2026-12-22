#создаем перечень учебных дисциплин пользователь должен ввести какое-то кол-во дисциплин по каждой он должен иметь
#возможность добавить тему занятия это все выводится в файл 

disciplina = []


def deco_file(func):
    def wrapper():
        result = func()
        
        with open('livecode3.txt', 'w', encoding='utf-8') as f:
            f.write("дисциплины\n")
            for name in disciplina:
                f.write(f"дисциплина: {name['name']}\n")
                f.write(f"тема дисциплины: {name['tema']}\n")
        return result
    return wrapper


@deco_file
def dobavlenie_tema():
    poisk_name = input("введите дисциплину, тему которой хотите добавить: ").lower()

    for name in disciplina:
        if name['name'].lower() == poisk_name:
            tema = input("введите тему: ")
            name['tema'].append(tema)
            print("тема добавлена")
            return True

    print("дисциплина не найдена")
    return False

while True:
    print("1. ввести дисциплину")
    print("2. добавление темы для дисциплины")
    print("3. выход")

    choice = input("введите что вы хотите сделать: ")

    match choice:
        case "1":
            name = input("введите дисциплину: ")
            disciplina.append({
                'name': name,
                'tema': [],
            })
            print("дисциплина записана")

        case "2":
            if not disciplina:
                print("вначале добавь эту дисциплину")
                continue
            dobavlenie_tema()

        case "3":
            print("выход")
            break  
