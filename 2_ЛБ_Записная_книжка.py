NB = []
while True:
    comm = input('Ввести новый контакт (1)\n\
Редактировать контакт (2)\n\
Поиск контакта (3)\n\
Вывести все контакты (4)\n\
Удалить контакт (5)\n\
Выход (6)\n')
    fl = 0
    match comm:
        case '1':
            cont_name = input('Имя: ')
            cont_numner = input('Телефон: ')
            cont_address = input('Адрес: ')
            new_cont = {"Имя": cont_name, "Телефон": cont_numner, "Адрес": cont_address}
            NB.append(new_cont)
            print("Вы успешно создали новый контакт")

        case '2':
            if len(NB) == 0:
                print("Записная книжка пуста. Редактировать нечего\n")
                continue
            for i in range(len(NB)):
                print(f'{str(NB[i]).replace("{", "").replace("}", "").replace("'", "")} ({i+1})')
            try:
                ind_cont = int(input("Выберете контакт для редактирования и введите его индекс:\n")) -1
                ind_param = int(input(f"Какой параметр вы хотите поменять?\
\nИмя: {NB[ind_cont]["Имя"]} (1)\nНомер: {NB[ind_cont]["Телефон"]} (2)\nАдрес: {NB[ind_cont]["Адрес"]} (3)\n"))
                trans_param = {1: "Имя", 2: "Телефон", 3: "Адрес"}
                NB[ind_cont][trans_param[ind_param]] = input("Введите новое значение параметра:\n")
                print(f"{trans_param[ind_param]} контакта успешно изменен\n")
            except:
                print('Неправльно введен индекс контакта или номер команды')

        case '3':
            search = input('Введите поисковое слово:\n').lower()
            print("Найденные контакты:")
            len_ser = len(search)
            found_cont = []
            for i in range(len(NB)):
                cont_now = NB[i]
                q1 = len(cont_now["Имя"])
                cond1, cond2, cond3 = False, False, False
                if q1 >= len_ser:
                    cond1 = any(cont_now["Имя"][l:len_ser+l].lower() == search for l in range(q1-len_ser+1))
                q2 = len(cont_now["Телефон"])
                if q2 >= len_ser:
                    cond2 = any(cont_now["Телефон"][l:len_ser+l].lower() == search for l in range(q2-len_ser+1))
                q3 = len(cont_now["Адрес"])
                if q3 >= len_ser:
                    cond3 = any(cont_now["Адрес"][l:len_ser+l].lower() == search for l in range(q3-len_ser+1))
                if cond1 or cond2 or cond3:
                    found_cont.append(cont_now)
            for i in range(len(found_cont)):
                print(str(found_cont[i]).replace("{", "").replace("}", "").replace("'", ""))
            if found_cont == []:
                print(f"По запросу \"{search}\" ничего не найдено")

        case '4':
            print("Список всех контактов:")
            for i in range(len(NB)):
                print(str(NB[i]).replace("{", "").replace("}", "").replace("'", ""))

        case '5':
            if len(NB) == 0:
                print("Записная книжка пуста. Удалять нечего\n")
                continue
            for i in range(len(NB)):
                print(f'{str(NB[i]).replace("{", "").replace("}", "").replace("'", "")} ({i+1})')
            try:
                ind_cont = int(input("Выберете контакт для удаление и введите его индекс:\n")) -1
                if not(bool(int(input(f"Вы точно хоите удалить контакт '{NB[ind_cont]["Имя"]}'?\
\nДа (1)\nНет (2)\n")) -1)):
                    del NB[ind_cont]
                    print("Контакт успешно удален\n")
            except:
                print('Неправльно введен индекс контакта или номер команды')
                
        case '6':
            exit()
        case _:
            print('Необхадимо вести натуральное число от 1 до 6')
    print("\nВведите любой символ для перехода в меню")
    input()