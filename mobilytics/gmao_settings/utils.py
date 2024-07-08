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

@frappe.whitelist()
def get_addresses_from_project(project):
  if not project:
    return []
  
  # Query to get the addresses in the parent Project name from GM Location Item child table
  addresses = frappe.db.sql("""
    SELECT 
      address
    FROM 
      `tabGM Location Item`
    WHERE 
      parent=%s
      AND parenttype='Project'
  """, project, as_dict=False)
  
  # Flatten the list of tuples
  addresses = [addr[0] for addr in addresses]
  
  return addresses

@frappe.whitelist()
def get_new_id_asset(preffix):
  if not preffix:
    frappe.throw("Preffix is required")

  # Fetch all assets with the same prefix
  existing_assets = frappe.get_all('GM Asset', filters={'preffix': preffix}, fields=['id_asset'])

  # Extract the numeric part of id_asset and find the maximum
  max_id = 0
  for asset in existing_assets:
    id_asset = asset.id_asset
    try:
      numeric_part = int(id_asset.replace(preffix, ''))
      if numeric_part > max_id:
        max_id = numeric_part
    except ValueError:
      continue

  # Increment the maximum ID by 1 and format with leading zeros
  new_id = max_id + 1
  new_id_asset = f"{preffix}{new_id:06d}"
  
  return new_id_asset

@frappe.whitelist()
def create_inspection_log(work_order, project, project_name, address, asset, maintenance_type, schedule, asset_class, inspection_date):
  # Fetch the first available asset_range based on the asset_class
  asset_range = frappe.db.get_value('GM Asset Range', {'asset_class': asset_class}, 'name')
  if not asset_range:
    frappe.throw(_("No Asset Range found for Asset Class: {0}").format(asset_class))
  
  # Create a new GM Inspection Log document
  doc = frappe.get_doc({
    'doctype': 'GM Inspection Log',
    'work_order': work_order,
    'project': project,
    'project_name': project_name,
    'address': address,
    'asset': asset,
    'maintenance_type': maintenance_type,
    'asset_range': asset_range,
    'inspection_date': inspection_date
  })
  doc.insert()
  frappe.db.commit()
  return doc.name