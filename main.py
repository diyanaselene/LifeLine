from db import init_db
from app import App

if __name__ == "__main__":
    init_db()
    App().mainloop()