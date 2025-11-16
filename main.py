from flask import Flask, session, redirect, url_for, render_template, request, flash
import os, sqlite3
from werkzeug.security import check_password_hash
from datetime import datetime


app = Flask(__name__)
app.secret_key = os.urandom(24)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'dbs', 'Medical.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM Users WHERE username = ?', (username,)
        ).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            return redirect(url_for('index'))
        else:
            flash('Неправильный логин или пароль', 'error')
            return redirect(url_for('login'))
    
    return render_template('login.html')
   
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Выход прошел успешно', 'success')
    return redirect(url_for('index'))

@app.route('/')
def index():
    logged_in = 'username' in session  
    return render_template('index.html', logged_in=logged_in)

@app.route('/error')
def error():
    logged_in = 'username' in session  
    return render_template('error.html', logged_in=logged_in)

@app.route('/hospitals')
def get_hospitals():
    conn = get_db_connection()
    hospitals = conn.execute('SELECT * FROM Hospitals').fetchall()
    conn.close()
    return render_template('hospitals.html', hospitals=hospitals)
    
@app.route('/buildings')
def get_buildings():
    conn = get_db_connection()
    query = '''
        SELECT Buildings.BuildingID, Hospitals.Name AS HospitalName, Buildings.Name AS BuildingName
        FROM Buildings
        JOIN Hospitals ON Buildings.HospitalID = Hospitals.HospitalID
    '''
    buildings = conn.execute(query).fetchall()
    conn.close()
    return render_template('buildings.html', buildings=buildings)

@app.route('/departments')
def get_departments():
    conn = get_db_connection()
    query = '''
        SELECT Departments.DepartmentID, Buildings.Name AS BuildingName, Departments.Name AS DepartmentName
        FROM Departments
        JOIN Buildings ON Departments.BuildingID = Buildings.BuildingID
    '''
    departments = conn.execute(query).fetchall()
    conn.close()
    return render_template('departments.html', departments=departments)
    
@app.route('/doctor_schedules')
def get_doctor_schedules():
    conn = get_db_connection()
    query = '''
        SELECT DoctorSchedules.ScheduleID, Doctors.Name AS DoctorName, 
               DoctorSchedules.DayOfWeek, DoctorSchedules.StartTime, 
               DoctorSchedules.EndTime, Hospitals.Name AS HospitalName, 
               Polyclinics.Name AS PolyclinicName
        FROM DoctorSchedules
        JOIN Doctors ON DoctorSchedules.DoctorID = Doctors.DoctorID
        JOIN Hospitals ON DoctorSchedules.HospitalID = Hospitals.HospitalID
        JOIN Polyclinics ON DoctorSchedules.PolyclinicID = Polyclinics.PolyclinicID
    '''
    schedules = conn.execute(query).fetchall()
    conn.close()
    return render_template('doctor_schedules.html', schedules=schedules)
    
@app.route('/doctors')
def get_doctors():
    conn = get_db_connection() 
    query = '''
        SELECT Doctors.DoctorID, Doctors.Name, Specialties.Name AS Specialty, Degrees.Name AS Degree, 
               Titles.Name AS Title, Doctors.ExperienceYears, Hospitals.Name AS Hospital, Polyclinics.Name AS Polyclinic
        FROM Doctors
        LEFT JOIN Specialties ON Doctors.SpecialtyID = Specialties.SpecialtyID
        LEFT JOIN Degrees ON Doctors.DegreeID = Degrees.DegreeID
        LEFT JOIN Titles ON Doctors.TitleID = Titles.TitleID
        LEFT JOIN Hospitals ON Doctors.HospitalID = Hospitals.HospitalID
        LEFT JOIN Polyclinics ON Doctors.PolyclinicID = Polyclinics.PolyclinicID
    '''
    doctors = conn.execute(query).fetchall()
    conn.close()  

    return render_template('doctors.html', doctors=doctors)

@app.route('/laboratories')
def get_laboratories():
    conn = get_db_connection() 
    query = '''
        SELECT Laboratories.LaboratoryID, Laboratories.Name AS LaboratoryName,
               Profiles.Name AS Profile, Laboratories.Address, 
               Hospitals.Name AS HospitalName, Polyclinics.Name AS PolyclinicName
        FROM Laboratories
        LEFT JOIN Profiles ON Laboratories.ProfileID = Profiles.ProfileID
        LEFT JOIN Hospitals ON Laboratories.HospitalID = Hospitals.HospitalID
        LEFT JOIN Polyclinics ON Laboratories.PolyclinicID = Polyclinics.PolyclinicID
    '''
    laboratories = conn.execute(query).fetchall()  
    conn.close() 

    return render_template('laboratories.html', laboratories=laboratories)

@app.route('/patients')
def get_patients():
    logged_in = 'username' in session
    conn = get_db_connection()  
    query = '''
        SELECT Patients.PatientID, Patients.Name, Patients.DateOfBirth,
               Hospitals.Name AS CurrentHospital, Polyclinics.Name AS CurrentPolyclinic
        FROM Patients
        LEFT JOIN Hospitals ON Patients.CurrentHospitalID = Hospitals.HospitalID
        LEFT JOIN Polyclinics ON Patients.CurrentPolyclinicID = Polyclinics.PolyclinicID
    '''
    patients = conn.execute(query).fetchall() 
    conn.close()  

    return render_template('patients.html', patients=patients, logged_in=logged_in)

@app.route('/polyclinics')
def get_polyclinics():
    conn = get_db_connection() 
    query = '''
        SELECT Polyclinics.PolyclinicID, Polyclinics.Name, Polyclinics.Address,
               CASE 
                   WHEN Polyclinics.IsAttachedToHospital = 1 THEN 'Да'
                   ELSE 'Нет'
               END AS IsAttachedToHospital
        FROM Polyclinics
    '''
    polyclinics = conn.execute(query).fetchall() 
    conn.close()  

    return render_template('polyclinics.html', polyclinics=polyclinics)

@app.route('/staff')
def get_staff():
    conn = get_db_connection() 
    query = '''
        SELECT Staff.StaffID, Staff.Name, Staff.Role, 
               Hospitals.Name AS Hospital, Polyclinics.Name AS Polyclinic
        FROM Staff
        LEFT JOIN Hospitals ON Staff.HospitalID = Hospitals.HospitalID
        LEFT JOIN Polyclinics ON Staff.PolyclinicID = Polyclinics.PolyclinicID
    '''
    staff = conn.execute(query).fetchall() 
    conn.close()  

    return render_template('staff.html', staff=staff)

@app.route('/surgeries')
def get_surgeries():
    conn = get_db_connection()
    query = '''
        SELECT Surgeries.SurgeryID, Patients.Name AS PatientName, Doctors.Name AS DoctorName,
               Hospitals.Name AS HospitalName, Surgeries.SurgeryDate, Surgeries.Type, 
               SurgeryResults.Result AS SurgeryResult
        FROM Surgeries
        LEFT JOIN Patients ON Surgeries.PatientID = Patients.PatientID
        LEFT JOIN Doctors ON Surgeries.DoctorID = Doctors.DoctorID
        LEFT JOIN Hospitals ON Surgeries.HospitalID = Hospitals.HospitalID
        LEFT JOIN SurgeryResults ON Surgeries.ResultID = SurgeryResults.ResultID
    '''
    surgeries = conn.execute(query).fetchall()  
    conn.close()  

    return render_template('surgeries.html', surgeries=surgeries)

@app.route('/visits')
def get_visits():
    conn = get_db_connection()  
    query = '''
        SELECT Visits.VisitID, Patients.Name AS PatientName, Doctors.Name AS DoctorName,
               Polyclinics.Name AS PolyclinicName, Visits.VisitDate, Visits.Diagnosis
        FROM Visits
        LEFT JOIN Patients ON Visits.PatientID = Patients.PatientID
        LEFT JOIN Doctors ON Visits.DoctorID = Doctors.DoctorID
        LEFT JOIN Polyclinics ON Visits.PolyclinicID = Polyclinics.PolyclinicID
    '''
    visits = conn.execute(query).fetchall() 
    conn.close()  

    return render_template('visits.html', visits=visits)

@app.route('/wards')
def get_wards():
    conn = get_db_connection()  
    query = '''
        SELECT Wards.WardID, Departments.Name AS DepartmentName, Wards.BedCount
        FROM Wards
        LEFT JOIN Departments ON Wards.DepartmentID = Departments.DepartmentID
    '''
    wards = conn.execute(query).fetchall()  
    conn.close()  

    return render_template('wards.html', wards=wards)
    
@app.route('/patients/create', methods=['GET'])
def create_patient_form():
    if 'username' not in session:
        return redirect(url_for('error'))  
    conn = get_db_connection()
    hospitals = conn.execute("SELECT * FROM Hospitals").fetchall()
    polyclinics = conn.execute("SELECT * FROM Polyclinics").fetchall()
    conn.close()
    return render_template('create_patient.html', hospitals=hospitals, polyclinics=polyclinics)

@app.route('/patients/create', methods=['POST'])
def create_patient():
    if 'username' not in session:
        return redirect(url_for('error'))  
    name = request.form['name']
    date_of_birth = request.form['date_of_birth']
    hospital_id = request.form['hospital_id']
    polyclinic_id = request.form['polyclinic_id']

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO Patients (Name, DateOfBirth, CurrentHospitalID, CurrentPolyclinicID)
        VALUES (?, ?, ?, ?)
    ''', (name, date_of_birth, hospital_id, polyclinic_id))
    conn.commit()
    conn.close()
    return redirect(url_for('get_patients'))
    
@app.route('/patients/update/<int:patient_id>', methods=['GET', 'POST'])
def update_patient(patient_id):
    if 'username' not in session:
        return redirect(url_for('error'))  
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        date_of_birth = request.form['date_of_birth']
        hospital_id = request.form['hospital_id']
        polyclinic_id = request.form['polyclinic_id']

        conn.execute('''
            UPDATE Patients
            SET Name = ?, DateOfBirth = ?, CurrentHospitalID = ?, CurrentPolyclinicID = ?
            WHERE PatientID = ?
        ''', (name, date_of_birth, hospital_id, polyclinic_id, patient_id))
        conn.commit()
        conn.close()
        return redirect(url_for('get_patients'))

    patient = conn.execute("SELECT * FROM Patients WHERE PatientID = ?", (patient_id,)).fetchone()
    hospitals = conn.execute("SELECT * FROM Hospitals").fetchall()
    polyclinics = conn.execute("SELECT * FROM Polyclinics").fetchall()
    conn.close()
    return render_template('update_patient.html', patient=patient, hospitals=hospitals, polyclinics=polyclinics)

@app.route('/patients/delete/<int:patient_id>', methods=['POST'])
def delete_patient(patient_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM Patients WHERE PatientID = ?", (patient_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('get_patients'))
    
if __name__ == '__main__':
    app.run(debug=True)
    
   