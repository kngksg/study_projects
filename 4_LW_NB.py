from tkinter import *
import json

root = Tk()
root.title('Address book')
root.geometry('300x500')
root.resizable(width=False, height=True)
root.iconbitmap('book.ico')


with open('Saves_for_NB/main_save.json', 'r') as f:
    try:
        NB = json.load(f)
    except (json.JSONDecodeError):
        NB = []
    visual_NB = [f'{cont["Name"]}, {cont["Phone"]}, {cont["Address"]}' for cont in NB]

print(NB)
print([f'{cont["Name"]}, {cont["Phone"]}, {cont["Address"]}' for cont in NB])

def add_cont():
    global NB
    global visual_NB
    name = NC_Entry_Name.get()
    phone = NC_Entry_Phone.get()
    address = NC_Entry_Address.get()
    if name != "" and phone != "" and address != "":
        NC_Entry_Name['bg'], NC_Entry_Phone['bg'], NC_Entry_Address['bg'] = 'white', 'white', 'white'
        new_cont = {"Name": name, "Phone": phone, "Address": address}
        NB.append(new_cont)
        print(NB)
        with open('Saves_for_NB/main_save.json', 'w', encoding='utf-8') as f:
            json.dump(NB, f)
        c_str = f'{name}, {phone}, {address}'
        visual_NB.append(c_str)
        AC_Label.config(text='\n'.join(visual_NB))
        NC_Entry_Name.delete(0, END)
        NC_Entry_Phone.delete(0, END)
        NC_Entry_Address.delete(0, END)
    else:
        if name == '': NC_Entry_Name.config(bg="#D33732")
        if phone == '': NC_Entry_Phone.config(bg='#D33732')
        if address == '': NC_Entry_Address.config(bg='#D33732')

def find_cont():
    fc = []
    for c in NB:
        if FC_Entry_Name.get().lower() in c['Name'].lower() and FC_Entry_Name.get() != '':
            fc.append(f'{c['Name']}, {c['Phone']}, {c['Address']}')
            print(f'*{c['Name'].lower()}*')
    FC_Label.config(text=f'{'\n'.join(fc)}')

import json
import tkinter as tk
from tkinter import END, Toplevel, messagebox


def edit():
    global NB
    global visual_NB

    window_edit_menu = Toplevel(root)
    window_edit_menu.title("Edit")
    window_edit_menu.geometry("350x550")
    window_edit_menu.grab_set()

    Edit_Label_Main = tk.Label(window_edit_menu, text="Выберите контакт:", font=("Arial", 10))
    Edit_Label_Main.pack(pady=5)

    Edit_list = tk.Listbox(window_edit_menu, width=50, height=8)
    Edit_list.pack(pady=5)

    for id, contact in enumerate(NB, start=1):
        Edit_list.insert(END, f"{id}. {contact['Name']}, {contact['Phone']}, {contact['Address']}")

    Edit_Label_Choose = tk.Label(window_edit_menu, text="Введите номер контакта:")
    Edit_Label_Choose.pack(pady=2)

    Edit_Entry_N = tk.Entry(window_edit_menu, width=10)
    Edit_Entry_N.pack(pady=2)

    select = []

    window_edit_additionally = tk.Frame(window_edit_menu)

    tk.Label(window_edit_additionally, text="Имя:").pack(pady=1)
    Edit_Entry_Name = tk.Entry(window_edit_additionally)
    Edit_Entry_Name.pack(pady=2)

    tk.Label(window_edit_additionally, text="Телефон:").pack(pady=1)
    Edit_Entry_Phone = tk.Entry(window_edit_additionally)
    Edit_Entry_Phone.pack(pady=2)

    tk.Label(window_edit_additionally, text="Адрес:").pack(pady=1)
    Edit_Entry_Address = tk.Entry(window_edit_additionally)
    Edit_Entry_Address.pack(pady=2)

    def save_chages():
        id = select[0]

        name = Edit_Entry_Name.get()
        phone = Edit_Entry_Phone.get()
        address = Edit_Entry_Address.get()
        if name != "" and phone != "" and address != "":
            NB[id] = {"Name": name, "Phone": phone, "Address": address}
            with open("Saves_for_NB/main_save.txt", "w", encoding="utf-8") as f:
                json.dump(NB, f)
            visual_NB[id] = f"{name}, {phone}, {address}"
            AC_Label.config(text=f"{'\n'.join(visual_NB)}")
            messagebox.showinfo("Успех", "Контакт изменен")
            window_edit_menu.destroy()
        else:
            messagebox.showwarning("Ошибка", "Необходимо заполнить все поля ввода")

    Edit_Button_Save = tk.Button(window_edit_additionally, text="Сохранить изменения", command=save_chages)
    Edit_Button_Save.pack(pady=10)

    def open_edit_menu():
        try:
            user_id = int(Edit_Entry_N.get()) - 1
            if 0 <= user_id < len(NB):
                select.clear()
                select.append(user_id)

                chosen_contact = NB[user_id]

                Edit_Entry_Name.delete(0, END)
                Edit_Entry_Name.insert(0, chosen_contact["Name"])

                Edit_Entry_Phone.delete(0, END)
                Edit_Entry_Phone.insert(0, chosen_contact["Phone"])

                Edit_Entry_Address.delete(0, END)
                Edit_Entry_Address.insert(0, chosen_contact["Address"])

                window_edit_additionally.pack()
            else:
                messagebox.showerror("Ошибка", "Контакт не найден")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Введите число")

    Edit_Button_Open = tk.Button(window_edit_menu, text="Редактировать", command=open_edit_menu)
    Edit_Button_Open.pack(pady=5)

    def delete_contact():
        try:
            user_id = int(Edit_Entry_N.get()) - 1
            if 0 <= user_id < len(NB):
                if messagebox.askyesno("Подтверждение", f"Вы действительно хотите удалить контакт №{user_id + 1}?"):
                    NB.pop(user_id)
                    visual_NB.pop(user_id)
                    with open("Saves_for_NB/main_save.txt", "w", encoding="utf-8") as f:
                        json.dump(NB, f)
                    AC_Label.config(text=f"{'\n'.join(visual_NB)}")
                    messagebox.showinfo("Успех", "Контакт успешно удален")
                    window_edit_menu.destroy()
            else:
                messagebox.showerror("Ошибка", "Контакт не найден")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Введите число, чтобы выбрать контакт для удаления")

    Edit_Button_Delete = tk.Button(window_edit_menu, text="Удалить контакт", fg="red", command=delete_contact)
    Edit_Button_Delete.pack(pady=5)


Button(root, text="Edit", font="Calibri 8", command=edit).pack(anchor="ne", padx=10, pady=(10, 0))

Title = Label(
    root,
    text = 'Address book',
    font = ('Arial', '15')
)
Title.pack(pady=10)

Create_New_Cont = LabelFrame(root, text='Create new contact')
Create_New_Cont.pack(pady=10)

NC_Label_Name = Label(Create_New_Cont, text='Name')
NC_Label_Name.pack(pady=(10, 0))
NC_Entry_Name = Entry(Create_New_Cont)
NC_Entry_Name.pack()

NC_Label_Phone = Label(Create_New_Cont, text='Phone')
NC_Label_Phone.pack()
NC_Entry_Phone = Entry(Create_New_Cont)
NC_Entry_Phone.pack()

NC_Label_Address = Label(Create_New_Cont, text='Address')
NC_Label_Address.pack()
NC_Entry_Address = Entry(Create_New_Cont)
NC_Entry_Address.pack()

NC_Button = Button(Create_New_Cont, text='Add', command=add_cont)
NC_Button.pack(pady=(0, 10))


Find_Cont = LabelFrame(root, text='Find contact')
Find_Cont.pack(pady=10)

FC_Label_Name = Label(Find_Cont, text='Name')
FC_Label_Name.pack(pady=(10, 0))
FC_Entry_Name = Entry(Find_Cont)
FC_Entry_Name.pack()

FC_Button = Button(Find_Cont, text='Find', command=find_cont)
FC_Button.pack()

FC_Label = Label(Find_Cont, text='')
FC_Label.pack()


All_Contacts = LabelFrame(root, text='List contacts')
All_Contacts.pack(pady=10)

AC_Label = Label(All_Contacts, text='\n'.join(visual_NB))
print(AC_Label)
if visual_NB == []: AC_Label['text'] = "Empty yet" 

AC_Label.pack()


root.mainloop()