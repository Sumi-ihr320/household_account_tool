from mysql import *
from config import DB_CONFIG

def get_data(query: str):
    with MySQL(DB_CONFIG) as connect:
        cursor = connect.cursor()
        cursor.execute(query)
        result = cursor.fetchall()
    return result

def update_data(query: str):
    with MySQL(DB_CONFIG) as connect:
        cursor = connect.cursor()
        cursor.execute(query)

def get_account():
    query = select_query("account", "id, name")
    return get_data(query)

def insert_entry(debit_id, credit_id, amount, date):
    query = insert_query("entries", 
                         ["debit_id", "credit_id", "amount", "date"], 
                         [str(debit_id), str(credit_id), str(amount), f"'{date}'"])
    update_data(query)

def get_entries():
    query = select_query("entries e", 
                         "e.id, e.amount, e.date, d.name as debit_name, c.name as credit_name",
                         joins=[{"table": "accounts d", "condition": "e.debit_account_id = d.id"},
                                {"table": "accounts c", "condition": "e.credit_account_id = c.id"}])
    return get_data(query)
    