import db

def get_all_classes():
    sql = "SELECT title, value FROM classes ORDER BY id"
    result = db.query(sql)

    classes = {}
    for title, value in result:
        if title not in classes:
            classes[title] = []
        classes[title].append(value)
    return classes

def add_book(title, author, year, description, user_id, classes):
    sql = """INSERT INTO books (title, author, year, description, user_id)
             VALUES (?, ?, ?, ?, ?)"""
    db.execute(sql, [title, author, year, description, user_id])
    book_id = db.last_insert_id()

    sql = "INSERT INTO book_classes (book_id, title, value) VALUES (?, ?, ?)"
    for class_title, class_value in classes:
        db.execute(sql, [book_id, class_title, class_value])
    return book_id

def get_books():
    sql = """SELECT books.id, books.title, books.author,
                    users.id user_id, users.username
             FROM books JOIN users ON books.user_id = users.id
             ORDER BY books.id DESC"""
    return db.query(sql)

def get_book(book_id):
    sql = """SELECT books.id,
                    books.title,
                    books.author,
                    books.year,
                    books.description,
                    users.id user_id,
                    users.username
             FROM books, users
             WHERE books.user_id = users.id AND
                   books.id = ?"""
    result = db.query(sql, [book_id])
    return result[0] if result else None

def get_classes(book_id):
    sql = "SELECT title, value FROM book_classes WHERE book_id = ? ORDER BY id"
    return db.query(sql, [book_id])

def update_book(book_id, title, author, year, description, classes):
    sql = """UPDATE books SET title = ?,
                              author = ?,
                              year = ?,
                              description = ?
                          WHERE id = ?"""
    db.execute(sql, [title, author, year, description, book_id])

    sql = "DELETE FROM book_classes WHERE book_id = ?"
    db.execute(sql, [book_id])

    sql = "INSERT INTO book_classes (book_id, title, value) VALUES (?, ?, ?)"
    for class_title, class_value in classes:
        db.execute(sql, [book_id, class_title, class_value])

def find_books(query):
    sql = """SELECT id, title, author
             FROM books
             WHERE title LIKE ? OR author LIKE ? OR description LIKE ?
             ORDER BY id DESC"""
    like = "%" + query + "%"
    return db.query(sql, [like, like, like])

def add_review(book_id, user_id, grade, comment):
    sql = """INSERT INTO reviews (book_id, user_id, grade, comment)
             VALUES (?, ?, ?, ?)"""
    db.execute(sql, [book_id, user_id, grade, comment])

def get_reviews(book_id):
    sql = """SELECT reviews.grade,
                    reviews.comment,
                    users.id user_id,
                    users.username
             FROM reviews JOIN users ON reviews.user_id = users.id
             WHERE reviews.book_id = ?
             ORDER BY reviews.id DESC"""
    return db.query(sql, [book_id])

def get_review_stats(book_id):
    sql = """SELECT COUNT(id) review_count, AVG(grade) average_grade
             FROM reviews
             WHERE book_id = ?"""
    return db.query(sql, [book_id])[0]

def remove_book(book_id):
    sql = "DELETE FROM reviews WHERE book_id = ?"
    db.execute(sql, [book_id])
    sql = "DELETE FROM book_classes WHERE book_id = ?"
    db.execute(sql, [book_id])
    sql = "DELETE FROM books WHERE id = ?"
    db.execute(sql, [book_id])
