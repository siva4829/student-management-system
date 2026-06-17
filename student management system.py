from flask import Flask, request, render_template,redirect, url_for
import psycopg2,os
from dotenv import load_dotenv

app = Flask(__name__)
load_dotenv()
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_DATABASE"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    port=os.getenv("DB_PORT")
)
# Home Page
cur = conn.cursor()
@app.route('/')
def home():
    return render_template("index.html")

@app.route("/choice", methods=["POST"])
def choice():
    selected = request.form.get("choice")

    if selected == "addStudent":
        return redirect("/addStudent")

    elif selected == "editStudent":
        return redirect("/edit_students")

    elif selected == "viewStudent":
        return redirect("/view_students")


    elif selected == "deleteStudent":

        return redirect("/delete_student")

    # ⭐ IMPORTANT fallback
    return "Invalid choice", 400

# Form Submit Route
@app.route('/addStudent', methods=['GET', 'POST'])
def add_student():

    # Open HTML Page
    if request.method == 'GET':
        return render_template("addStudent.html")

    # Save Form Data
    elif request.method == 'POST':

        name = request.form.get('student_name')
        age = request.form.get('student_age')
        department = request.form.get('student_department')

        query = """
        INSERT INTO students(student_name, student_age, student_department)
        VALUES (%s, %s, %s)
        """

        values = (name, age, department)

        cur.execute(query, values)

        conn.commit()

        return f"""
        <div style="text-align: center;">
        <h1>Student Added Successfully</h1>

        <h2>Name: {name}</h2>
        <h2>Age: {age}</h2>
        <h2>Department: {department}</h2>
        </div>
        """
@app.route("/view_students")
def view_students():
    query = "SELECT * FROM students"
    cur.execute(query)

    students = cur.fetchall()

    return render_template(
        "viewStudent.html",
        students=students
    )
@app.route("/edit_students", methods=["GET", "POST"])
def edit_students():

    if request.method == "POST":
        name = request.form.get("student_name")
        age = request.form.get("student_age")
        department = request.form.get("student_department")

        fields = []
        values = []

        if name:
            fields.append("student_name=%s")
            values.append(name)

        if age:
            fields.append("student_age=%s")
            values.append(age)

        if department:
            fields.append("student_department=%s")
            values.append(department)



        student_id = request.form.get("id")
        values.append(student_id)

        query = f"""
        UPDATE students
        SET {", ".join(fields)}
        WHERE id=%s
        """

        cur.execute(query, values)
        conn.commit()

        return "Student updated successfully"

    # ⭐ THIS IS REQUIRED (for GET request)
    return render_template("editStudent.html")

@app.route('/delete_student', methods=['GET', 'POST'])
def delete_student():

    if request.method == 'GET':
        return render_template("deleteStudent.html")

    student_id = request.form.get("id")

    query = """
    DELETE FROM students
    WHERE id=%s
    """

    cur.execute(query, (student_id,))
    conn.commit()

    return "Student deleted successfully"
if __name__ == '__main__':
    app.run(debug=True)