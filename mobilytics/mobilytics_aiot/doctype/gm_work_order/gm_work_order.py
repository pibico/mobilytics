# Copyright (c) 2024, pibiCo and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime, time_diff_in_hours
from frappe.core.doctype.communication.email import make

class GMWorkOrder(Document):
  """
  def before_insert(self):
    if self.responsible:
      worker = {
        'worker': self.responsible,
        'worker_name': frappe.db.get_value('GM Worker', self.responsible, 'resource_name'),
        'activity_type': 'HN'
      }
      self.append('workers_assigned', worker)
  """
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

  def after_insert(self):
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
              <p>Equipo de Gestión de Mantenimiento</p>
            """
            make(subject=subject, content=message, recipients=recipient, communication_medium="Email", send_email=True)

  def on_update(self):
    pass