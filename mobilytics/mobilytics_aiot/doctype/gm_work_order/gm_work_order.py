# Copyright (c) 2024, pibiCo and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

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
  pass