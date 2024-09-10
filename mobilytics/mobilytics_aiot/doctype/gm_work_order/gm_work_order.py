# Copyright (c) 2024, pibiCo and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime
from email.utils import parsedate_to_datetime
from frappe import get_doc, _, msgprint, throw, enqueue

class GMWorkOrder(Document):

  def validate(self):
    self.calculate_duration()

  def calculate_duration(self):
    if self.start_intervention and self.end_intervention:
      start = get_datetime(self.start_intervention)
      end = get_datetime(self.end_intervention)
      duration = (end - start).total_seconds() / 3600  # Convert to hours
      self.duration = round(duration, 2)
    else:
      self.duration = 0

  """
  def after_insert(self):
    self.send_responsible_email()
  """

  def on_update(self):
    # Check if the responsible field has changed
    if self.has_value_changed('responsible'):
      self.send_responsible_email()

  def send_responsible_email(self):
    if self.responsible:
      # Fetch the employee linked to GM Worker
      employee = frappe.db.get_value('GM Worker', self.responsible, 'employee')
      if employee:
        # Fetch the user_id from Employee
        user_id = frappe.db.get_value('Employee', employee, 'user_id')
        if user_id:
          recipient = frappe.db.get_value('User', user_id, 'email')
          if recipient:
            # Compose and send the email
            subject = f"Nueva Orden de Trabajo {self.name} asignada"
            message = f"""
              <p>Estimado {self.responsible},</p>
              <p>Se te ha asignado la Orden de Trabajo <strong>{self.name}</strong>.</p>
              <p>Por favor, revisa los detalles del trabajo:</p>
              <ul>
                <li><strong>Descripción del trabajo:</strong> {self.work_description or 'No disponible'}</li>
                <li><strong>Fecha de asignación:</strong> {self.start_intervention}</li>
                <li><strong>Obra:</strong> {self.project_name}</li>
                <li><strong>Lugar:</strong> {self.address}</li>
              </ul>
              <p>Accede al sistema para más detalles y seguimiento.</p>
              <a href='/app/mobilytics-aiot?docname={self.name}'>{self.name}</a>
              <p>Saludos,</p>
              <p>Equipo Mobilytics i-lanza</p>
            """

            # Prepare arguments for create_communication
            communication_args = {
              'subject': subject,
              'from': frappe.session.user,
              'to': recipient,
              'cc': '',  # Add CC if needed
              'bcc': '',  # Add BCC if needed
              'date': frappe.utils.now_datetime().strftime('%Y-%m-%d %H:%M:%S'),
              'body': message,
              'contact_doctype': self.doctype,
              'contact': self.name,
              'contact_owner': self.owner
            }

            # Call create_communication and send the email
            create_communication(frappe.as_json(communication_args))

@frappe.whitelist()
def create_communication(args):
  args = frappe.parse_json(args)

  # Create the communication document
  communication = frappe.get_doc({
    'doctype': 'Communication',
    'subject': args.get('subject'),
    'sender': args.get('from'),
    'recipients': args.get('to'),
    'cc': args.get('cc'),
    'bcc': args.get('bcc'),
    'communication_date': args.get('date'),
    'content': args.get('body'),
    'communication_medium': 'Email',
    'reference_doctype': args.get('contact_doctype'),
    'reference_name': args.get('contact'),
    'reference_owner': args.get('contact_owner'),
    'communication_type': 'Communication',
    'status': 'Linked',
    'sent_or_received': 'Sent'
  })

  # Insert the communication document
  communication.insert(ignore_permissions=True)

  # Enqueue the email to be sent
  frappe.sendmail(
    recipients=args.get('to'),
    cc=args.get('cc'),
    bcc=args.get('bcc'),
    subject=args.get('subject'),
    message=args.get('body'),
    reference_doctype=args.get('contact_doctype'),
    reference_name=args.get('contact'),
    attachments=None,  # Add any attachments if needed
    delayed=True  # This will enqueue the email
  )

  return communication.as_dict()