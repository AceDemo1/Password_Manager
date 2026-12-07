import json
import hashlib
import os
import base64
from cryptography.fernet import Fernet
# l = {"fb":["usr1", "paswd1"], "x":["usr", "paswd"]}
# d = {"usr": "pas"}


def load():
    try:
        with open("data.json", "r") as f:
            return json.load(f)
    except:
        return {}


def save(data):
    with open("data.json", "w") as f:
        json.dump(data, f, indent=4)


# {"usr":{"password":"pas","accounts":{"fb":["usr1","paswd1"],"x":["usr","paswd"]}},"usr2":{"password":"paswd2","accounts":{"insta":["usr2","paswd2"],"x":["usr3","paswd4"]}}}
db = load()
usr = None
cipher = None


def hash_pwd(pwd, salt=None):

    global cipher
    if salt is None:
        s = os.urandom(16)
    else:
        s = bytes.fromhex(salt)
    hashed_pwd = hashlib.pbkdf2_hmac(
        'sha256', pwd.encode('utf-8'), s, 100, dklen=32)
    fk = base64.urlsafe_b64encode(hashed_pwd)
    cipher = Fernet(fk)
    return hashed_pwd.hex(), s.hex()


def verify_pwd(salt, hashed_pwd, password):
    hashed, _ = hash_pwd(password, salt)
    if hashed_pwd == hashed:
        return True, cipher
    return False, None


def register(acc=None, new=False) -> None:
    if new or not acc:
        acc = input("Which account would like to register\n").strip().lower()
    if acc in db[usr]["accounts"]:
        print("Account already registered. Use option 2 to check detail")
        return
    u = input("Enter your username: ")
    p = input("Enter your password: ")
    encrypt_pwd = cipher.encrypt(p.encode('utf-8'))
    db[usr]["accounts"][acc] = [u, encrypt_pwd.decode('utf-8')]
    save(db)
    print("Account registered")


def menu():
    print("Welcome")
    while True:
        w = input("Enter 1 to login or 2 create an account\n")
        if w == "1":
            c = login()
            if not c:
                continue
            break
        elif w == "2":
            global usr
            usr = input("Enter your username: ")
            if usr in db:
                print("Username already exists. Enter another name.")
                continue
            pas = input("Enter your password: ")
            h, s = hash_pwd(pas)
            db[usr] = {"salt": s, "password_hashed": h, "accounts": {}}
            save(db)
            print("Account created sucessfully")
        else:
            print("Enter a valid option")


def login():
    print("Login with your details to access this program")
    global usr, cipher

    while True:
        usr = input("Enter your username: ").strip()
        pas = input("Enter your password: ").strip()

        if usr not in db:
            v = False
        else:
            v, cipher = verify_pwd(
                db[usr]["salt"], db[usr]["password_hashed"], pas)
        if v:
            print(f"Welcome, {usr}!!!")
            return True
        ci = "details"
        while True:
            c = input(
                f"Invalid {ci}! Enter 1 to try again or 2 to go back to main menu\n").strip()
            if c == "1":
                break
            elif c == "2":
                return False
            else:
                ci = "choice"


def view():
    c1 = input("Which account would you like to login to\n").strip().lower()
    if c1 not in l:
        print("Acount not registered yet")
    while c1 not in l:
        c3 = input(
            f"Would you like to register {c1}\n1. yes\n2. No, try another account\n3. Go back to main menu\n")
        if c3 == "1":
            register(c1)
            break
        elif c3 == "2":
            c1 = input(
                "Which account would you like to view to\n").strip().lower()
        elif c3 == "3":
            break
        else:
            print("Invalid option. Please enter 1, 2, 3")
    else:
        details = l.get(c1)
        pwd = cipher.decrypt(details[1].encode('utf-8')).decode('utf-8')
        print(
            f"Here are your details\n- Username: {details[0]}\n- Password: {pwd}")


def display():
    if len(l) == 0:
        print("No accounts registered! select option 1 to register an account in the main menu")
        return
    print("Registered accounts:")
    for a in l.keys():
        print(f"- {a}")


def change():
    acc = input(
        "Which account's details would you like to change: ").strip().lower()
    if acc not in l:
        print("Account not found! Select option 1 to register it")
    else:
        print("What would you like to change?")
        changed = False
        while not changed:
            ch = input("Enter 1. username 2. password\n")
            if ch == "1":
                change_details("username", 0, acc)
                changed = True
            elif ch == "2":
                change_details("password", 1, acc)
                changed = True
            else:
                print("Invalid choice! Update failed")


def change_details(choice, i, acc):
    cu_usr = input(f"Enter your current {choice}: ")
    exp = db[usr]["accounts"][acc][i]
    if choice == "password":
        exp = cipher.decrypt(exp.encode('utf-8')).decode('utf-8')
    while cu_usr != exp:
        cu_usr = input(
            f"Incorrect {choice}, try again or enter 1. to go back to main menu\n")
        if cu_usr == "1":
            return
    new = input(f"Enter your new {choice}: ")
    while True:
        n = input(f"Enter your new {choice} again: ")
        if n != new:
            print(f"{choice} does not match try again.")
        else:
            n = cipher.encrypt(
                n.encode('utf-8')).decode('utf-8') if choice == "password" else n
            db[usr]["accounts"][acc][i] = n
            save(db)
            print(f"{choice} of {acc} has been updated.")
            break


def delete():
    del_reg = False
    while not del_reg:
        cho = input("Which account would you like to delete\n").strip().lower()
        if cho not in l:
            print("Account not registered!")
            while True:
                choi = input(
                    "Enter 1. to register, 2. to try again 3. to go back to previous menu\n")
                if choi == "1":
                    register(cho)
                    del_reg = True
                    break
                elif choi == "2":
                    break
                elif choi == "3":
                    del_reg = True
                    break
                else:
                    print("Invalid choice")
        else:
            del l[cho]
            save(db)
            print(f"Account {cho} has been deleted")
            del_reg = True


def logout():
    print("Logged out")
    f = True
    f1 = True
    while f and f1:
        c4 = input("Do you want to login? 1. yes 2. no\n")
        if c4 == "1":
            f = login()
            f1 = False
        elif c4 == "2":
            print("Bye-bye")
            f = False
        else:
            print("Invalid option. Please enter 1, 2.")
    return f


menu()
while True:
    l = db[usr]["accounts"]
    c0 = input("What will you like to do?\n1. Register an account\n2. Login to an acount\n3. Display registered account\n4. Update your account's username/password\n5. Delete account\n6. Logout\n")
    if c0 == "1":
        register(new=True)
    elif c0 == "2":
        view()
    elif c0 == "3":
        display()
    elif c0 == "4":
        change()
    elif c0 == "5":
        delete()
    elif c0 == "6":
        c = logout()
        if not c:
            menu()
    else:
        print("Invalid option. Please enter 1, 2, 3, 4, 5, 6.")
