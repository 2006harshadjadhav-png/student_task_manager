import mysql.connector


# Database Connection Details
def get_database_connection():

    connection =mysql.connector.connect(

    host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    user = "1PbptBbX8JEDrar.root",
    password ="CgbqwT3Cf8QKBlGp",
    database = "student_task_manager",
    port = "4000"

    )

    return connection