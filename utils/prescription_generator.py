#!/usr/bin/env python3
"""
Medical Prescription PDF Generation System
Module to create professional medical prescriptions with standard formatting
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import os
import io


class PrescriptionGenerator:
    """PDF medical prescription generator"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()

    def setup_custom_styles(self):
        """Configure custom styles for the prescription"""

        # Style for clinic header
        self.styles.add(ParagraphStyle(
            name='ClinicHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1e40af'),
            alignment=TA_CENTER,
            spaceAfter=6
        ))

        # Style for clinic information
        self.styles.add(ParagraphStyle(
            name='ClinicInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#6b7280'),
            spaceAfter=20
        ))

        # Style for prescription title
        self.styles.add(ParagraphStyle(
            name='PrescriptionTitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1f2937'),
            alignment=TA_CENTER,
            spaceAfter=15,
            spaceBefore=10
        ))

        # Style for patient information
        self.styles.add(ParagraphStyle(
            name='PatientInfo',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#374151'),
            spaceAfter=4
        ))

        # Style for medications
        self.styles.add(ParagraphStyle(
            name='Medication',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=8,
            leftIndent=20
        ))

        # Style for observations
        self.styles.add(ParagraphStyle(
            name='Observations',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#4b5563'),
            spaceAfter=6
        ))

        # Style for signature
        self.styles.add(ParagraphStyle(
            name='Signature',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_RIGHT,
            textColor=colors.HexColor('#1f2937'),
            spaceBefore=30
        ))

    def generate_prescription(self, prescription_data, output_path=None):
        """
        Generate a medical prescription PDF

        Args:
            prescription_data (dict): Prescription data
            output_path (str): Path to save the PDF

        Returns:
            str: Path of the generated file or PDF bytes
        """

        # If not specified, create a file name
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            patient_name = prescription_data.get('patient_name', 'patient').replace(' ', '_')
            output_path = f"prescricoes/receita_{patient_name}_{timestamp}.pdf"

        # Create directory if it does not exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm
        )

        # Build content
        story = []

        # Clinic header
        story.extend(self._build_clinic_header(prescription_data))

        # Prescription title
        story.append(Paragraph("MEDICAL PRESCRIPTION", self.styles['PrescriptionTitle']))
        story.append(Spacer(1, 0.5 * cm))

        # Patient data
        story.extend(self._build_patient_info(prescription_data))

        # Medications
        story.extend(self._build_medications(prescription_data))

        # Observations
        story.extend(self._build_observations(prescription_data))

        # Doctor signature
        story.extend(self._build_signature(prescription_data))

        # Footer
        story.extend(self._build_footer(prescription_data))

        # Generate PDF
        doc.build(story)

        return output_path

    def _build_clinic_header(self, data):
        """Build the clinic header"""
        elements = []

        clinic_info = data.get('clinic', {})

        # Clinic name
        clinic_name = clinic_info.get('name', 'ClinicCare - Clinic Management')
        elements.append(Paragraph(clinic_name, self.styles['ClinicHeader']))

        # Clinic information
        address = clinic_info.get('address', 'Rua das Flores, 123 - Centro - São Paulo/SP')
        phone = clinic_info.get('phone', '(11) 3456-7890')
        email = clinic_info.get('email', 'contato@cliniccare.com.br')

        clinic_details = f"{address}<br/>Tel: {phone} | Email: {email}"
        elements.append(Paragraph(clinic_details, self.styles['ClinicInfo']))

        # Separator line
        line_table = Table([['_' * 80]], colWidths=[18 * cm])
        line_table.setStyle(TableStyle([
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#e5e7eb')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
        ]))
        elements.append(line_table)
        elements.append(Spacer(1, 0.3 * cm))

        return elements

    def _build_patient_info(self, data):
        """Build patient information"""
        elements = []

        patient = data.get('patient', {})

        # Patient data in table
        patient_data = [
            ['Patient:', patient.get('name', 'Patient Name')],
            ['CPF:', patient.get('cpf', '000.000.000-00')],
            ['Birth date:', patient.get('birth_date', '01/01/1990')],
            ['Address:', patient.get('address', 'Patient address')]
        ]

        patient_table = Table(patient_data, colWidths=[3 * cm, 15 * cm])
        patient_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#374151')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1f2937')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))

        elements.append(patient_table)
        elements.append(Spacer(1, 0.5 * cm))

        return elements

    def _build_medications(self, data):
        """Build the list of medications"""
        elements = []

        medications = data.get('medications', [])

        if medications:
            # Section title
            elements.append(Paragraph("PRESCRIBED MEDICATIONS:", self.styles['PatientInfo']))
            elements.append(Spacer(1, 0.2 * cm))

            # Medications list
            for i, med in enumerate(medications, 1):
                med_text = f"{i}. <b>{med.get('name', 'Medication name')}</b>"

                if med.get('dosage'):
                    med_text += f" - {med['dosage']}"

                if med.get('frequency'):
                    med_text += f"<br/>   <i>Dosage:</i> {med['frequency']}"

                if med.get('duration'):
                    med_text += f"<br/>   <i>Duration:</i> {med['duration']}"

                if med.get('instructions'):
                    med_text += f"<br/>   <i>Instructions:</i> {med['instructions']}"

                elements.append(Paragraph(med_text, self.styles['Medication']))

        else:
            # If there are no medications
            elements.append(Paragraph("No medications prescribed.", self.styles['Medication']))

        elements.append(Spacer(1, 0.5 * cm))

        return elements

    def _build_observations(self, data):
        """Build medical observations"""
        elements = []

        observations = data.get('observations', '')

        if observations:
            elements.append(Paragraph("OBSERVATIONS:", self.styles['PatientInfo']))
            elements.append(Paragraph(observations, self.styles['Observations']))
            elements.append(Spacer(1, 0.3 * cm))

        return elements

    def _build_signature(self, data):
        """Build the signature area"""
        elements = []

        doctor = data.get('doctor', {})

        # Prescription date
        prescription_date = data.get('date', datetime.now().strftime('%d/%m/%Y'))
        elements.append(Paragraph(f"São Paulo, {prescription_date}", self.styles['Signature']))

        elements.append(Spacer(1, 1 * cm))

        # Line for signature
        signature_table = Table([['_' * 40]], colWidths=[8 * cm])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ]))

        # Center the table to the right
        signature_wrapper = Table([[signature_table]], colWidths=[18 * cm])
        signature_wrapper.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ]))

        elements.append(signature_wrapper)
        elements.append(Spacer(1, 0.2 * cm))

        # Doctor name and CRM
        doctor_name = doctor.get('name', 'Dr. Doctor Name')
        doctor_crm = doctor.get('crm', 'CRM/SP 123456')
        doctor_specialty = doctor.get('specialty', 'Medical Specialty')

        doctor_info = f"{doctor_name}<br/>{doctor_crm}<br/>{doctor_specialty}"
        doctor_paragraph = Paragraph(doctor_info, self.styles['Signature'])

        elements.append(doctor_paragraph)

        return elements

    def _build_footer(self, data):
        """Build the prescription footer"""
        elements = []

        elements.append(Spacer(1, 1 * cm))

        # Legal notice
        legal_notice = (
            "<i>This prescription is valid throughout the national territory and is valid for 30 days "
            "from the date of issue. Controlled medications follow specific legislation.</i>"
        )

        footer_style = ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#9ca3af'),
            alignment=TA_CENTER,
            spaceBefore=20
        )

        elements.append(Paragraph(legal_notice, footer_style))

        return elements


# Utility function for direct use
def create_prescription_pdf(prescription_data, output_path=None):
    """
    Utility function to create a prescription PDF

    Args:
        prescription_data (dict): Prescription data
        output_path (str): Path to save the PDF

    Returns:
        str: Path of the generated file
    """
    generator = PrescriptionGenerator()
    return generator.generate_prescription(prescription_data, output_path)


# Example usage
if __name__ == "__main__":
    # Sample data
    sample_data = {
        'clinic': {
            'name': 'ClinicCare - Medical Center',
            'address': 'Av. Paulista, 1000 - Bela Vista - São Paulo/SP - ZIP: 01310-100',
            'phone': '(11) 3456-7890',
            'email': 'contato@cliniccare.com.br'
        },
        'patient': {
            'name': 'John Silva Santos',
            'cpf': '123.456.789-00',
            'birth_date': '15/03/1985',
            'address': 'Rua das Flores, 456 - Vila Madalena - São Paulo/SP'
        },
        'doctor': {
            'name': 'Dr. Maria Oliveira',
            'crm': 'CRM/SP 123456',
            'specialty': 'General Practice'
        },
        'medications': [
            {
                'name': 'Paracetamol 500mg',
                'dosage': '1 tablet',
                'frequency': 'Every 6 hours',
                'duration': '7 days',
                'instructions': 'Take with water, preferably after meals'
            },
            {
                'name': 'Ibuprofen 400mg',
                'dosage': '1 tablet',
                'frequency': 'Every 8 hours',
                'duration': '5 days',
                'instructions': 'Take with food to avoid gastric irritation'
            }
        ],
        'observations': 'Return in 7 days for reassessment. If symptoms worsen, seek medical attention immediately.',
        'date': '14/07/2025'
    }

    # Generate sample prescription
    pdf_path = create_prescription_pdf(sample_data)
    print(f"Prescription generated: {pdf_path}")
