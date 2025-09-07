import  sqlite3
import enum
import os

from flask import Flask, render_template, redirect, url_for, request
from typing import Dict, Any

app = Flask(__name__)

@app.route("/create", methods=['POST'])
def create():
    """
    Create the data in the subtable
    """
    name = request.form['name']
    date = request.form['date']
    status = int(request.form.get('status'))

    my_sqlite3_database.insert(tablename="tasks", row=(name, date, status))

    return redirect(url_for("index"))

@app.route("/")
def index():
    """
    The start page that displays all the data from the subtable
    """
    items = my_sqlite3_database.read_all(tablename="tasks", column_names=("task_id", "name", "date", "status"),
                                         order_by="task_id")

    return render_template('index.html', data=items)

@app.route("/update", methods=['POST'])
def update():
    """
    Updates the data in the row of the subtable
    """
    task_id = int(request.form['task_id'])
    name = request.form['name']
    date = request.form['date']
    status = int(request.form.get('status'))

    my_sqlite3_database.update_in_table(tablename="tasks", row=(task_id, name, date, status))

    return redirect(url_for("index"))

@app.route("/delete", methods=['POST'])
def delete():
    """
    Deletes the row of data in subtable
    """
    task_id = int(request.form['task_id'])
    my_sqlite3_database.delete_from_table(tablename="tasks", task_id=task_id)

    return redirect(url_for("index"))

class DBType(enum.Enum):
    """
    Enum, for storing possible types of table fields
    """
    NULL = "NULL"  # Null value
    INTEGER = "INTEGER PRIMARY KEY AUTOINCREMENT"  # Integer
    REAL = "REAL"  # Floating point number
    TEXT = "TEXT"  # Text
    DATE = "DATE"  # Date
    BLOB = "BLOB"  # Binary representation of large objects stored exactly as it was entered
    BOOLEAN = "INTEGER"

class DataBase:
    def __init__(self, path: str, filename: str):
        """
        This method initializes the main class to operate (and manage) the database
        :param path: The path where the database is located (it is necessary to locate the database)
        :param filename: The name of the database (along with the extension). For example: 'some.bd'
        """
        self.__path = DataBase.__is_path_valid(path=path)
        self.__filename = DataBase.__is_filename_valid(filename=filename)
        self.__connector = sqlite3.connect(os.path.join(self.__path, self.__filename), check_same_thread=False)
        self.__cursor = self.__connector.cursor()

    @staticmethod
    def __is_path_valid(path: str) -> str:
        """
        This method checks if this string is the path to the folder/file
        :param path: The intended path to the file
        """
        if os.path.exists(path):
            return path
        else:
            raise Exception(f"The path \'{path}\' is not valid!")

    @staticmethod
    def __is_filename_valid(filename: str) -> str:
        """
        This method checks if this string is the path to the folder/file
        :param filename: The intended path to the file
        """
        if filename.endswith(".db") or filename.endswith(".sqlite3"):
            return filename
        else:
            raise Exception(f"The filename \'{filename}\' is not valid!")

    def create_table(self, tablename: str, columns: Dict[str, DBType]) -> None:
        """
        This method creates a table in the database
        :param tablename: Table name
        :param columns: A dictionary where the key is the column name and the value is the data type
        """
        self.__cursor.execute(f"CREATE TABLE IF NOT EXISTS {tablename} ({self.__prepare_labels(columns)})")

    @staticmethod
    def __prepare_labels(labels: Dict[str, DBType]) -> str:
        """
        This method converts a custom dictionary with columns and their types into a SQL-friendly part of the command
        :param labels:A dictionary where the key is the column name and the values are the data type from the DBType set
        """
        return ",".join([f"{label} {labels[label].value}" for label in labels])

    def delete_table(self, tablename: str) -> None:
        """
        This method deletes a table in the database
        :param tablename: Table name
        """
        self.__cursor.execute(f"DROP TABLE IF EXISTS {tablename}")

    @staticmethod
    def __prepare_labels_row(labels: Dict[str, DBType]) -> str:
        """
        This method converts a custom dictionary with columns and their types into a SQL-friendly part of the command
        :param labels:A dictionary where the key is the column name and the values
        """
        return ", ".join([f"{label}='{labels[label]}'" for label in labels])

    def insert(self, tablename: str, row: Any) -> None:
        """
        This method adds a new row to the table
        :param tablename: Name of the table
        :param row: List of row values
        """
        self.__cursor.execute(f"INSERT OR IGNORE INTO {tablename} VALUES (NULL,?,?,?)", row)
        self.__connector.commit()

    def read_all(self, tablename: str, column_names: Any, order_by: str) -> Any:
        """
        This method returns the values from the table located in the columns "column_names"
        :param tablename: Name of the table
        :param column_names: The name of the columns from which the value should be returned
        :param order_by: Order by
        """
        self.__cursor.execute(f"SELECT {', '.join(column_names)} FROM {tablename} ORDER BY {order_by}")
        rows = self.__cursor.fetchall()

        #result = [row + (my_sqlite3_database.__how_old_a_you(row),) for row in rows]
        return rows

    def update_in_table(self, tablename: str, row: Any) -> None:
        """
        This method updates a data in the table
        :param tablename: Table name
        :param row: Data to update for
        """
        columns = {"name": row[1],
                   "date": row[2],
                   "status": row[3]}

        self.__cursor.execute(f"UPDATE {tablename} SET {self.__prepare_labels_row(columns)} WHERE task_id={row[0]}")

    def delete_from_table(self, tablename: str, task_id: int) -> None:
        """
        This method deletes a data in the table
        :param tablename: Table name
        :param task_id:
        """
        self.__cursor.execute(f"DELETE FROM {tablename} WHERE task_id={task_id}")


if __name__ == '__main__':
    my_sqlite3_database = DataBase(path=os.getcwd(), filename="my_BD.db")

    my_sqlite3_database.create_table(tablename="tasks",
                                     columns={"task_id": DBType.INTEGER,
                                              "name": DBType.TEXT,
                                              "date": DBType.DATE,
                                              "status": DBType.BOOLEAN})

    app.run(debug=False)