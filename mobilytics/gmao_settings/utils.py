# -*- coding: latin-1 -*-
from __future__ import unicode_literals

import frappe
from frappe import _
import json

@frappe.whitelist()
def is_not_administrator():
  # Check if the user does not have either 'Administrator' or 'System Manager' roles
  user_roles = frappe.get_roles(frappe.session.user)
  if 'Administrator' not in user_roles and 'System Manager' not in user_roles:
    return True
  else:
    return False

@frappe.whitelist()
def crud_work_order(operation, parent, child_table, child_data):
  child_data = json.loads(child_data)
  # Fetch the parent doc
  doc = frappe.get_doc("GM Work Order", parent)
  if not doc:
    return {"error": "Work Order not found"}

  if operation == "create":
    new_child = doc.append(child_table, child_data)
    doc.save()
    return {"response": "Child added successfully", "child_name": new_child.name}

  elif operation == "read":
    # Assuming child tables have unique names
    child = next((item for item in doc.get(child_table) if item.name == child_data.get("name")), None)
    if child:
      return child.as_dict()

  elif operation == "update":
    for item in doc.get(child_table):
      if item.name == child_data.get("name"):
        for field, value in child_data.items():
          setattr(item, field, value)
        doc.save()
        return {"response": "Child updated successfully"}

  elif operation == "delete":
    doc.set(child_table, [item for item in doc.get(child_table) if item.name != child_data.get("name")])
    doc.save()
    return {"response": "Child deleted successfully"}

  else:
    return {"error": "Invalid operation"}

@frappe.whitelist()
def get_first_related_project(address):
  if not address:
    return None
  
  # Query to get the first parent Project name from GM Location Item child table
  project_name = frappe.db.sql("""
    SELECT parent
    FROM `tabGM Location Item`
    WHERE address=%s
    AND parenttype='Project'
    LIMIT 1
  """, address, as_dict=True)
  
  return project_name[0]['parent'] if project_name else None