# CPSC408-FinalProject

# Basic info
Assignment name: Final Project - Girard's Bookstore
Author name(s): Kyla Monique Cabrera, Farzana Chowdhury, Natalie Eng, Hannah Pham
Estimated time to complete: 3 weeks

# AI usage

- https://gemini.google.com/share/d/1eSUhttOvY8qZDTseBp1PmLHJvRpA6FDX?usp=sharing 
    - Used to help write code for operations.py. 
        - When code was asked for, it was just to double-check and be given the fixes for what we had already written. 
    - Also used to help with INDEX in the database. Unsure if it would be obvious if written in the database dump
        - The following code was originally: CREATE INDEX idx_book_name
        - -- I asked AI how I should do this and if I was correct then fixed it according to their directions
        -     CREATE INDEX idx_book_name ON book(BookName);
        - -- end of code from LLM




# References
- https://www.datacamp.com/doc/mysql/mysql-coalesce
    - We used COALESCE in the past orders view to make the default unit price 0 dollars when an order has no matching inventory record

- https://oneuptime.com/blog/post/2026-03-31-mysql-how-to-export-data-to-csv-in-mysql/view 
    - Method 5 was used to export the data into a csv file with python

- https://docs.python.org/3/library/tkinter.messagebox.html#module-tkinter.messagebox
    - We heavily used tkinter message box for this project to ensure the user knows than an action was completed such as a search, filter, or adding a book to cart. 

- https://docs.python.org/3/library/tkinter.html#tkinter.Frame
    - We used tkinter interface changes throughout this page to build our user interface. Including, but not limited to:
        - .Frame
        - .Label
        - .LabelFrame

- Referenced class slides to write SQL queries


# Notes

Installed libraries: tkinter, csv, mysql.connector

Run instructions: 
- In operations.py, change the "user" and "password" in get_connection() to your username and password
- Run bookstore.sql
- python3 interface.py

Additional info to navigate the bookstore: 
You can create a buyer account and then if logout/quit you can log back in using the credentials or by double-clicking on your account info at the bottom of the login page. To login as a store, it has to be one of the existing stores. Only stores can activate/deactivate buyer accounts.
