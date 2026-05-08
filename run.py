from login import LoginWindow
from app import App

def main():
    login = LoginWindow()
    login.mainloop()

    if login.logged_in_user:
        app = App(username=login.logged_in_user)
        app.mainloop()

if __name__ == "__main__":
    main()