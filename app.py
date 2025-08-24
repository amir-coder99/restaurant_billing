# restaurant_billing/app.py
import os
import sys
import tkinter as tk
from ui.main_ui import RestaurantBillingSystem

def main():
    # Create necessary directories
    os.makedirs('db', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    os.makedirs('data/bills', exist_ok=True)
    os.makedirs('data/reports', exist_ok=True)
    
    # Run the application
    root = tk.Tk()
    app = RestaurantBillingSystem(root)
    root.mainloop()

if __name__ == "__main__":
    import tkinter as tk
    main()