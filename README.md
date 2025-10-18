# ClinicCare - Medical Clinic Management System

<div align="center">

![ClinicCare Logo](https://img.shields.io/badge/ClinicCare-Medical%20Clinic%20Management-blue?style=for-the-badge&logo=medical-cross)

**Complete management system for medical clinics developed in Python with Dash and Plotly**

[![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)](https://python.org)
[![Dash](https://img.shields.io/badge/Dash-3.0+-green?style=flat-square&logo=plotly)](https://dash.plotly.com)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=flat-square)](README.md)

</div>

---

## Overview

**ClinicCare** is a complete and modern solution for medical clinic management, developed with a focus on **user experience**, **performance**, and **scalability**. The system offers a responsive and intuitive web interface with interactive dashboards and advanced analytics.

### **Key Features**

- **Advanced Dashboards**: Heatmaps, timelines, and real-time analytics
- **Modern Interface**: Modern design with light/dark theme
- **100% Responsive**: Works on desktop, tablet, and mobile
- **Secure Data**: Robust data handling and error prevention
- **Easy Installation**: Setup in less than 5 minutes
- **Clean Code**: Modular and well-documented architecture

---

## Main Features

### **Executive Dashboard**
- **Real-time KPIs**: Appointments, revenue, attendance rate
- **Scheduling Heatmap**: Density visualization by day/hour
- **Appointment Timeline**: Historical evolution of the last 30 days
- **Peak Hours Analysis**: Identification of busiest periods

### **Smart Scheduling**
- **Interactive Calendar**: Intuitive interface for scheduling
- **Status Management**: Scheduled, confirmed, completed, canceled
- **Advanced Filters**: By doctor, specialty, period
- **Automatic Notifications**: Reminders and confirmations

### **Patient Management (Full CRUD)**
- **Complete Registration**: Personal data, contact, medical history
- **CPF Validation**: Complete Brazilian algorithm
- **Smart Search**: By name, CPF, phone, or email
- **Status Control**: Active/inactive patients
- **Referential Integrity**: Protection against improper deletion

### **Doctor Management (Full CRUD)**
- **Professional Registration**: CRM, specialty, consultation fees
- **CRM Validation**: Brazilian standard format (CRM/UF 123456)
- **Specialty Management**: Predefined list + custom options
- **Schedules and Insurance**: Service control and accepted plans
- **Referential Integrity**: Protection against deletion if there are appointments

### **Electronic Medical Records**
- **Complete History**: Consultations, diagnoses, prescriptions
- **Smart Search**: Quick location by name, CPF, or phone
- **Medical Attachments**: Upload exams and documents
- **Patient Evolution**: Timeline of appointments

### **Financial Management**
- **Cash Flow Control**: Income, expenses, and balance
- **Insurance Billing**: Health plan management
- **Financial Reports**: Profitability analysis
- **Accounts Receivable/Payable**: Due date control

### **Patient Communication**
- **Messaging System**: Automated SMS and email
- **Appointment Reminders**: Customizable notifications
- **Health Campaigns**: Mass communication
- **Communication History**: Complete record

### **Reports and Analytics**
- **Customizable Dashboards**: User-specific metrics
- **Data Export**: PDF, Excel, CSV
- **Predictive Analytics**: Trends and projections
- **Benchmarking**: Performance comparison
- Billing

### Communication
- Reminder sending
- Patient messages
- System notifications

### Reports and Analysis
- Real-time KPIs
- Interactive charts
- Strategic insights
- Data export

---

## **Complete CRUD System**

### **Patient Management** (`/pacientes`)
- ✅ **Complete CRUD**: Create, Read, Update, Delete
- ✅ **CPF Validation**: Complete Brazilian algorithm with check digits
- ✅ **Required Fields**: Name, CPF, birth date, gender, phone
- ✅ **Advanced Search**: By name, CPF, phone, or email
- ✅ **Smart Filters**: Active/inactive status
- ✅ **Referential Integrity**: Protection against deletion if there are appointments/medical records
- ✅ **Responsive Interface**: Adaptive modals, tables, and forms

### **Doctor Management** (`/medicos`)
- ✅ **Complete CRUD**: Create, Read, Update, Delete
- ✅ **CRM Validation**: Brazilian standard format (CRM/UF 123456)
- ✅ **Required Fields**: Name, CRM, specialty, phone
- ✅ **Specialties**: Predefined list + custom option
- ✅ **Professional Data**: Consultation fee, duration, schedules, insurance plans
- ✅ **Referential Integrity**: **Doctor cannot be deleted if they have linked appointments**
- ✅ **Responsive Interface**: Adaptive modals, tables, and forms

### **Validations and Security**
- ✅ **CPF Validation**: Complete Brazilian algorithm
- ✅ **CRM Validation**: Standard format with State (UF)
- ✅ **Uniqueness**: Unique CPF and CRM in the system
- ✅ **Required Fields**: Real-time verification
- ✅ **Email Validation**: Regex for correct format
- ✅ **Referential Integrity**: Automatic link verification
- ✅ **Friendly Messages**: Clear warnings about restrictions

### **CRUD Interface**
- ✅ **Responsive Tables**: With filters, search, and sorting
- ✅ **Smart Modals**: For registration and editing
- ✅ **Delete Confirmation**: With integrity verification
- ✅ **Toast Notifications**: Visual feedback for actions
- ✅ **Status Badges**: Colored visual indicators
- ✅ **Validated Forms**: Real-time validation

---

## Technologies

- **Dash**: Interactive web framework
- **Plotly**: Visualizations and charts
- **SQLite**: Database
- **Bootstrap**: Responsive interface
- **Pandas**: Data manipulation

## Installation

1. Clone the repository:
```bash
git clone https://github.com/nathadriele/cliniccare-medical-clinic-management-system
cd clinic_care_system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Access in browser:
```
URL: http://localhost:8050
```

**Available CRUD features:**
- **Patients**: http://localhost:8050/pacientes
- **Doctors**: http://localhost:8050/medicos
- **Complete system** with validations and referential integrity

### **Docker Installation** (Optional)
```bash
# Build image
docker build -t cliniccare .

# Run container
docker run -p 8050:8050 cliniccare
```

---

## Screenshots

### **Main Dashboard**
*Dashboard with real-time KPIs, appointment heatmap, and service timeline*

![Dashboard](docs/screenshots/dashboard.png)

![Dashboard](docs/screenshots/dashboard_2.png)

![Dashboard](docs/screenshots/dashboard_3.png)

### **Scheduling System**
*Intuitive interface for appointment scheduling and management*

![Scheduling](docs/screenshots/agendamento.png)

### **New Appointment**
*Intuitive interface for new appointment*

![Scheduling](docs/screenshots/nova_consulta.png)

### **Patient Management (CRUD)**
*Complete system for patient registration, editing, and deletion with validations*

![Patients](docs/screenshots/pacientes.png)

### **Patient Data Editing (CRUD)**
*Patient editing with validations*

![Patients](docs/screenshots/pacientes_edicao.png)

### **Patient Filter (CRUD)**
*Patient filter with validations*

![Patients](docs/screenshots/filtro_paciente.png)

### **Patient Data Editing (CRUD)**
*New patient registration*

![Patients](docs/screenshots/novo_paciente.png)

### **Doctor Management (CRUD)**
*Complete system for doctor registration, editing, and deletion with validations*

![Doctors](docs/screenshots/medicos.png)

### **Electronic Medical Records**
*Complete medical history and advanced patient search*

![Medical Records](docs/screenshots/prontuarios.png)

### **Electronic Medical Records**
*Medical prescriptions*

![Medical Records](docs/screenshots/prescricoes.png)

### **Financial Management**
*Cash flow control and financial analysis*

![Financial](docs/screenshots/financeiro.png)

### **New Income**
*New income for financial analysis*

![Financial](docs/screenshots/nova_receita.png)

### **New Expense**
*New expense for financial analysis*

![Financial](docs/screenshots/nova_despesa.png)

### **New Expense**
*New expense for financial analysis*

![Financial](docs/screenshots/nova_despesa.png)

### **Patient Insurance Plans**
*Accepted insurance plans*

![Financial](docs/screenshots/convenio_1.png)

### **Insurance Plans**
*Accepted insurance plans*

![Financial](docs/screenshots/convenio_2.png)

## Project Structure

```
clinic_care_system/
├── app.py                    # Main application
├── assets/                   # CSS and static resources
├── components/               # Reusable components
├── pages/                    # System pages
├── data/                     # Database
├── utils/                    # Utilities and helpers
└── requirements.txt          # Dependencies
```

## Interface

- Modern and responsive design
- Intuitive navigation
- Soft colors and appropriate contrasts

## Security

- User authentication
- Access control
- Automatic backup
- Audit logs

## Main KPIs

- Total scheduled appointments
- Attendance rate
- Monthly revenue
- Active patients
- Patient satisfaction

## Contribution

1. Fork the project
2. Create a branch for your feature
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## Advanced Configuration

### **Environment Variables**
```bash
# .env
DEBUG=True
HOST=127.0.0.1
PORT=8050
DATABASE_URL=sqlite:///data/clinic.db
```

### **Theme Customization**
```css
/* assets/custom.css */
:root {
    --primary-color: #1e40af;
    --secondary-color: #059669;
    /* Customize your colors */
}
```

---

## Roadmap

### **Version 2.0** (Implemented)
- [x] **Patient CRUD**: Complete patient management system
- [x] **Doctor CRUD**: Complete doctor management system
- [x] **Advanced Validations**: CPF, CRM, and referential integrity
- [x] **Digital Prescription**: PDF prescription generation
- [x] **Backup System**: Automatic and manual backup
- [x] **Insurance Management**: Health plan control

### **Version 2.1** (In Development)
- [ ] **Telemedicine**: Video call integration
- [ ] **REST API**: External system integration
- [ ] **Mobile App**: Patient application

### **Version 2.1** (Planned)
- [ ] **Medical AI**: Diagnostic suggestions
- [ ] **Blockchain**: Medical data security
- [ ] **Multi-language**: International support
- [ ] **Cloud Deploy**: Automatic cloud deployment

---

<div align="center">

**Developed for the medical community - Nathalia Adriele**

[![GitHub stars](https://img.shields.io/github/stars/nathadriele/clinic-care-system?style=social)](https://github.com/nathadriele/clinic-care-system/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/nathadriele/clinic-care-system?style=social)](https://github.com/nathadriele/clinic-care-system/network)

**ClinicCare** - Transforming clinical management with modern technology

</div>
