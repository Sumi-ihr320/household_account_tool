from typing import List, Dict, Optional
import mysql.connector as mydb

class MySQL():
    def __init__(self, account):
        self.account = account

    def __enter__(self):
        self.connect = mydb.connect(**self.account)
        return self.connect
    
    def __exit__(self, exc_type, exc, tb):
        self.connect.commit()
        self.connect.close()

OPTIONS={"primary_key": "PRIMARY KEY", 
         "not_null": "NOT NULL", 
         "unique": "UNIQUE",
         "auto_increment": "AUTO_INCREMENT",
         "default": "DEFAULT={column}",
         "index": "INDEX"}

# 辞書のリストからカラムのsql文を作成する
def create_columns_query(columns: List[Dict[str, str, Optional[str], Optional[List[str]]]]):
    columns_query = []
    for column in columns:
        column_query = f"{column['name']} {column['dtype']}"
        if 'options' in column:
            for option in column['options']:
                if option in OPTIONS:
                    if option == "default":
                        column_query += f" {OPTIONS[option].format(column=column['default'])}"
                    else:
                        column_query += f" {OPTIONS[option]}"
        columns_query.append(column_query)
    return ",\n".join(columns_query)

# CREATE TABLE文
def create_table_query(table: str, columns: List[Dict[str, str, Optional[str]]]):
    columns_query = create_columns_query(columns)
    query = """
        CREATE TABLE IF NOT EXISTS {table}(
            {columns}
        );
    """.format(table=table, columns=columns_query)
    return query

# ALTER TABLE文(カラム追加)
def alter_table_add_column(table: str, columns: List[Dict[str, str, Optional[str]]]):
    columns_query = create_columns_query(columns)
    query = """
        ALTER TABLE {table}
        ADD COLUMN {columns};
    """.format(table=table, columns=columns_query)
    return query

# ALTER TABLE文(カラム変更)
def alter_table_change_column(table: str, old_column: str, new_column: str, dtype: str):
    query = """
        ALTER TABLE {table}
        CHANGE COLUMN {old_column} {new_column} {dtype};
    """.format(table=table, old_column=old_column, new_column=new_column, dtype=dtype)
    return query

# SELECT文
def select_query(table: str, select: str="*", where: str=None, order_by: str=None, joins: List[Dict[str, str]]=None):
    main_query = """
        SELECT
            {select}
        FROM
            {table}
    """.format(select=select, table=table)
    if where:
        where_query = """
            WHERE
                {where}
        """.format(where=where)
        main_query += where_query        
    if order_by:
        order_by_query = """
            ORDER BY
                {order_by}
        """.format(order_by=order_by)
        main_query += order_by_query
    if joins:
        join_querys = []
        for join in joins:
            query = """
                JOIN {table} ON {condition}
            """.format(table=join['table'], condition=join['condition'])
            join_querys.append(query)
        join_query = "\n".join(join_querys)
        main_query += join_query
    query = main_query + ";"
    return query

# UPDATE文
def update_query(table: str, set_column: str, where: str):
    query = """
        UPDATE
            {table}
        SET
            {set_column}
        WHERE
            {where};
    """.format(table=table, set_column=set_column, where=where)
    return query

# INSERT文
def insert_query(table: str, columns: List[str], values: List[str]):
    columns_query = ", ".join(columns)
    values_query = ", ".join(values)
    query = """
        INSERT INTO {table} ({columns})
        VALUES ({values});
    """.format(table=table, columns=columns_query, values=values_query)
    return query