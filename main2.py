from gui_login2 import LoginPage
from gui_dashboard2 import open_dashboard

def main():
    login_page = LoginPage()
    login_page.mainloop()

    if login_page.authenticated:
        open_dashboard(login_page.username)
    else:
        print("Autentificare eșuată sau fereastra închisă!")

if __name__ == "__main__":
    main()