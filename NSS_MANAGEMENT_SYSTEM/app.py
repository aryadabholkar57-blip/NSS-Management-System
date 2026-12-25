from flask import Flask, render_template, request, redirect
from database import get_db_connection

app = Flask(__name__)


# =========================================================
# LOGIN / DASHBOARD
# =========================================================

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor()

        # Total Volunteers
        cursor.execute("SELECT COUNT(*) FROM volunteers")
        total_volunteers = cursor.fetchone()[0]

        # Total Activities
        cursor.execute("SELECT COUNT(*) FROM activities")
        total_activities = cursor.fetchone()[0]

        # Total Attendance
        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_attendance = cursor.fetchone()[0]

        # Total NSS Hours
        cursor.execute(
            "SELECT COALESCE(SUM(hours_completed), 0) FROM nss_hours"
        )
        total_hours = cursor.fetchone()[0]

        cursor.close()
        connection.close()

        return render_template(
            "dashboard.html",
            total_volunteers=total_volunteers,
            total_activities=total_activities,
            total_attendance=total_attendance,
            total_hours=total_hours
        )

    return render_template("login.html")


# =========================================================
# VOLUNTEERS - DISPLAY & SEARCH
# =========================================================

@app.route("/volunteers")
def volunteers():

    search = request.args.get("search", "").strip()

    connection = get_db_connection()
    cursor = connection.cursor()

    if search:

        query = """
        SELECT *
        FROM volunteers
        WHERE name LIKE %s
        OR roll_no LIKE %s
        ORDER BY volunteer_id DESC
        """

        search_value = "%" + search + "%"

        cursor.execute(
            query,
            (search_value, search_value)
        )

    else:

        cursor.execute(
            "SELECT * FROM volunteers ORDER BY volunteer_id DESC"
        )

    volunteers = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "volunteers.html",
        volunteers=volunteers,
        search=search
    )


# =========================================================
# ADD VOLUNTEER
# =========================================================

@app.route("/add_volunteer", methods=["POST"])
def add_volunteer():

    name = request.form["name"]
    roll_no = request.form["roll_no"]
    student_class = request.form["class"]
    course = request.form["course"]
    year = request.form["year"]
    contact = request.form["contact"]
    email = request.form["email"]

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO volunteers
    (name, roll_no, class, course, year, contact, email)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        name,
        roll_no,
        student_class,
        course,
        year,
        contact,
        email
    )

    cursor.execute(query, values)
    connection.commit()

    cursor.close()
    connection.close()

    return redirect("/volunteers")


# =========================================================
# EDIT VOLUNTEER
# =========================================================

@app.route(
    "/edit_volunteer/<int:volunteer_id>",
    methods=["GET", "POST"]
)
def edit_volunteer(volunteer_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        name = request.form["name"]
        roll_no = request.form["roll_no"]
        student_class = request.form["class"]
        course = request.form["course"]
        year = request.form["year"]
        contact = request.form["contact"]
        email = request.form["email"]

        query = """
        UPDATE volunteers
        SET name = %s,
            roll_no = %s,
            class = %s,
            course = %s,
            year = %s,
            contact = %s,
            email = %s
        WHERE volunteer_id = %s
        """

        values = (
            name,
            roll_no,
            student_class,
            course,
            year,
            contact,
            email,
            volunteer_id
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/volunteers")

    cursor.execute(
        "SELECT * FROM volunteers WHERE volunteer_id = %s",
        (volunteer_id,)
    )

    volunteer = cursor.fetchone()

    cursor.close()
    connection.close()

    if volunteer is None:
        return "Volunteer not found"

    return render_template(
        "edit_volunteer.html",
        volunteer=volunteer
    )


# =========================================================
# DELETE VOLUNTEER
# =========================================================

@app.route("/delete_volunteer/<int:volunteer_id>")
def delete_volunteer(volunteer_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Delete related attendance records
        cursor.execute(
            "DELETE FROM attendance WHERE volunteer_id = %s",
            (volunteer_id,)
        )

        # Delete related NSS hours records
        cursor.execute(
            "DELETE FROM nss_hours WHERE volunteer_id = %s",
            (volunteer_id,)
        )

        # Delete volunteer
        cursor.execute(
            "DELETE FROM volunteers WHERE volunteer_id = %s",
            (volunteer_id,)
        )

        connection.commit()

    except Exception as e:

        connection.rollback()
        print("Delete Volunteer Error:", e)

    finally:

        cursor.close()
        connection.close()

    return redirect("/volunteers")


# =========================================================
# ACTIVITIES - DISPLAY, SEARCH & FILTER
# =========================================================

@app.route("/activities", methods=["GET", "POST"])
def activities():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # ADD ACTIVITY
    if request.method == "POST":

        activity_name = request.form["activity_name"]
        activity_date = request.form["activity_date"]
        venue = request.form["venue"]
        activity_type = request.form["activity_type"]
        description = request.form["description"]
        hours = request.form["hours"]

        query = """
        INSERT INTO activities
        (activity_name, activity_date, venue, activity_type, description, hours)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            activity_name,
            activity_date,
            venue,
            activity_type,
            description,
            hours
        )

        cursor.execute(query, values)
        connection.commit()

    # SEARCH
    search = request.args.get("search", "").strip()

    # ACTIVITY TYPE FILTER
    activity_type = request.args.get(
        "activity_type", ""
    ).strip()

    query = """
    SELECT *
    FROM activities
    WHERE 1=1
    """

    values = []

    if search:

        query += """
        AND activity_name LIKE %s
        """

        values.append("%" + search + "%")

    if activity_type:

        query += """
        AND activity_type = %s
        """

        values.append(activity_type)

    query += """
    ORDER BY activity_date DESC
    """

    cursor.execute(
        query,
        tuple(values)
    )

    activities = cursor.fetchall()

    # Get activity types
    cursor.execute("""
        SELECT DISTINCT activity_type
        FROM activities
        WHERE activity_type IS NOT NULL
        AND activity_type != ''
        ORDER BY activity_type
    """)

    type_records = cursor.fetchall()

    activity_types = [
        record["activity_type"]
        for record in type_records
    ]

    cursor.close()
    connection.close()

    return render_template(
        "activities.html",
        activities=activities,
        search=search,
        activity_type=activity_type,
        activity_types=activity_types
    )


# =========================================================
# EDIT ACTIVITY
# =========================================================

@app.route(
    "/edit_activity/<int:activity_id>",
    methods=["GET", "POST"]
)
def edit_activity(activity_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        activity_name = request.form["activity_name"]
        activity_date = request.form["activity_date"]
        venue = request.form["venue"]
        activity_type = request.form["activity_type"]
        description = request.form["description"]
        hours = request.form["hours"]

        query = """
        UPDATE activities
        SET activity_name = %s,
            activity_date = %s,
            venue = %s,
            activity_type = %s,
            description = %s,
            hours = %s
        WHERE activity_id = %s
        """

        values = (
            activity_name,
            activity_date,
            venue,
            activity_type,
            description,
            hours,
            activity_id
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/activities")

    cursor.execute(
        "SELECT * FROM activities WHERE activity_id = %s",
        (activity_id,)
    )

    activity = cursor.fetchone()

    cursor.close()
    connection.close()

    if activity is None:
        return "Activity not found"

    return render_template(
        "edit_activity.html",
        activity=activity
    )


# =========================================================
# DELETE ACTIVITY
# =========================================================

@app.route("/delete_activity/<int:activity_id>")
def delete_activity(activity_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Delete attendance related to activity
        cursor.execute(
            "DELETE FROM attendance WHERE activity_id = %s",
            (activity_id,)
        )

        # Delete NSS hours related to activity
        cursor.execute(
            "DELETE FROM nss_hours WHERE activity_id = %s",
            (activity_id,)
        )

        # Delete activity
        cursor.execute(
            "DELETE FROM activities WHERE activity_id = %s",
            (activity_id,)
        )

        connection.commit()

    except Exception as e:

        connection.rollback()
        print("Delete Activity Error:", e)

    finally:

        cursor.close()
        connection.close()

    return redirect("/activities")


# =========================================================
# ATTENDANCE
# =========================================================

@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # MARK ATTENDANCE
    if request.method == "POST":

        volunteer_id = request.form["volunteer_id"]
        activity_id = request.form["activity_id"]
        status = request.form["status"]

        query = """
        INSERT INTO attendance
        (volunteer_id, activity_id, status)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (
                volunteer_id,
                activity_id,
                status
            )
        )

        connection.commit()

    # SEARCH
    search = request.args.get(
        "search", ""
    ).strip()

    # STATUS FILTER
    status_filter = request.args.get(
        "status", ""
    ).strip()

    # GET ATTENDANCE RECORDS
    query = """
    SELECT
        attendance.attendance_id,
        volunteers.name AS volunteer_name,
        activities.activity_name AS activity_name,
        attendance.status
    FROM attendance

    JOIN volunteers
        ON attendance.volunteer_id =
           volunteers.volunteer_id

    JOIN activities
        ON attendance.activity_id =
           activities.activity_id

    WHERE 1=1
    """

    values = []

    if search:

        query += """
        AND volunteers.name LIKE %s
        """

        values.append("%" + search + "%")

    if status_filter:

        query += """
        AND attendance.status = %s
        """

        values.append(status_filter)

    query += """
    ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(
        query,
        tuple(values)
    )

    attendance_records = cursor.fetchall()

    # GET VOLUNTEERS
    cursor.execute("""
        SELECT volunteer_id, name
        FROM volunteers
        ORDER BY name
    """)

    volunteers = cursor.fetchall()

    # GET ACTIVITIES
    cursor.execute("""
        SELECT activity_id, activity_name
        FROM activities
        ORDER BY activity_date DESC
    """)

    activities = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "attendance.html",
        attendance=attendance_records,
        volunteers=volunteers,
        activities=activities,
        search=search,
        status=status_filter
    )
    # =========================================================
# EDIT ATTENDANCE
# =========================================================

@app.route("/edit_attendance/<int:attendance_id>", methods=["GET", "POST"])
def edit_attendance(attendance_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        volunteer_id = request.form["volunteer_id"]
        activity_id = request.form["activity_id"]
        status = request.form["status"]

        cursor.execute("""
            UPDATE attendance
            SET volunteer_id = %s,
                activity_id = %s,
                status = %s
            WHERE attendance_id = %s
        """, (
            volunteer_id,
            activity_id,
            status,
            attendance_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/attendance")

    cursor.execute("""
        SELECT
            attendance_id,
            volunteer_id,
            activity_id,
            status
        FROM attendance
        WHERE attendance_id = %s
    """, (attendance_id,))

    record = cursor.fetchone()

    cursor.execute("""
        SELECT volunteer_id, name
        FROM volunteers
        ORDER BY name
    """)
    volunteers = cursor.fetchall()

    cursor.execute("""
        SELECT activity_id, activity_name
        FROM activities
        ORDER BY activity_name
    """)
    activities = cursor.fetchall()

    cursor.close()
    connection.close()

    if record is None:
        return "Attendance record not found"

    return render_template(
        "edit_attendance.html",
        record=record,
        volunteers=volunteers,
        activities=activities
    )


# =========================================================
# DELETE ATTENDANCE
# =========================================================

@app.route("/delete_attendance/<int:attendance_id>")
def delete_attendance(attendance_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            DELETE FROM attendance
            WHERE attendance_id = %s
        """, (attendance_id,))

        connection.commit()

    except Exception as e:

        connection.rollback()
        print("Delete Attendance Error:", e)

    finally:

        cursor.close()
        connection.close()

    return redirect("/attendance")


# =========================================================
# NSS HOURS
# =========================================================

@app.route("/nss_hours", methods=["GET", "POST"])
def nss_hours():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # =========================
    # ADD NSS HOURS
    # =========================

    if request.method == "POST":

        volunteer_id = request.form["volunteer_id"]
        activity_id = request.form["activity_id"]
        hours = request.form["hours"]

        cursor.execute("""
            INSERT INTO nss_hours
            (volunteer_id, activity_id, hours_completed)
            VALUES (%s, %s, %s)
        """, (
            volunteer_id,
            activity_id,
            hours
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/nss_hours")

    # =========================
    # SEARCH
    # =========================

    search = request.args.get("search", "").strip()

    # =========================
    # GET VOLUNTEERS
    # =========================

    cursor.execute("""
        SELECT volunteer_id, name
        FROM volunteers
        ORDER BY name
    """)

    volunteers = cursor.fetchall()

    # =========================
    # GET ACTIVITIES
    # =========================

    cursor.execute("""
        SELECT activity_id, activity_name
        FROM activities
        ORDER BY activity_name
    """)

    activities = cursor.fetchall()

    # =========================
    # GET NSS HOURS RECORDS
    # =========================

    if search:

        cursor.execute("""
            SELECT
                n.hours_id,
                v.name AS volunteer_name,
                a.activity_name AS activity_name,
                n.hours_completed
            FROM nss_hours n
            LEFT JOIN volunteers v
                ON n.volunteer_id = v.volunteer_id
            LEFT JOIN activities a
                ON n.activity_id = a.activity_id
            WHERE v.name LIKE %s
            ORDER BY n.hours_id DESC
        """, (
            "%" + search + "%",
        ))

    else:

        cursor.execute("""
            SELECT
                n.hours_id,
                v.name AS volunteer_name,
                a.activity_name AS activity_name,
                n.hours_completed
            FROM nss_hours n
            LEFT JOIN volunteers v
                ON n.volunteer_id = v.volunteer_id
            LEFT JOIN activities a
                ON n.activity_id = a.activity_id
            ORDER BY n.hours_id DESC
        """)

    nss_hours_records = cursor.fetchall()

    # =========================
    # TOTAL NSS HOURS
    # =========================

    if search:

        cursor.execute("""
            SELECT COALESCE(SUM(n.hours_completed), 0) AS total_hours
            FROM nss_hours n
            LEFT JOIN volunteers v
                ON n.volunteer_id = v.volunteer_id
            WHERE v.name LIKE %s
        """, (
            "%" + search + "%",
        ))

    else:

        cursor.execute("""
            SELECT COALESCE(SUM(hours_completed), 0) AS total_hours
            FROM nss_hours
        """)

    total_hours = cursor.fetchone()["total_hours"]

    cursor.close()
    connection.close()

    return render_template(
        "nss_hours.html",
        volunteers=volunteers,
        activities=activities,
        nss_hours=nss_hours_records,
        search=search,
        total_hours=total_hours
    )


# =========================================================
# EDIT NSS HOURS
# =========================================================

@app.route(
    "/edit_nss_hours/<int:hours_id>",
    methods=["GET", "POST"]
)
def edit_nss_hours(hours_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        volunteer_id = request.form["volunteer_id"]
        activity_id = request.form["activity_id"]
        hours = request.form["hours"]

        cursor.execute("""
            UPDATE nss_hours
            SET volunteer_id = %s,
                activity_id = %s,
                hours_completed = %s
            WHERE hours_id = %s
        """, (
            volunteer_id,
            activity_id,
            hours,
            hours_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/nss_hours")

    # Get existing record

    cursor.execute("""
        SELECT
            hours_id,
            volunteer_id,
            activity_id,
            hours_completed
        FROM nss_hours
        WHERE hours_id = %s
    """, (hours_id,))

    record = cursor.fetchone()

    # Get volunteers

    cursor.execute("""
        SELECT volunteer_id, name
        FROM volunteers
        ORDER BY name
    """)

    volunteers = cursor.fetchall()

    # Get activities

    cursor.execute("""
        SELECT activity_id, activity_name
        FROM activities
        ORDER BY activity_name
    """)

    activities = cursor.fetchall()

    cursor.close()
    connection.close()

    if record is None:
        return "NSS Hours record not found"

    return render_template(
        "edit_nss_hours.html",
        record=record,
        volunteers=volunteers,
        activities=activities
    )


# =========================================================
# DELETE NSS HOURS
# =========================================================

@app.route("/delete_nss_hours/<int:hours_id>")
def delete_nss_hours(hours_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            DELETE FROM nss_hours
            WHERE hours_id = %s
        """, (hours_id,))

        connection.commit()

    except Exception as e:

        connection.rollback()
        print("Delete NSS Hours Error:", e)

    finally:

        cursor.close()
        connection.close()

    return redirect("/nss_hours")
   

# =========================================================
# NOTICE - ADD, DISPLAY & SEARCH
# =========================================================

@app.route("/notice", methods=["GET", "POST"])
def notice():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True )

    # =========================
    # ADD NOTICE
    # =========================

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        notice_date = request.form["notice_date"]

        query = """
        INSERT INTO notices
        (title, description, notice_date)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (
                title,
                description,
                notice_date
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/notice")

    # =========================
    # SEARCH
    # =========================

    search = request.args.get(
        "search", ""
    ).strip()

    # =========================
    # GET NOTICES
    # =========================

    if search:

        cursor.execute("""
            SELECT *
            FROM notices
            WHERE title LIKE %s
            ORDER BY notice_date DESC
        """, (
            "%" + search + "%",
        ))

    else:

        cursor.execute("""
            SELECT *
            FROM notices
            ORDER BY notice_date DESC
        """)

    notices = cursor.fetchall()

    cursor.close()
    connection.close()

    # =========================
    # SEND DATA TO HTML
    # =========================

    return render_template(
        "notice.html",
        notices=notices,
        search=search
    )
    # =========================================================
# EDIT NOTICE
# =========================================================

@app.route("/edit_notice/<int:notice_id>", methods=["GET", "POST"])
def edit_notice(notice_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    # UPDATE NOTICE
    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        notice_date = request.form["notice_date"]

        query = """
        UPDATE notices
        SET title = %s,
            description = %s,
            notice_date = %s
        WHERE notice_id = %s
        """

        cursor.execute(
            query,
            (
                title,
                description,
                notice_date,
                notice_id
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/notice")

    # GET NOTICE
    cursor.execute(
        "SELECT * FROM notices WHERE notice_id = %s",
        (notice_id,)
    )

    notice = cursor.fetchone()

    cursor.close()
    connection.close()

    if notice is None:
        return "Notice not found"

    return render_template(
        "edit_notice.html",
        notice=notice
    )
# =========================================================
# DELETE NOTICE
# =========================================================

@app.route("/delete_notice/<int:notice_id>")
def delete_notice(notice_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "DELETE FROM notices WHERE notice_id = %s",
            (notice_id,)
        )

        connection.commit()

    except Exception as e:

        connection.rollback()
        print("Delete Notice Error:", e)

    finally:

        cursor.close()
        connection.close()

    return redirect("/notice")
# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)