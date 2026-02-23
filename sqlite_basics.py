import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON;")
cursor = conn.cursor()

def print_table(cursor, table_name):
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    print(f"\nTable: {table_name}")
    print(" | ".join(columns))
    print("-" * 40)
    for row in rows:
        print(" | ".join(str(value) for value in row))

cursor.execute("""
CREATE TABLE student (
    student_id INT PRIMARY KEY,
    name TEXT NOT NULL,
    age INT
)
""")

cursor.execute("""
CREATE TABLE registered_courses (
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
)
""")

cursor.execute("""
CREATE TABLE grades (
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    grade REAL NOT NULL,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id, course_id)
        REFERENCES registered_courses(student_id, course_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
)
""")

students = [
    (1, "Alice", 20),
    (2, "Bob", 22),
    (3, "Charlie", 21),
]
cursor.executemany("INSERT INTO student VALUES (?, ?, ?)", students)

registrations = [
    (1, 101), (1, 102),
    (2, 101), (2, 103),
    (3, 102), (3, 103),
]
cursor.executemany("INSERT INTO registered_courses VALUES (?, ?)", registrations)

student_grades = [
    (1, 101, 88.5),
    (1, 102, 94.0),
    (2, 101, 79.0),
    (2, 103, 92.0),
    (3, 102, 86.0),
    (3, 103, 86.0),
]
cursor.executemany("INSERT INTO grades VALUES (?, ?, ?)", student_grades)

conn.commit()

print_table(cursor, "student")
print_table(cursor, "registered_courses")
print_table(cursor, "grades")

cursor.execute("""
SELECT g.student_id, g.course_id, g.grade AS max_grade
FROM grades g
JOIN (
    SELECT student_id, MAX(grade) AS max_grade
    FROM grades
    GROUP BY student_id
) m
ON g.student_id = m.student_id AND g.grade = m.max_grade
ORDER BY g.student_id;
""")
print("\nMax grade per student (student_id, course_id, max_grade):")
for row in cursor.fetchall():
    print(row)

cursor.execute("""
SELECT student_id, ROUND(AVG(grade), 2) AS avg_grade
FROM grades
GROUP BY student_id
ORDER BY student_id;
""")
print("\nAverage grade per student (student_id, avg_grade):")
for row in cursor.fetchall():
    print(row)

conn.close()