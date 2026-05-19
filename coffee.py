import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import webbrowser
import threading
import re

from scrapers.history import save_history
from scrapers.rave import get_rave_price
from scrapers.adamsrussell import get_adamsrussell_price
from scrapers.pactcoffee import get_pact_price
from scrapers.redber import get_redber_price
from scrapers.clifton import get_clifton_price


# -----------------------------
# SUPPLIER URLS
# -----------------------------
SUPPLIER_URLS = {
    "AdamsRussell": "https://www.adamsandrussell.co.uk/",
    "Rave": "https://www.ravecoffee.co.uk/collections/coffee",
    "Pact": "https://www.pactcoffee.com/coffees/espresso",
    "redber": "https://www.redber.co.uk/collections/coffee-beans",
    "clifton": "https://cliftoncoffee.co.uk/collections/coffee"
}


# -----------------------------
# BAG SIZE EXTRACTION
# -----------------------------
def extract_grams(text):
    match = re.search(r"(\d+)\s*(g|kg)", text, re.IGNORECASE)
    if not match:
        return None

    amount = int(match.group(1))
    unit = match.group(2).lower()

    return amount * 1000 if unit == "kg" else amount


# -----------------------------
# THEMES
# -----------------------------
LIGHT_THEME = {
    "bg": "#f2f2f2",
    "fg": "#000000",
    "entry_bg": "#ffffff",
    "entry_fg": "#000000",
    "button_bg": "#e0e0e0",
    "button_fg": "#000000",
    "table_bg": "#ffffff",
    "table_fg": "#000000",
}

DARK_THEME = {
    "bg": "#1e1e1e",
    "fg": "#ffffff",
    "entry_bg": "#2b2b2b",
    "entry_fg": "#ffffff",
    "button_bg": "#3c3c3c",
    "button_fg": "#ffffff",
    "table_bg": "#2b2b2b",
    "table_fg": "#ffffff",
}

current_theme = "light"


def apply_theme(theme):
    window.config(bg=theme["bg"])
    title_label.config(bg=theme["bg"], fg=theme["fg"])

    input_frame.config(bg=theme["bg"])
    ingredient_label.config(bg=theme["bg"], fg=theme["fg"])
    ingredient_entry.config(bg=theme["entry_bg"], fg=theme["entry_fg"])

    results_frame.config(bg=theme["bg"])
    results_label.config(bg=theme["bg"], fg=theme["fg"])

    button_frame.config(bg=theme["bg"])
    for btn in [check_button, clear_button, theme_button, toggle_price_button,
                history_button, delete_history_button, about_button]:
        btn.config(bg=theme["button_bg"], fg=theme["button_fg"])


# -----------------------------
# ABOUT WINDOW
# -----------------------------
def open_about_window():
    about = tk.Toplevel(window)
    about.title("About / Licence")
    about.geometry("450x300")

    tk.Label(about, text="Coffee Shop Price Checker",
             font=("Segoe UI", 16, "bold")).pack(pady=10)

    tk.Label(about, text="Created by Jack (2026)\nAll rights reserved.",
             font=("Segoe UI", 12)).pack(pady=5)

    tk.Label(
        about,
        text=(
            "This software is licensed for personal/business use only.\n"
            "Redistribution, resale, modification, or repackaging\n"
            "of this software is strictly prohibited.\n\n"
            "© 2026 Jack. All Rights Reserved."
        ),
        font=("Segoe UI", 11),
        justify="center"
    ).pack(pady=10)

    tk.Button(about, text="Close", command=about.destroy).pack(pady=10)


# -----------------------------
# WINDOW SETUP
# -----------------------------
window = tk.Tk()
window.title("Coffee Shop Price Checker")
window.geometry("500x1000")

title_label = tk.Label(window, text="Coffee Shop Price Checker",
                       font=("Segoe UI", 18, "bold"))
title_label.pack(pady=15)


# -----------------------------
# INPUT SECTION
# -----------------------------
input_frame = tk.Frame(window)
input_frame.pack(pady=10)

ingredient_label = tk.Label(input_frame, text="Ingredient:", font=("Segoe UI", 12))
ingredient_label.grid(row=0, column=0, padx=5)

ingredient_entry = tk.Entry(input_frame, width=30, font=("Segoe UI", 12))
ingredient_entry.grid(row=0, column=1, padx=5)


# -----------------------------
# TABLE VIEW
# -----------------------------
results_frame = tk.Frame(window)
results_frame.pack(pady=20)

results_label = tk.Label(results_frame, text="Results:",
                         font=("Segoe UI", 14, "bold"))
results_label.pack(anchor="w")

table_container = tk.Frame(results_frame)
table_container.pack(fill="both", expand=True)

columns = ("supplier", "bag_price", "bag_size", "price_per_kg")
results_table = ttk.Treeview(table_container, columns=columns,
                             show="headings", height=15)

results_table.heading("supplier", text="Supplier")
results_table.heading("bag_price", text="Bag Price (£)")
results_table.heading("bag_size", text="Bag Size (g)")
results_table.heading("price_per_kg", text="£/kg")

results_table.column("supplier", width=150)
results_table.column("bag_price", width=100, anchor="center")
results_table.column("bag_size", width=100, anchor="center")
results_table.column("price_per_kg", width=100, anchor="center")

scrollbar = ttk.Scrollbar(table_container, orient="vertical",
                          command=results_table.yview)
results_table.configure(yscrollcommand=scrollbar.set)

results_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


# -----------------------------
# HISTORY WINDOW
# -----------------------------
def open_history_window():
    history_win = tk.Toplevel(window)
    history_win.title("Price History")
    history_win.geometry("650x450")

    if not os.path.exists("price_history.json"):
        tk.Label(history_win, text="No history found.",
                 font=("Segoe UI", 12)).pack(pady=20)
        return

    with open("price_history.json", "r") as f:
        history = json.load(f)

    columns = ("timestamp", "ingredient", "supplier", "price")
    table = ttk.Treeview(history_win, columns=columns,
                         show="headings", height=15)

    for col in columns:
        table.heading(col, text=col.capitalize())

    table.pack(fill="both", expand=True)

    for timestamp, entry in history.items():
        ingredient = entry["ingredient"]
        prices = entry["prices"]

        for supplier, price in prices.items():

    # Old format: [price, product_name]
            if isinstance(price, list):
                price_value = price[0]

    # New format: (price, product_name)
            elif isinstance(price, tuple):
                price_value = price[0]

    # Simple float
    else:
        price_value = price

    price_str = f"{price_value:.2f}" if price_value is not None else "N/A"

    table.insert("", "end", values=(timestamp, ingredient, supplier, price_str))


    
    

        

        


# -----------------------------
# DELETE HISTORY
# -----------------------------
def delete_history():
    if not os.path.exists("price_history.json"):
        messagebox.showinfo("No History", "There is no history to delete.")
        return

    if messagebox.askyesno("Confirm Delete",
                           "Are you sure you want to delete ALL price history?"):
        os.remove("price_history.json")
        messagebox.showinfo("Deleted", "Price history has been deleted.")


# -----------------------------
# SCRAPING THREAD
# -----------------------------
def start_scraping():
    loading_label.pack()
    check_button.config(state="disabled")
    clear_button.config(state="disabled")

    thread = threading.Thread(target=check_prices_thread)
    thread.daemon = True
    thread.start()


def check_prices_thread():
    try:
        check_prices()
    finally:
        loading_label.pack_forget()
        check_button.config(state="normal")
        clear_button.config(state="normal")


# -----------------------------
# THEME TOGGLE
# -----------------------------
def toggle_theme():
    global current_theme
    current_theme = "dark" if current_theme == "light" else "light"
    apply_theme(DARK_THEME if current_theme == "dark" else LIGHT_THEME)


# -----------------------------
# DOUBLE CLICK TO OPEN SUPPLIER
# -----------------------------
def on_row_double_click(event):
    selected = results_table.focus()
    if not selected:
        return

    supplier = results_table.item(selected, "values")[0]
    supplier = supplier.replace("CHEAPEST → ", "")

    if supplier in SUPPLIER_URLS:
        webbrowser.open(SUPPLIER_URLS[supplier])


results_table.bind("<Double-1>", on_row_double_click)


# -----------------------------
# MAIN SCRAPING LOGIC (UPDATED FOR £/kg)
# -----------------------------
def check_prices():
    ingredient = ingredient_entry.get()

    # Clear table
    for row in results_table.get_children():
        results_table.delete(row)

    # Scrape
    prices = {
        "AdamsRussell": get_adamsrussell_price(ingredient),
        "Rave": get_rave_price(ingredient),
        "Pact": get_pact_price(ingredient),
        "redber": get_redber_price(ingredient),
        "clifton": get_clifton_price(ingredient)
    }

    save_history(ingredient, prices)

    # Normalise prices (extract float)
    valid_prices = {
        supplier: (data[0] if isinstance(data, tuple) else data)
        for supplier, data in prices.items()
        if data is not None
    }

    if not valid_prices:
        results_table.insert("", "end",
                             values=("No prices found", "N/A", "N/A", "N/A"))
        return

    # Cheapest supplier
    cheapest = min(valid_prices, key=valid_prices.get)
    cheapest_price = valid_prices[cheapest]

    results_table.insert("", "end",
                         values=(f"CHEAPEST → {cheapest}",
                                 f"{cheapest_price:.2f}", "", ""))

    # Insert all suppliers
    for supplier, data in prices.items():

        if data is None:
            results_table.insert("", "end",
                                 values=(supplier, "N/A", "N/A", "N/A"))
            continue

        # Unpack tuple or float
        if isinstance(data, tuple):
            price, product_name = data
        else:
            price = data
            product_name = ""

        grams = extract_grams(product_name)

        bag_price_str = f"{price:.2f}"
        bag_size_str = f"{grams}g" if grams else "N/A"

        if grams:
            price_per_kg = price / (grams / 1000)
            price_per_kg_str = f"{price_per_kg:.2f}"
        else:
            price_per_kg_str = "N/A"

        if show_per_kg.get():
            results_table.insert("", "end",
                                 values=(supplier, "", bag_size_str,
                                         price_per_kg_str))
        else:
            results_table.insert("", "end",
                                 values=(supplier, bag_price_str,
                                         bag_size_str, ""))


# -----------------------------
# BUTTONS
# -----------------------------
button_frame = tk.Frame(window)
button_frame.pack(pady=10)

show_per_kg = tk.BooleanVar(value=False)

check_button = tk.Button(button_frame, text="Check Prices",
                         font=("Segoe UI", 12), width=15,
                         command=start_scraping)
check_button.grid(row=0, column=0, padx=10)

clear_button = tk.Button(button_frame, text="Clear",
                         font=("Segoe UI", 12), width=10,
                         command=lambda: results_table.delete(
                             *results_table.get_children()))
clear_button.grid(row=0, column=1, padx=10)

toggle_price_button = tk.Checkbutton(button_frame, text="Show £/kg",
                                     font=("Segoe UI", 12),
                                     variable=show_per_kg,
                                     command=check_prices)
toggle_price_button.grid(row=1, column=0, columnspan=2, pady=5)

history_button = tk.Button(button_frame, text="View History",
                           font=("Segoe UI", 12), width=15,
                           command=open_history_window)
history_button.grid(row=2, column=0, columnspan=2, pady=10)

delete_history_button = tk.Button(button_frame, text="Delete History",
                                  font=("Segoe UI", 12), width=15,
                                  command=delete_history)
delete_history_button.grid(row=3, column=0, columnspan=2, pady=10)

about_button = tk.Button(button_frame, text="About / Licence",
                         font=("Segoe UI", 12), width=15,
                         command=open_about_window)
about_button.grid(row=1, column=1, pady=10)

theme_button = tk.Button(button_frame, text="Toggle Dark Mode",
                         font=("Segoe UI", 12), width=15,
                         command=toggle_theme)
theme_button.grid(row=1, column=25, pady=10)

loading_label = tk.Label(window, text="Loading...",
                         font=("Segoe UI", 14))
loading_label.pack(pady=10)
loading_label.pack_forget()


apply_theme(LIGHT_THEME)
window.mainloop()
