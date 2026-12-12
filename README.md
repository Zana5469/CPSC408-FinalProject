# CPSC408-FinalProject

# Basic info
Assignment name: Final Project - Girard's Bookstore
Author name(s): Kyla Monique Cabrera, Farzana Chowdhury, Natalie Eng, Hannah Pham
Estimated time to complete: x.x hours

# AI usage

- https://gemini.google.com/share/d/1eSUhttOvY8qZDTseBp1PmLHJvRpA6FDX?usp=sharing 
    - Used to help write code for operations.py. 
        - When code was asked for, it was just to double-check and be given the fixes for what we had already written. 



# References

- List all resources used, including any AI chats, providing (working!) links

- In the *code itself*, any thing copied or adapted from one of these sources should also have comments before and after the snippet indicating the source, e.g.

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
