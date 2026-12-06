"""
HOSPITAL BILLING SYSTEM
Python + SQLite mini-project

Run: python hospital_billing_system.py
Database file: hospital_billing.db (created automatically)
"""

import sqlite3
from datetime import datetime

DB_NAME = "hospital_billing.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_tables():
    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS Patient (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                phone TEXT,
                address TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS Doctor (
                doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                doctor_name TEXT NOT NULL,
                department TEXT NOT NULL,
                consultation_fee REAL NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS Billing (
                bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER,
                consultation_charge REAL NOT NULL DEFAULT 0,
                room_charge REAL NOT NULL DEFAULT 0,
                medicine_charge REAL NOT NULL DEFAULT 0,
                lab_charge REAL NOT NULL DEFAULT 0,
                other_charge REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL,
                payment_status TEXT NOT NULL,
                bill_date TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
                FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id)
            )
        """)
        conn.commit()


def read_text(prompt, allow_blank=False):
    while True:
        value = input(prompt).strip()
        if value or allow_blank:
            return value
        print("This field cannot be empty.")


def read_int(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Enter a number greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a whole number.")


def read_amount(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Amount cannot be negative.")
                continue
            return round(value, 2)
        except ValueError:
            print("Please enter a valid amount.")


def money(amount):
    return f"Rs. {amount:,.2f}"


def register_patient():
    print("\n--- Patient Registration ---")
    name = read_text("Patient name: ")
    age = read_int("Age: ", 0)
    gender = read_text("Gender: ")
    phone = read_text("Phone number (optional): ", allow_blank=True)
    address = read_text("Address (optional): ", allow_blank=True)

    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Patient (name, age, gender, phone, address) VALUES (?, ?, ?, ?, ?)",
            (name, age, gender, phone, address)
        )
        patient_id = cur.lastrowid
        conn.commit()

    print(f"\nPatient registered successfully. Patient ID: {patient_id}")


def list_patients():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT patient_id, name, age, gender, phone FROM Patient ORDER BY patient_id"
        ).fetchall()

    if not rows:
        print("\nNo patients registered yet.")
        return

    print("\n--- Patient List ---")
    print(f"{'ID':<6}{'Name':<25}{'Age':<6}{'Gender':<12}{'Phone'}")
    print("-" * 65)
    for row in rows:
        print(f"{row[0]:<6}{row[1]:<25}{row[2]:<6}{row[3]:<12}{row[4] or '-'}")


def add_doctor():
    print("\n--- Add Doctor ---")
    name = read_text("Doctor name: ")
    department = read_text("Department / specialization: ")
    fee = read_amount("Consultation fee (Rs.): ")

    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Doctor (doctor_name, department, consultation_fee) VALUES (?, ?, ?)",
            (name, department, fee)
        )
        doctor_id = cur.lastrowid
        conn.commit()

    print(f"Doctor added successfully. Doctor ID: {doctor_id}")


def list_doctors():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT doctor_id, doctor_name, department, consultation_fee FROM Doctor ORDER BY doctor_id"
        ).fetchall()

    if not rows:
        print("\nNo doctors added yet.")
        return

    print("\n--- Doctor List ---")
    print(f"{'ID':<6}{'Doctor Name':<25}{'Department':<25}{'Fee'}")
    print("-" * 75)
    for row in rows:
        print(f"{row[0]:<6}{row[1]:<25}{row[2]:<25}{money(row[3])}")


def get_patient(patient_id):
    with connect_db() as conn:
        return conn.execute(
            "SELECT patient_id, name, age, gender, phone, address FROM Patient WHERE patient_id = ?",
            (patient_id,)
        ).fetchone()


def get_doctor(doctor_id):
    with connect_db() as conn:
        return conn.execute(
            "SELECT doctor_id, doctor_name, department, consultation_fee FROM Doctor WHERE doctor_id = ?",
            (doctor_id,)
        ).fetchone()


def create_bill():
    print("\n--- Generate Hospital Bill ---")
    list_patients()
    patient_id = read_int("\nEnter Patient ID: ", 1)
    patient = get_patient(patient_id)

    if not patient:
        print("Patient ID not found. Register the patient first.")
        return

    list_doctors()
    doctor_id = read_int("\nEnter Doctor ID (enter 0 if not applicable): ", 0)
    doctor = get_doctor(doctor_id) if doctor_id else None
    if doctor_id and not doctor:
        print("Doctor ID not found.")
        return

    consultation = doctor[3] if doctor else read_amount("Consultation fee (Rs.): ")
    if doctor:
        print(f"Consultation fee for {doctor[1]}: {money(consultation)}")

    room_days = read_int("Number of room/bed days: ", 0)
    daily_room_rate = read_amount("Daily room/bed charge (Rs.): ")
    room_charge = round(room_days * daily_room_rate, 2)

    medicine_charge = 0.0
    print("\nEnter medicine items. Enter 0 for quantity when finished.")
    while True:
        quantity = read_int("Medicine quantity: ", 0)
        if quantity == 0:
            break
        medicine_name = read_text("Medicine name: ")
        unit_price = read_amount("Price per unit (Rs.): ")
        item_total = round(quantity * unit_price, 2)
        medicine_charge += item_total
        print(f"{medicine_name} subtotal: {money(item_total)}")
    medicine_charge = round(medicine_charge, 2)

    lab_charge = 0.0
    print("\nEnter laboratory tests. Enter 0 for test charge when finished.")
    while True:
        test_name = read_text("Test name (or press Enter to finish): ", allow_blank=True)
        if not test_name:
            break
        test_charge = read_amount(f"Charge for {test_name} (Rs.): ")
        lab_charge += test_charge
    lab_charge = round(lab_charge, 2)

    other_charge = read_amount("Other charges (Rs.): ")
    total = round(consultation + room_charge + medicine_charge + lab_charge + other_charge, 2)

    print("\nPayment status:")
    print("1. Paid")
    print("2. Pending")
    status_choice = read_text("Choose 1 or 2: ")
    while status_choice not in ("1", "2"):
        status_choice = read_text("Please choose 1 (Paid) or 2 (Pending): ")
    payment_status = "Paid" if status_choice == "1" else "Pending"
    bill_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Billing (
                patient_id, doctor_id, consultation_charge, room_charge,
                medicine_charge, lab_charge, other_charge, total,
                payment_status, bill_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            patient_id, doctor_id or None, consultation, room_charge,
            medicine_charge, lab_charge, other_charge, total,
            payment_status, bill_date
        ))
        bill_id = cur.lastrowid
        conn.commit()

    print_bill(
        bill_id, patient, doctor, consultation, room_charge,
        medicine_charge, lab_charge, other_charge, total,
        payment_status, bill_date
    )


def print_bill(bill_id, patient, doctor, consultation, room, medicine, lab,
               other, total, status, bill_date):
    print("\n" + "=" * 48)
    print("             HOSPITAL BILL")
    print("=" * 48)
    print(f"Bill ID       : {bill_id}")
    print(f"Bill Date     : {bill_date}")
    print(f"Patient ID    : {patient[0]}")
    print(f"Patient Name  : {patient[1]}")
    print(f"Age / Gender  : {patient[2]} / {patient[3]}")
    print(f"Phone         : {patient[4] or '-'}")
    if doctor:
        print(f"Doctor        : {doctor[1]} ({doctor[2]})")
    print("-" * 48)
    print(f"{'Consultation':<28}{money(consultation):>20}")
    print(f"{'Room / Bed':<28}{money(room):>20}")
    print(f"{'Medicines':<28}{money(medicine):>20}")
    print(f"{'Laboratory tests':<28}{money(lab):>20}")
    print(f"{'Other charges':<28}{money(other):>20}")
    print("-" * 48)
    print(f"{'TOTAL BILL':<28}{money(total):>20}")
    print(f"Payment Status: {status}")
    print("=" * 48)


def view_bill():
    bill_id = read_int("\nEnter Bill ID: ", 1)
    with connect_db() as conn:
        row = conn.execute("""
            SELECT b.bill_id, b.bill_date, b.consultation_charge, b.room_charge,
                   b.medicine_charge, b.lab_charge, b.other_charge, b.total,
                   b.payment_status,
                   p.patient_id, p.name, p.age, p.gender, p.phone, p.address,
                   d.doctor_id, d.doctor_name, d.department, d.consultation_fee
            FROM Billing b
            JOIN Patient p ON b.patient_id = p.patient_id
            LEFT JOIN Doctor d ON b.doctor_id = d.doctor_id
            WHERE b.bill_id = ?
        """, (bill_id,)).fetchone()

    if not row:
        print("Bill not found.")
        return

    patient = (row[9], row[10], row[11], row[12], row[13], row[14])
    doctor = (row[15], row[16], row[17], row[18]) if row[15] is not None else None
    print_bill(row[0], patient, doctor, row[2], row[3], row[4], row[5],
               row[6], row[7], row[8], row[1])


def search_bills():
    print("\n--- Search Bills ---")
    print("1. Search by Patient ID")
    print("2. Show all bills")
    choice = read_text("Choose an option: ")

    with connect_db() as conn:
        if choice == "1":
            patient_id = read_int("Enter Patient ID: ", 1)
            rows = conn.execute("""
                SELECT b.bill_id, p.name, b.total, b.payment_status, b.bill_date
                FROM Billing b JOIN Patient p ON b.patient_id = p.patient_id
                WHERE b.patient_id = ? ORDER BY b.bill_id DESC
            """, (patient_id,)).fetchall()
        elif choice == "2":
            rows = conn.execute("""
                SELECT b.bill_id, p.name, b.total, b.payment_status, b.bill_date
                FROM Billing b JOIN Patient p ON b.patient_id = p.patient_id
                ORDER BY b.bill_id DESC
            """).fetchall()
        else:
            print("Invalid option.")
            return

    if not rows:
        print("No billing records found.")
        return

    print(f"\n{'Bill ID':<10}{'Patient':<24}{'Total':<16}{'Status':<12}{'Bill Date'}")
    print("-" * 80)
    for row in rows:
        print(f"{row[0]:<10}{row[1]:<24}{money(row[2]):<16}{row[3]:<12}{row[4]}")


def main():
    create_tables()
    while True:
        print("\n========== HOSPITAL BILLING SYSTEM ==========")
        print("1. Register patient")
        print("2. View patients")
        print("3. Add doctor")
        print("4. View doctors")
        print("5. Generate bill")
        print("6. View a bill by Bill ID")
        print("7. Search billing records")
        print("8. Exit")
        choice = read_text("Enter your choice (1-8): ")

        if choice == "1":
            register_patient()
        elif choice == "2":
            list_patients()
        elif choice == "3":
            add_doctor()
        elif choice == "4":
            list_doctors()
        elif choice == "5":
            create_bill()
        elif choice == "6":
            view_bill()
        elif choice == "7":
            search_bills()
        elif choice == "8":
            print("Thank you for using the Hospital Billing System.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
