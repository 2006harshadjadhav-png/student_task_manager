from flask import Flask, request, render_template, redirect, session

from db_config import get_database_connection

# Create flask application

app = Flask(__name__)

app.secret_key = 'student_task_manager_secret_key'

# ---------------- LOGIN PAGE ----------------

@app.route('/login', methods=['GET', 'POST'])

def login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        # Create database connection

        connection = get_database_connection()

        # Create cursor object

        cursor = connection.cursor(dictionary=True)

        # Query

        query = """

            SELECT * FROM users

            WHERE username = %s AND password = %s

        """

        cursor.execute(query, (username, password))

        user = cursor.fetchone()

        cursor.close()

        connection.close()

        # Check if user is authenticated

        if user:

            session['user_id'] = user['user_id']

            session['full_name'] = user['full_name']

            # If user present in session redirect to the dashboard

            return redirect('/')

        else:

            return render_template(

                'login.html',

                error='Invalid Username or Password'

            )

    return render_template(

        'login.html',

        error=None

    )

# ---------------- LOGOUT ROUTE ----------------

@app.route('/logout')

def logout():

    session.clear()

    return redirect('/login')

# ---------------- HOME PAGE ----------------

@app.route('/')

def home():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # create database connction

    connection = get_database_connection()

    cursor = connection.cursor()

    #---------------------------------------------

    # Total Students

    #---------------------------------------------

    cursor.execute("SELECT COUNT(*) FROM students")

    total_students = cursor.fetchone()[0]

    #---------------------------------------------

    # Total Tasks

    #---------------------------------------------

    cursor.execute("SELECT COUNT(*) FROM tasks")

    total_tasks = cursor.fetchone()[0]

    #---------------------------------------------

    # Total Attendance record

    #---------------------------------------------

    cursor.execute("SELECT COUNT(*) FROM attendance")

    total_attendance = cursor.fetchone()[0]

    #---------------------------------------------

    # Total task Assignments

    #---------------------------------------------

    cursor.execute("SELECT COUNT(*) FROM student_tasks")

    total_assignments = cursor.fetchone()[0]

    # Close connection

    cursor.close()

    connection.close()

    # Load dashboard page

    return render_template(

        'index.html',

        total_students=total_students,

        total_tasks=total_tasks,

        total_attendance=total_attendance,

        total_assignments=total_assignments

    )

# ---------------- ADD STUDENT ----------------

@app.route('/add_student/', methods=['GET', 'POST'])

def add_student():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']

        last_name = request.form['last_name']

        gender = request.form['gender']

        mobile_number = request.form['mobile_number']

        email = request.form['email']

        course_name = request.form['course_name']

        query = """

            INSERT INTO students

            (first_name, last_name, gender, mobile_number, email, course_name, admission_date)

            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())

        """

        cursor.execute(query, (first_name, last_name, gender, mobile_number, email, course_name))

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    cursor.close()

    connection.close()

    return render_template('add_student.html')

# ---------------- SHOW ALL STUDENTS ----------------

@app.route('/students')

def students():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students")

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template('students.html', students=student_list)

# ---------------- EDIT STUDENT ----------------

@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])

def edit_student(student_id):

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']

        last_name = request.form['last_name']

        gender = request.form['gender']

        mobile_number = request.form['mobile_number']

        email = request.form['email']

        course_name = request.form['course_name']

        query = """

            UPDATE students SET

                first_name = %s,

                last_name = %s,

                gender = %s,

                mobile_number = %s,

                email = %s,

                course_name = %s

            WHERE student_id = %s

        """

        cursor.execute(query, (first_name, last_name, gender, mobile_number, email, course_name, student_id))

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))

    student = cursor.fetchone()

    cursor.close()

    connection.close()

    return render_template('edit_student.html', student=student)

# ---------------- DELETE STUDENT ----------------

@app.route('/delete_student/<int:student_id>')

def delete_student(student_id):

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))

    connection.commit()

    cursor.close()

    connection.close()

    return redirect('/students')

# ---------------- ATTENDANCE FORM ----------------

@app.route('/attendance', methods=['GET', 'POST'])

def attendance():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        student_id = request.form.get('student_id')

        attendance_date = request.form.get('attendance_date')

        attendance_status = request.form.get('attendance_status')

        remarks = request.form.get('remarks')

        if not student_id:

            cursor.close()

            connection.close()

            return redirect('/attendance')

        query = """

            INSERT INTO attendance

            (student_id, attendance_date, attendance_status, remarks)

            VALUES (%s, %s, %s, %s)

        """

        cursor.execute(query, (int(student_id), attendance_date, attendance_status, remarks))

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/attendance')

    cursor.execute("SELECT * FROM students ORDER BY first_name")

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template('attendance.html', students=student_list)

# ---------------- ATTENDANCE REPORT ----------------

@app.route('/attendance_report')

def attendance_report():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = """

        SELECT

            attendance.attendance_id,

            attendance.attendance_date,

            attendance.attendance_status,

            attendance.remarks,

            students.first_name,

            students.last_name,

            students.course_name

        FROM attendance

        INNER JOIN students ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC

    """

    cursor.execute(query)

    attendance_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template('attendance_report.html', attendance_report=attendance_list)

# ---------------- ADD TASK ----------------

@app.route('/add_task', methods=['GET', 'POST'])

def add_task():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        # Get form data

        task_name = request.form['task_name']

        due_date = request.form['due_date']

        maximum_marks = request.form['maximum_marks']

        task_description = request.form['task_description']

        # SQL INSERT query

        query = """

            INSERT INTO tasks

            (task_name, due_date, maximum_marks, task_description)

            VALUES (%s, %s, %s, %s)

        """

        # Execute query

        cursor.execute(query, (task_name, due_date, maximum_marks, task_description))

        # Save changes

        connection.commit()

        # Close connection

        cursor.close()

        connection.close()

        return redirect('/tasks')

    cursor.close()

    connection.close()

    return render_template('add_task.html')

# ---------------- SHOW ALL TASKS ----------------

@app.route('/tasks')

def tasks():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    # Create cursor object

    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tasks ORDER BY task_id DESC")

    # Fetch tasks list

    task_list = cursor.fetchall()

    # Close connection

    cursor.close()

    connection.close()

    return render_template('tasks.html', tasks=task_list)

# =========================================================

# ---------------- ASSIGN TASK - NEW ----------------

# =========================================================

@app.route('/assign_task', methods=['GET', 'POST'])

def assign_task():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    # Create cursor object

    cursor = connection.cursor(dictionary=True)

    # If user clicked Save button

    if request.method == 'POST':

        # Get data from form

        student_id = request.form['student_id']

        task_id = request.form['task_id']

        submission_status = request.form['submission_status']

        marks_obtained = request.form['marks_obtained']

        remarks = request.form['remarks']

        # Insert data into student_tasks table

        # CURDATE() will insert today's date automatically

        query = """

            INSERT INTO student_tasks

            (student_id, task_id, submission_status, marks_obtained, remarks, submission_date)

            VALUES (%s, %s, %s, %s, %s, CURDATE())

        """

        cursor.execute(query, (student_id, task_id, submission_status, marks_obtained, remarks))

        # Save changes in database

        connection.commit()

        # Close connection

        cursor.close()

        connection.close()

        # After save, go to report page

        return redirect('/student_tasks')

    # If user only opened the page - GET method

    # Get students list for dropdown

    cursor.execute("SELECT * FROM students ORDER BY first_name")

    student_list = cursor.fetchall()

    # Get tasks list for dropdown

    cursor.execute("SELECT * FROM tasks ORDER BY task_name")

    task_list = cursor.fetchall()

    # Close connection

    cursor.close()

    connection.close()

    # Send both lists to assign_task.html

    return render_template('assign_task.html', students=student_list, tasks=task_list)

# =========================================================

# ---------------- STUDENT TASK REPORT - NEW ----------------

# =========================================================

@app.route('/student_tasks')

def student_tasks():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    # Create cursor object

    cursor = connection.cursor(dictionary=True)

    # Join 3 tables to get full details

    # student_tasks = marks and status

    # students = student name

    # tasks = task name and maximum marks

    query = """

        SELECT

            st.student_task_id,

            s.first_name,

            s.last_name,

            t.task_name,

            st.submission_status,

            st.marks_obtained,

            t.maximum_marks,

            st.submission_date,

            st.remarks

        FROM student_tasks st

        JOIN students s ON st.student_id = s.student_id

        JOIN tasks t ON st.task_id = t.task_id

        ORDER BY st.student_task_id DESC

    """

    cursor.execute(query)

    # Fetch all records

    task_records = cursor.fetchall()

    # Close connection

    cursor.close()

    connection.close()

    # Send data to student_tasks.html

    return render_template('student_tasks.html', task_records=task_records)

# ---------------- ATTENDANCE SUMMARY REPORT ----------------

@app.route('/attendance_summary')

def attendance_summary():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    # Create cursor object

    cursor = connection.cursor(dictionary=True)

    # SQL query with conditional statement and aggregate functions

    query = """

        SELECT

            attendance_date,

            COUNT(*) AS total_records,

            SUM(

                CASE

                    WHEN attendance_status = 'Present'

                    THEN 1

                    ELSE 0

                END

            ) AS total_present,

            SUM(

                CASE

                    WHEN attendance_status = 'Absent'

                    THEN 1

                    ELSE 0

                END

            ) AS total_absent,

            SUM(

                CASE

                    WHEN attendance_status = 'Leave'

                    THEN 1

                    ELSE 0

                END

            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC

    """

    # Run Query

    cursor.execute(query)

    # Fetch attendance summary records

    attendance_summary_records = cursor.fetchall()

    # Close connection

    cursor.close()

    connection.close()

    return render_template(

        'attendance_summary.html',

        attendance_summary_records=attendance_summary_records

    )

# ---------------- PERFORMANCE REPORT ----------------

@app.route('/performance_report')

def performance_report():

    # check user login

    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    # Create cursor object

    cursor = connection.cursor(dictionary=True)

    # SQL query with JOIN, GROUP BY, aggregate functions

    query = """

        SELECT

            students.student_id AS student_id,

            students.first_name,

            students.last_name,

            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(

                CASE

                    WHEN student_tasks.submission_status = 'Submitted'

                    THEN 1

                    ELSE 0

                END

            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks

            ON students.student_id = student_tasks.student_id

        GROUP BY

            students.student_id,

            students.first_name,

            students.last_name,

            students.course_name

        ORDER BY total_marks DESC

    """

    # Run Query

    cursor.execute(query)

    # Fetch report data

    performance_records = cursor.fetchall()

    # Close connection

    cursor.close()

    connection.close()

    # Load Page

    return render_template(

        'performance_report.html',

        performance_records=performance_records

    )

# ---------------- RUN APP ----------------

if __name__ == '__main__':

    app.run(debug=True)