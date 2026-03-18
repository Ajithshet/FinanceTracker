import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv


class DatabaseManager:
    def __init__(self):
        load_dotenv()
        self.connection = None

    def __enter__(self):
        try:
            self.connection = psycopg2.connect(
                user=os.getenv("USER"),
                password=os.getenv("PASSWORD"),
                database=os.getenv("DBNAME"),
                host=os.getenv("HOST")
            )
            self.connection.autocommit = False
            with self.connection.cursor() as cursor:
                cursor.execute('SET search_path TO finance_tracker,public;')
            return self

        except psycopg2.OperationalError as e:
            print(f"Database connection error: {e}")
            raise

        except Exception as e:
            print(f"Unknown database error: {e}")
            raise

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.connection is not None:
            self.connection.close()
            print("Database connection closed")

# ------------------ Getter methods ---------------------
    def get_wishlist(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM wishlist')
            return cursor.fetchall()

    def get_transactions(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM transactions')
            return cursor.fetchall()

    def get_income(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM income')
            return cursor.fetchall()

    def get_categories(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM categories')
            return cursor.fetchall()

    def get_budget(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM budget')
            return cursor.fetchall()

    def get_accounts(self):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT * FROM accounts')
            return cursor.fetchall()

# ------------------ Setter methods ---------------------
    def add_wishlist(self, item_name, price, priority, url):
        query = """
        INSERT INTO wishlist (item_name, price, priority, url) VALUES (%s, %s, %s, %s) RETURNING id;
        """
        data = (item_name, price, priority, url)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added wishlist {item_name} to wishlist with id {new_id}")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add wishlist {item_name} to wishlist: {e}")

    def add_transaction(self, amount, transaction_date, description, category_id, account_id):
        query = """
        INSERT INTO transactions (amount, transaction_date, description, category_id, account_id) VALUES (%s, %s, %s, %s, %s) RETURNING id;
        """
        data = (amount, transaction_date, description, category_id, account_id)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added transaction {amount} to transaction {transaction_date}")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add the transaction with amount {amount} for the date {transaction_date}: {e}")

    def add_income(self, source_name, amount, date, income_type):
        query = """
        INSERT INTO income (source_name, amount, date, type) VALUES (%s, %s, %s, %s) RETURNING id;)
        """
        data = (source_name, amount, date, income_type)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added income {amount} to income on {date}")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add the income on {amount} for the date {date}: {e}")

    def add_categories(self, name, cat_type):
        query = """
        INSERT INTO categories (name, type) VALUES (%s, %s) RETURNING id;
        """
        data = (name, cat_type)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added category {name} with type:{cat_type} to categories")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add the category {name} with type {cat_type}: {e}")

    def add_budget(self, category_id, amount, month_year):
        query = """
        INSERT INTO budget (category_id, amount, month_year) VALUES (%s, %s, %s) RETURNING id;
        """
        data = (category_id, amount, month_year)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added budget {amount} to budget for the month: {month_year}")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add the category {category_id} with type {amount}: {e}")

    def add_accounts(self, name, account_type, balance):
        query = """
        INSERT INTO accounts (name, account_type, balance) VALUES (%s, %s, %s) RETURNING id;
        """
        data = (name, account_type, balance)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                new_id = cursor.fetchone()[0]
                print(f"Added account {name} with type {account_type} to accounts")
                return new_id
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to add the account {name} with type {account_type}: {e}")

# ------------------ Update methods ---------------------
    def update_wishlist(self, row_id, item_name=None, price=None, priority=None, url=None):
        input_dict = {'item_name': item_name,
                      'price': price,
                      'priority': priority,
                      'url': url}
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]

        # Check for values other than id
        if not set_query_list:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE wishlist 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated wishlist with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update wishlist with id {row_id} with error: {e}")

    def update_transactions(self, row_id, amount=None, transaction_date=None, description=None, category_id=None, account_id=None ):
        input_dict = {'amount': amount,
                      'transaction_date': transaction_date,
                      'description': description,
                      'category_id': category_id,
                      'account_id': account_id}
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]
        # Check for values other than id
        if not set_query_list:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE transactions 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated transaction with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update transaction details with id {row_id} with error: {e}")

    def update_income(self, row_id, source_name=None, amount=None, date=None, income_type=None):
        input_dict = {'source_name': source_name,
                      'amount': amount,
                      'date': date,
                      'income_type': income_type
                      }
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]
        # Check for values other than id
        if not set_query_list[-1]:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE income 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated income details with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update income details with id {row_id} with error: {e}")

    def update_categories(self, row_id, name=None, cat_type=None):
        input_dict = {'name': name,
                      'type': cat_type
                      }
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]
        # Check for values other than id
        if not set_query_list:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE categories 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated category details with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update category details with id {row_id} with error: {e}")

    def update_budget(self, row_id, category_id=None, amount=None, month_year=None):
        input_dict = {'category_id': category_id,
                      'amount': amount,
                      'month_year': month_year
                      }
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]
        # Check for values other than id
        if not set_query_list:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE budget 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated budget details with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update budget details with id {row_id} with error: {e}")

    def update_accounts(self, row_id, name=None, account_type=None, month_year=None):
        input_dict = {'account_type': account_type,
                      'name': name,
                      'month_year': month_year
                      }
        set_query_list = [f"{key}=%s" for key in input_dict.keys() if input_dict[key] is not None]
        # Check for values other than id
        if not set_query_list:
            print("Empty query list")
            return None

        # Build a dynamic set query
        set_query = ", ".join(set_query_list)
        query = f"""
        UPDATE accounts 
        SET {set_query}
        WHERE id = %s
        """
        data = [value for value in input_dict.values() if value is not None] + [row_id]

        # Updating the SQL table
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, data)
                print(f"Updated account details with id {row_id}")
        except Exception as e:
            self.connection.rollback()
            print(f"Failed to update account details with id {row_id} with error: {e}")

    # ------------------ Misc methods ---------------------
    def close(self):
        if self.connection:
            self.connection.close()

    def save_changes(self):
        if self.connection:
            self.connection.commit()
        else:
            print("Failed to save changes")
            raise psycopg2.OperationalError("Failed to save changes - Connection closed")

    def rollback(self):
        if self.connection:
            self.connection.rollback()
            print("Rollback completed successfully")
        else:
            print("Failed to rollback")
            raise psycopg2.OperationalError("Connection not active")

if __name__ == '__main__':
    with DatabaseManager() as db:
        print(db.add_wishlist('Test', '198989898', 2, 'URL'))