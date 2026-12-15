import json
import os
from datetime import datetime

ORDERS_FILE = "orders.json"
ADMIN_FILE = "admin.json"
USERS_FILE = "users.json"
KIDS_AGE = 12


def check_decorator(func):
    def wrapper(user=None):
        order = func(user)
        if order is None:
            return

        lines = [
            "\nЧЕК ПИЦЦЕРИИ",
            f"Номер заказа: {order['id']}",
            f"Время: {order['time']}",
            f"Гостей: {order['guests']}"
        ]
        if order.get("user"):
            lines.insert(2, f"Клиент: {order['user']}")

        for item in order["items"]:
            cost = item["price"] * item["count"]
            lines.append(f"{item['name']} x {item['count']} - {cost} руб.")

        lines.append(f"ИТОГО: {order['total']} руб.")
        lines.append(f"Оплата: {order['payment_method']}")

        if order["payment_method"] == "Наличные":
            lines.append(f"Внесено: {order['cash_given']} руб.")
            lines.append(f"Сдача: {order['change']} руб.")

        print("\n".join(lines) + "\n")
        return order
    return wrapper


def check_admin_file():
    if not os.path.exists(ADMIN_FILE):
        with open(ADMIN_FILE, "w", encoding="utf-8") as f:
            json.dump({"pass": "1234"}, f)


def get_orders():
    if not os.path.exists(ORDERS_FILE):
        return []
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=4)


def get_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)


def register():
    users = get_users()
    login = input("\nПридумайте логин: ").strip()
    if login == "":
        print("Логин не может быть пустым!")
        return None
    if login in users:
        print("Такой логин уже занят!")
        return None

    password = input("Придумайте пароль: ")
    age = int(input("Введите ваш возраст: "))

    users[login] = {
        "pass": password,
        "age": age
    }
    save_users(users)
    print(f"Аккаунт {login} создан!")
    return login


def login_user():
    users = get_users()
    login = input("\nВведите логин: ")
    password = input("Введите пароль: ")

    if login in users and users[login]["pass"] == password:
        print(f"С возвращением, {login}!")
        return login
    else:
        print("Неверный логин или пароль!")
        return None


def pay(total):
    while True:
        method = input(f"\nК оплате: {total} руб.\n1 - Картой\n2 - Наличными\n0 - Отменить заказ\nВыбор: ")

        if method == "1":
            print("Оплата картой прошла успешно!")
            return "Карта", total, 0

        elif method == "2":
            while True:
                cash = int(input(f"Введите сумму наличных (к оплате {total} руб.): "))
                if cash < total:
                    print(f"Недостаточно денег! Не хватает {total - cash} руб.")
                else:
                    change = cash - total
                    print(f"Оплата принята! Сдача: {change} руб.")
                    return "Наличные", cash, change

        elif method == "0":
            return None, 0, 0
        else:
            print("Неверный выбор, попробуйте снова.")


menu = {
    "1": {"name": "Пепперони", "price": 450},
    "2": {"name": "Маргарита", "price": 380},
    "3": {"name": "Четыре сыра", "price": 490},
    "4": {"name": "Чесночный соус", "price": 60},
    "5": {"name": "Кола", "price": 90}
}

kids_menu = {
    "6": {"name": "Мини-пицца с ветчиной и сыром", "price": 260},
    "7": {"name": "Сладкая пицца с бананом", "price": 240},
    "8": {"name": "Сырные палочки", "price": 170},
    "9": {"name": "Яблочный сок", "price": 65}
}


@check_decorator
def new_order(user=None):
    guests = int(input("\nСколько будет гостей: "))
    if guests <= 0:
        print("Количество гостей должно быть больше 0")
        return None

    cart = []
    ages = []
    users = get_users()

    for i in range(1, guests + 1):
        print(f"\nЗаказ для {i}-го гостя")
        if i == 1 and user is not None:
            age = users[user]["age"]
            print(f"Ваш возраст из профиля: {age}")
        else:
            age = int(input(f"Введите возраст {i}-го гостя: "))
        ages.append(age)

        available_menu = menu.copy()
        if age <= KIDS_AGE:
            print(f"Доступно детское меню (до {KIDS_AGE} лет)!")
            available_menu.update(kids_menu)

        while True:
            menu_text = "\nОсновное меню:\n" + "\n".join(
                f"{k} - {menu[k]['name']} ({menu[k]['price']} руб.)" for k in menu
            )
            if age <= KIDS_AGE:
                menu_text += "\n\nДетское меню:\n" + "\n".join(
                    f"{k} - {kids_menu[k]['name']} ({kids_menu[k]['price']} руб.)" for k in kids_menu
                )
            menu_text += f"\n0 - Закончить выбор для {i}-го гостя\nВыберите номер: "
            choice = input(menu_text)

            if choice == "0":
                break

            if choice in available_menu:
                count = int(input("Сколько штук: "))
                if count > 0:
                    cart.append({
                        "name": available_menu[choice]["name"],
                        "price": available_menu[choice]["price"],
                        "count": count
                    })
                    print("Добавлено в заказ!")
                else:
                    print("Количество должно быть больше 0")
            else:
                print("Такого пункта нет или он недоступен")

    if len(cart) == 0:
        print("Заказ пуст")
        return None

    total = sum(item["price"] * item["count"] for item in cart)

    method, cash, change = pay(total)
    if method is None:
        print("Заказ отменен.")
        return None

    orders = get_orders()
    order = {
        "id": len(orders) + 1,
        "user": user,
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "guests": guests,
        "ages": ages,
        "items": cart,
        "total": total,
        "payment_method": method,
        "cash_given": cash,
        "change": change
    }
    orders.append(order)
    save_orders(orders)
    return order


def user_profile(user):
    while True:
        users = get_users()
        orders = get_orders()
        user_orders = [o for o in orders if o.get("user") == user]
        hidden_pass = "*" * len(users[user]["pass"])

        cmd = input(
            f"\nМОЙ ПРОФИЛЬ\n"
            f"Логин: {user}\n"
            f"Пароль: {hidden_pass}\n"
            f"Возраст: {users[user]['age']}\n"
            f"Сделано заказов: {len(user_orders)}\n"
            f"1 - Посмотреть историю заказов\n"
            f"2 - Сменить пароль\n"
            f"0 - Назад\n"
            f"Выбор: "
        )

        if cmd == "1":
            if len(user_orders) == 0:
                print("У вас пока нет заказов.")
            else:
                print("\n".join(
                    f"Заказ № {o['id']} от {o['time']} — {o['total']} руб. ({o['payment_method']})"
                    for o in user_orders
                ))

        elif cmd == "2":
            new_p = input("Введите новый пароль: ")
            users[user]["pass"] = new_p
            save_users(users)
            print("Пароль успешно изменён!")

        elif cmd == "0":
            break


def admin():
    password = input("Введите пароль: ")
    with open(ADMIN_FILE, "r", encoding="utf-8") as f:
        saved_pass = json.load(f)["pass"]

    if password != saved_pass:
        print("Неверный пароль!")
        return

    while True:
        cmd = input(
            "\nАдмин панель:\n"
            "1 - Посмотреть заказы\n"
            "2 - Добавить позицию в основное меню\n"
            "3 - Добавить позицию в детское меню\n"
            "4 - Сменить пароль\n"
            "5 - Список пользователей\n"
            "0 - Назад\n"
            "Выбор: "
        )

        if cmd == "1":
            orders = get_orders()
            if len(orders) == 0:
                print("Заказов пока нет")
            else:
                lines = []
                for o in orders:
                    client = o.get("user") if o.get("user") else "Гость"
                    lines.append(
                        f"Заказ № {o['id']} ({client}), гостей: {o['guests']}, "
                        f"сумма: {o['total']} руб. ({o['payment_method']}), время: {o['time']}"
                    )
                print("\n".join(lines))

        elif cmd == "2":
            name = input("Название пиццы/напитка: ")
            price = int(input("Цена: "))
            new_num = str(len(menu) + len(kids_menu) + 1)
            menu[new_num] = {"name": name, "price": price}
            print("Позиция добавлена в основное меню!")

        elif cmd == "3":
            name = input("Название детской позиции: ")
            price = int(input("Цена: "))
            new_num = str(len(menu) + len(kids_menu) + 1)
            kids_menu[new_num] = {"name": name, "price": price}
            print("Позиция добавлена в детское меню!")

        elif cmd == "4":
            new_p = input("Новый пароль: ")
            with open(ADMIN_FILE, "w", encoding="utf-8") as f:
                json.dump({"pass": new_p}, f)
            print("Пароль изменен!")

        elif cmd == "5":
            users = get_users()
            if len(users) == 0:
                print("Пользователей пока нет")
            else:
                print("\n".join(f"Логин: {u}, возраст: {users[u]['age']}" for u in users))

        elif cmd == "0":
            break


check_admin_file()
current_user = None

while True:
    if current_user:
        print(
            f"\nПИЦЦЕРИЯ\n"
            f"Вы вошли как: {current_user}\n"
            f"1 - Сделать заказ\n"
            f"2 - Профиль\n"
            f"3 - Выйти из аккаунта\n"
            f"4 - Админка\n"
            f"0 - Выход из программы"
        )
        choice = input("Введите цифру: ")

        if choice == "1":
            new_order(current_user)
        elif choice == "2":
            user_profile(current_user)
        elif choice == "3":
            current_user = None
            print("Вы вышли из аккаунта.")
        elif choice == "4":
            admin()
        elif choice == "0":
            break
    else:
        print(
            "\nПИЦЦЕРИЯ\n"
            "1 - Сделать заказ (без входа)\n"
            "2 - Войти в аккаунт\n"
            "3 - Зарегистрироваться\n"
            "4 - Админка\n"
            "0 - Выход из программы"
        )
        choice = input("Введите цифру: ")

        if choice == "1":
            new_order()
        elif choice == "2":
            current_user = login_user()
        elif choice == "3":
            current_user = register()
        elif choice == "4":
            admin()
        elif choice == "0":
            break
