"""
Library Management System
---------------------------
A console-based application to manage a small library's book inventory
and member borrowing activity using Python and file-based storage.

Features:
1. Add a new book to the library catalog
2. View all books (with availability status)
3. Search for a book by title or author
4. Issue a book to a member
5. Return a book
6. View currently issued books
7. Persist all data to text files (books.txt, issued.txt)
"""

import os
from datetime import datetime, timedelta

BOOKS_FILE = "books.txt"
ISSUED_FILE = "issued.txt"
LOAN_PERIOD_DAYS = 14


def load_books():
    """Load the book catalog from file into a list of dictionaries."""
    books = []
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                book_id, title, author, available = line.split(",")
                books.append({
                    "id": book_id.strip(),
                    "title": title.strip(),
                    "author": author.strip(),
                    "available": available.strip() == "True"
                })
    return books


def save_books(books):
    """Save the book catalog back to file."""
    with open(BOOKS_FILE, "w") as f:
        for b in books:
            f.write(f"{b['id']},{b['title']},{b['author']},{b['available']}\n")


def load_issued():
    """Load issued-book records from file into a list of dictionaries."""
    records = []
    if os.path.exists(ISSUED_FILE):
        with open(ISSUED_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                book_id, member, issue_date, due_date = line.split(",")
                records.append({
                    "book_id": book_id.strip(),
                    "member": member.strip(),
                    "issue_date": issue_date.strip(),
                    "due_date": due_date.strip()
                })
    return records


def save_issued(records):
    """Save issued-book records back to file."""
    with open(ISSUED_FILE, "w") as f:
        for r in records:
            f.write(f"{r['book_id']},{r['member']},{r['issue_date']},{r['due_date']}\n")


def next_book_id(books):
    if not books:
        return "B001"
    max_num = max(int(b["id"][1:]) for b in books)
    return f"B{max_num + 1:03d}"


def add_book(books):
    title = input("Enter book title: ").strip()
    author = input("Enter author name: ").strip()
    book_id = next_book_id(books)
    books.append({"id": book_id, "title": title, "author": author, "available": True})
    save_books(books)
    print(f"Book added with ID {book_id}.\n")


def view_books(books):
    if not books:
        print("No books in the catalog.\n")
        return
    print(f"{'ID':<8}{'Title':<25}{'Author':<20}{'Status':<10}")
    print("-" * 63)
    for b in books:
        status = "Available" if b["available"] else "Issued"
        print(f"{b['id']:<8}{b['title']:<25}{b['author']:<20}{status:<10}")
    print()


def search_book(books):
    query = input("Enter title or author to search: ").strip().lower()
    found = [b for b in books if query in b["title"].lower() or query in b["author"].lower()]
    if found:
        for b in found:
            status = "Available" if b["available"] else "Issued"
            print(f"{b['id']} | {b['title']} by {b['author']} - {status}")
    else:
        print("No matching book found.")
    print()


def issue_book(books, issued):
    book_id = input("Enter Book ID to issue: ").strip()
    member = input("Enter member name: ").strip()

    book = next((b for b in books if b["id"] == book_id), None)
    if not book:
        print("Book ID not found.\n")
        return
    if not book["available"]:
        print("This book is already issued.\n")
        return

    book["available"] = False
    issue_date = datetime.now()
    due_date = issue_date + timedelta(days=LOAN_PERIOD_DAYS)
    issued.append({
        "book_id": book_id,
        "member": member,
        "issue_date": issue_date.strftime("%Y-%m-%d"),
        "due_date": due_date.strftime("%Y-%m-%d")
    })
    save_books(books)
    save_issued(issued)
    print(f"Book '{book['title']}' issued to {member}. Due back by {due_date.strftime('%Y-%m-%d')}.\n")


def return_book(books, issued):
    book_id = input("Enter Book ID to return: ").strip()
    record = next((r for r in issued if r["book_id"] == book_id), None)
    if not record:
        print("No active issue record found for this book.\n")
        return

    issued.remove(record)
    book = next((b for b in books if b["id"] == book_id), None)
    if book:
        book["available"] = True
        save_books(books)
    save_issued(issued)
    print(f"Book ID {book_id} returned successfully.\n")


def view_issued(issued):
    if not issued:
        print("No books are currently issued.\n")
        return
    print(f"{'Book ID':<10}{'Member':<20}{'Issue Date':<15}{'Due Date':<15}")
    print("-" * 60)
    for r in issued:
        print(f"{r['book_id']:<10}{r['member']:<20}{r['issue_date']:<15}{r['due_date']:<15}")
    print()


def main():
    books = load_books()
    issued = load_issued()
    menu = """
=== Library Management System ===
1. Add a new book
2. View all books
3. Search for a book
4. Issue a book
5. Return a book
6. View issued books
7. Exit
"""
    while True:
        print(menu)
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            add_book(books)
        elif choice == "2":
            view_books(books)
        elif choice == "3":
            search_book(books)
        elif choice == "4":
            issue_book(books, issued)
        elif choice == "5":
            return_book(books, issued)
        elif choice == "6":
            view_issued(issued)
        elif choice == "7":
            print("Exiting program. All data saved.")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 7.\n")


if __name__ == "__main__":
    main()
