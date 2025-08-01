import pyodbc
from tabulate import tabulate
class DoctorOfficeSystem:
    def __init__(self):
        self.conn = pyodbc.connect(
            'Driver={ODBC Driver 17 for SQL Server};'
            'Server=localhost;'
            'Database=DoctorOfficeDB;'
            'Trusted_Connection=yes;'
        )
        self.cursor = self.conn.cursor()
         # ---- 1. مدیریت بیماران (Patient) ----
    def add_patient(self):
        print("\n[ ثبت بیمار جدید ]")
        data = {
            'FirstName': input("نام: "),
            'LastName': input("نام خانوادگی: "),
            'BirthDate': input("تاریخ تولد (YYYY-MM-DD): "),
            'Gender': input("جنسیت (M/F): ").upper(),
            'Phone': input("تلفن: "),
            'InsuranceInfo': input("شرکت بیمه: "),
            'Age': input("سن: "),
            'NationalCode': input("کد ملی: ")
        } 

        self.cursor.execute("""
        INSERT INTO TPatient 
        (FirstName, LastName, BirthDate, Gender, Phone,InsuranceInfo,Age,NationalCode) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data['FirstName'], data['LastName'],
            data['BirthDate'], data['Gender'], data['Phone'], data['InsuranceInfo'],
            data['Age'], data['NationalCode']
        ))
        self.conn.commit()
        print("✅ بیمار با موفقیت ثبت شد!")


     # ---- 2. مدیریت ویزیت‌ها (Visit) ----
    def add_visit(self):
        print("\n[ ثبت ویزیت جدید ]")
        national_id = input("کد ملی بیمار: ")
        
        self.cursor.execute("SELECT PatientID FROM TPatient WHERE NationalCode=?", national_id)
        patient_id = self.cursor.fetchone()
        
        if not patient_id:
            print("❌ بیمار یافت نشد!")
            return
            
        visit_data = {
            'VisitDate': input("تاریخ ویزیت: "),
            'DoctorNotes': input("شرح ویزیت: "),
            'NextVisitDate': input("تاریخ ویزیت بعدی (YYYY/MM/DD): ")
        }
        
        self.cursor.execute("""
        INSERT INTO TVisit 
        (PatientID, VisitDate, DoctorNotes, NextVisitDate) 
        VALUES (?, ?, ?, ?)
        """, (patient_id[0],visit_data['VisitDate'], visit_data['DoctorNotes'], visit_data['NextVisitDate']))
        self.conn.commit()
        print("✅ ویزیت ثبت شد!")
        return patient_id[0]
    

    # ---- 3. مدیریت داروها (Medicine) ----
    def add_medicine(self):
        print("\n[ تعریف داروی جدید ]")
        data = {
            'Name': input("نام دارو: "),
            'Description': input("توضیحات: "),
            'DefaultDosage': input("دوز پیش‌فرض: ")
        }
        
        self.cursor.execute("""
        INSERT INTO TMedicine 
        (Name, Description, DefaultDosage) 
        VALUES (?, ?, ?)
        """, (data['Name'], data['Description'], data['DefaultDosage']))
        self.conn.commit()
        print("✅ دارو با موفقیت ثبت شد!")


     # ---- 4. تجویز دارو (Prescription) ----
    def prescribe_medicine(self):
        print("\n[ تجویز دارو ]")
        visit_id = input("ID ویزیت: ")
        
        self.cursor.execute("SELECT MedicineID, Name FROM TMedicine")
        medicines = self.cursor.fetchall()
        print("\nلیست داروهای موجود:")
        print(tabulate(medicines, headers=['ID', 'نام دارو'], tablefmt='grid'))
        
        prescription_data = {
            'MedicineID': input("ID دارو: "),
            'Dosage': input("دوز مصرف (مثلاً 500mg): "),
            'Duration': input("مدت مصرف (مثلاً 7 روز): "),
            'Instructions': input("دستور مصرف: ")
        }
        
        self.cursor.execute("""
        INSERT INTO TPrescription 
        (VisitID, MedicineID, Dosage, Duration, Instructions) 
        VALUES (?, ?, ?, ?, ?)
        """, (
            visit_id, prescription_data['MedicineID'],
            prescription_data['Dosage'], prescription_data['Duration'],
            prescription_data['Instructions']
        ))
        self.conn.commit()
        print("✅ دارو تجویز شد!")
   
    
    # ---- 5. مدیریت آزمایشات (LabTest) ----
    def add_lab_test(self):
        print("\n[ تعریف آزمایش جدید ]")
        data = {
            'TestName': input("نام آزمایش: "),
            'Description': input("توضیح (اختیاری): ") or None
            
        }
        
        self.cursor.execute("""
        INSERT INTO TLabTest 
        (TestName,Description) 
        VALUES (?, ?)
        """, (data['TestName'], data['Description'] ))
        self.conn.commit()
        print("✅ آزمایش با موفقیت ثبت شد!")

          
     # ---- 6. درخواست آزمایش (LabRequest) ----
    def request_lab_test(self):
        print("\n[ درخواست آزمایش ]")
        visit_id = input("ID ویزیت: ")
        data= {
            'RequestDate': input("تاریخ درخواست (YYYY/MM/DD): "),
            'Notes': input("شرح آزمایش: ")
            
        }
        
       
        
        self.cursor.execute("SELECT LabTestID, TestName FROM TLabTest")
        tests = self.cursor.fetchall()
        print("\nلیست آزمایش‌های موجود:")
        print(tabulate(tests, headers=['ID', 'نام آزمایش'], tablefmt='grid'))
        
        test_id = input("ID آزمایش: ")
        
        self.cursor.execute("""
        INSERT INTO TLabRequest 
        (VisitID, LabTestID, RequestDate, Notes) 
        VALUES (?, ?, ?,?)
        """, (visit_id, test_id, data['RequestDate'], data['Notes']))
        self.conn.commit()
        print("✅ آزمایش درخواست شد!")
        return self.cursor.execute("SELECT SCOPE_IDENTITY()").fetchone()[0]
      

    # ---- 7. نتایج آزمایش (TestResult) ----
    def add_lab_result(self):
        print("\n[ ثبت نتیجه آزمایش ]")
        request_id = input("ID درخواست آزمایش: ")
        
        result_data = {
            'ResultValue': input("نتیجه آزمایش: "),
            'ResultDate':input("تاریخ آزمایش (YYYY/MM/DD):") ,
            'Comments': input("توضیحات (اختیاری): ") or None
        }
        
        self.cursor.execute("""
        INSERT INTO TLabTestResult 
        (LabRequestID, ResultValue, ResultDate, Comments) 
        VALUES (?, ?,?, ?)
        """, (request_id, result_data['ResultValue'], result_data['ResultDate'], result_data['Comments']))
        self.conn.commit()
        print("✅ نتیجه آزمایش ثبت شد!") 


     # ---- 8. مدیریت اقدامات پاراکلینیکی (ParaclinicalType) ----
    def add_paraclinical_type(self):
        print("\n[ تعریف اقدام پاراکلینیکی جدید ]")
        data = {
            'TypeName': input("نام اقدام (مثلاً MRI): "),
            'Description': input("توضیحات: ")
        }
        
        self.cursor.execute("""
        INSERT INTO TParaclinicType 
        (TypeName, Description) 
        VALUES (?, ?)
        """, (data['TypeName'], data['Description']))
        self.conn.commit()
        print("✅ اقدام پاراکلینیکی ثبت شد!")       


    # ---- 9. درخواست اقدام پاراکلینیکی (ParaclinicalRequest) ----
    def request_paraclinical(self):
        print("\n[ درخواست اقدام پاراکلینیکی ]")
        visit_id = input("ID ویزیت: ")
        data= {
            'RequestDate': input("تاریخ درخواست (YYYY/MM/DD): "),
            'Notes': input("شرح عکسبرداری: ")
            
        }
        self.cursor.execute("SELECT ParaTypeID, TypeName FROM TParaclinicType")
        types = self.cursor.fetchall()
        print("\nلیست اقدامات موجود:")
        print(tabulate(types, headers=['ID', 'نوع اقدام'], tablefmt='grid'))
        
        type_id = input("ID نوع اقدام: ")
        
        self.cursor.execute("""
        INSERT INTO TParaclinicRequest 
        (VisitID, ParaTypeID, RequestDate, Notes) 
        VALUES (?, ?,?,?)
        """, (visit_id, type_id,data['RequestDate'],data['Notes']))
        self.conn.commit()
        print("✅ اقدام درخواست شد!")
        return self.cursor.execute("SELECT SCOPE_IDENTITY()").fetchone()[0]
    

     # ---- 10. نتایج اقدامات پاراکلینیکی (ParaclinicalResult) ----
    def add_paraclinical_result(self):
        print("\n[ ثبت نتیجه اقدام پاراکلینیکی ]")
        request_id = input("ID درخواست اقدام: ")
        
        result_data = {
            'PerformingCenter': input("مرکز عکسبرداری: "),
            'ResultDate': input("تاریخ جواب (YYYY/MM/DD): "),
            'Findings': input("یافته‌ها: "),
            'Attachment': input("مسیر فایل پیوست (اختیاری): ") or None
        }
        
        self.cursor.execute("""
        INSERT INTO TParaclinicResult 
        (ParaRequestID,PerformingCenter,ResultDate,Findings, AttachmentPath) 
        VALUES (?,?,?,?,?)
        """, (request_id, result_data['PerformingCenter'], result_data['ResultDate'],result_data['Findings'],result_data['Attachment']))
        self.conn.commit()
        print("✅ نتیجه اقدام ثبت شد!")


    # ---- گزارش‌گیری ----
    def generate_reports(self):
        print("\n[ گزارش‌های مدیریتی ]")
        print("1. لیست بیماران")
        print("2. داروهای موجود")
        print("3. آزمایشات تعریف شده")
        print("4. اقدامات پاراکلینیکی تعریف شده")
        choice = input("گزینه مورد نظر: ")
        
        if choice == '1':
            self.cursor.execute("SELECT * FROM TPatient")
            print(tabulate(self.cursor.fetchall(), headers=['ID', 'FirstName', 'LastName', 'BirthDate', 'Gender', 'Phone', 'Insurance','NationalCode '], tablefmt='grid'))
            
        elif choice == '2':
            self.cursor.execute("SELECT * FROM TMedicine")
            print(tabulate(self.cursor.fetchall(), headers=['ID', 'Name', 'Description', 'DefaultDosage'], tablefmt='grid'))
            
        elif choice == '3':
            self.cursor.execute("SELECT * FROM TLabTest")
            print(tabulate(self.cursor.fetchall(), headers=['ID', 'TestName', 'Description'], tablefmt='grid'))
            
        elif choice == '4':
            self.cursor.execute("SELECT * FROM TParaclinicType")
            print(tabulate(self.cursor.fetchall(), headers=['ID', 'TypeName', 'Description'], tablefmt='grid'))

    def __del__(self):
        self.conn.close()



    # ---- منوی اصلی ----
def main():
    system = DoctorOfficeSystem()
    
    while True:
        print("\n--- سیستم جامع مدیریت مطب پزشک ---")
        print("1. مدیریت بیماران")
        print("2. مدیریت ویزیت‌ها")
        print("3. مدیریت داروها")
        print("4. تجویز دارو")
        print("5. مدیریت آزمایشات")
        print("6. درخواست/نتایج آزمایش")
        print("7. مدیریت اقدامات پاراکلینیکی")
        print("8. درخواست/نتایج اقدامات")
        print("9. گزارش‌گیری")
        print("0. خروج")
        
        main_choice = input("لطفاً گزینه را انتخاب کنید: ")
        
        if main_choice == '1':
            system.add_patient()
            
        elif main_choice == '2':
            system.add_visit()
            
        elif main_choice == '3':
            system.add_medicine()
            
        elif main_choice == '4':
            system.prescribe_medicine()
            
        elif main_choice == '5':
            system.add_lab_test()
            
        elif main_choice == '6':
            print("\n1. درخواست آزمایش جدید")
            print("2. ثبت نتیجه آزمایش")
            sub_choice = input("گزینه: ")
            if sub_choice == '1':
                system.request_lab_test()
            elif sub_choice == '2':
                system.add_lab_result()
                
        elif main_choice == '7':
            system.add_paraclinical_type()
            
        elif main_choice == '8':
            print("\n1. درخواست اقدام جدید")
            print("2. ثبت نتیجه اقدام")
            sub_choice = input("گزینه: ")
            if sub_choice == '1':
                system.request_paraclinical()
            elif sub_choice == '2':
                system.add_paraclinical_result()
                
        elif main_choice == '9':
            system.generate_reports()
            
        elif main_choice == '0':
            print("خروج از سیستم...")
            break
            
        else:
            print("⚠️ گزینه نامعتبر!")

if __name__ == "__main__":
    main()    
    

