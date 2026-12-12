import sqlite3

def connect_db():
    connection = sqlite3.connect("restaurant.db")
    return connection