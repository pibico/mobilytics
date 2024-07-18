# Copyright (c) 2024, pibiCo and contributors
# For license information, please see license.txt

from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime, time_diff_in_hours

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

  def on_update(self):
    pass