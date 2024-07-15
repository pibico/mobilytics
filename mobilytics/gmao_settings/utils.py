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
def get_assets_by_address(address, asset_classes=None, existing_assets=None):
  filters = {'address': address}
    
  if asset_classes:
    asset_classes = json.loads(asset_classes)  # Parse JSON string into a list
    if asset_classes:  # Only add to filters if the list is not empty
      filters['id_asset_class'] = ['in', asset_classes]
    
  if existing_assets:
    existing_assets = json.loads(existing_assets)  # Parse JSON string into a list
    if existing_assets:  # Only add to filters if the list is not empty
      filters['name'] = ['not in', existing_assets]
    
  assets = frappe.get_all('GM Asset', filters=filters, fields=['name'])
  return assets

@frappe.whitelist()
def fill_assets(work_order, selected_assets):
  selected_assets = json.loads(selected_assets)  # Parse the JSON string into a list of dictionaries
  work_order_doc = frappe.get_doc('GM Work Order', work_order)
  schedule_types = [item.schedule_type for item in work_order_doc.schedule_type]

  for asset_entry in selected_assets:
    asset = asset_entry.get('asset')
    if not asset:
      continue

    asset_doc = frappe.get_doc('GM Asset', asset)
    asset_class = asset_doc.id_asset_class  # Use the correct field name

    if not asset_class:
      continue  # Skip if asset_class is not found

    # Determine the asset range based on is_standard and customer
    if work_order_doc.is_standard:
      asset_range_doc = frappe.get_value('GM Asset Range', {'asset_class': asset_class, 'standard': 1}, 'name')
    else:
      asset_range_doc = frappe.get_value('GM Asset Range', {'asset_class': asset_class, 'customer': work_order_doc.customer}, 'name')

    if not asset_range_doc:
      frappe.throw(f"Asset range not found for asset class {asset_class}")

    # Fetch plan items from the asset range that match the schedule types
    plan_items = frappe.get_all('GM Plan Item', filters={'parent': asset_range_doc, 'schedule': ['in', schedule_types]}, fields=['schedule', 'activity', 'def_value', 'remarks'])

    if not plan_items or len(plan_items) == 0:
      continue

    # Create Inspection Log
    inspection_log = frappe.new_doc('GM Inspection Log')
    inspection_log.update({
      'work_order': work_order_doc.name,
      'asset': asset,
      'asset_class': asset_class,
      'asset_range': asset_range_doc,
      'maintenance_type': work_order_doc.maintenance_type,
      'work_description': work_order_doc.work_description
    })

    # Add plan items to the inspection log's table_qbum
    for item in plan_items:
      inspection_log.append('table_qbum', {
        'maintenance_schedule': item['schedule'],
        'description': item['activity'],
        'valor': item['def_value'],
        'remarks': item['remarks']
      })

    inspection_log.insert()

    # Add the asset and inspection log to the work order's assets_to_review table
    work_order_doc.append('assets_to_review', {
      'asset': asset,
      'inspection_log': inspection_log.name
    })

  work_order_doc.save()
  frappe.db.commit()

  return 'Assets and Inspection Logs added successfully.'

@frappe.whitelist()
def fetch_maintenance_activities(work_order, asset, asset_range):
  work_order_doc = frappe.get_doc('GM Work Order', work_order)
  asset_doc = frappe.get_doc('GM Asset', asset)
  asset_class = asset_doc.id_asset_class

  if not asset_class:
    frappe.throw(f"Asset class not found for asset {asset}")

  schedule_types = [item.schedule_type for item in work_order_doc.schedule_type]

  # Fetch plan items from the asset range that match the schedule types
  plan_items = frappe.get_all('GM Plan Item', filters={'parent': asset_range, 'schedule': ['in', schedule_types]}, fields=['schedule', 'activity', 'def_value', 'remarks'])

  return plan_items

@frappe.whitelist()
def bulk_update_participants(work_order, participants):
  try:
    doc = frappe.get_doc("GM Work Order", work_order)
    participants = frappe.parse_json(participants)
        
    for participant in participants:
      for i, worker in enumerate(doc.workers_assigned):
        if worker.name == participant['name']:
          doc.workers_assigned[i].update({
            "start_time": participant['start_time'],
            "finish_time": participant['finish_time'],
            "sales_qty": participant['sales_qty']
          })
          break
        
    doc.save()
    return {"success": True, "message": _("All participants updated successfully")}
  except Exception as e:
    frappe.log_error(f"Failed to bulk update participants: {str(e)}")
    return {"success": False, "message": _("Failed to update participants"), "error": str(e)}

import frappe

@frappe.whitelist()
def fetch_asset_details(work_order_name):
  work_order = frappe.get_doc("GM Work Order", work_order_name)
  assets_data = []

  for asset_item in work_order.assets_to_review:
    asset = frappe.get_doc("GM Asset", asset_item.asset)
    asset_data = {
      "name": asset_item.asset,
      "asset_inspection": asset_item.inspection_log,
      "completed": asset_item.completed,
      "data_sheet": []
    }

    for data_item in asset.data_sheet:
      asset_data["data_sheet"].append({
        "title": data_item.title,
        "value": data_item.value
      })

    assets_data.append(asset_data)

  return assets_data

@frappe.whitelist()
def update_inspection_log(inspection_log_name, updated_activities):
  try:
    doc = frappe.get_doc("GM Inspection Log", inspection_log_name)
    activities = json.loads(updated_activities)
    
    # Clear existing activities
    doc.table_qbum = []
    
    # Add all activities as new
    for activity in activities:
      doc.append("table_qbum", {
        "name": activity.get('name'),  # Preserve the original name if it exists
        "maintenance_schedule": activity.get('maintenance_schedule'),
        "description": activity.get('description'),
        "value": activity.get('value', '')
      })
    
    doc.save()
    frappe.db.commit()
    
    return "Inspection Log updated successfully"
  except Exception as e:
    frappe.log_error(f"Error updating Inspection Log: {str(e)}")
    return f"Error updating Inspection Log: {str(e)}"

@frappe.whitelist()
def update_asset_completed(work_order, asset_inspection, completed):
  try:
    doc = frappe.get_doc("GM Work Order", work_order)
    for asset in doc.assets_to_review:
      if asset.inspection_log == asset_inspection:
        asset.completed = 1 if completed == 'true' else 0
        break
    doc.save()
    frappe.db.commit()
    return {"success": True}
  except Exception as e:
    frappe.log_error(f"Error updating asset completion status: {str(e)}")
    return {"success": False, "error": str(e)}

@frappe.whitelist()
def update_asset_description(work_order, asset_name, description):
  try:
        doc = frappe.get_doc("GM Work Order", work_order)
        for asset in doc.assets_to_review:
            if asset.asset == asset_name:
                asset.description = description
                break
        
        # Update the work_description field
        if doc.work_description:
            doc.work_description += f"\n\nAsset {asset_name}: {description}"
        else:
            doc.work_description = f"Asset {asset_name}: {description}"
        
        doc.save()
        frappe.db.commit()
        return {"success": True}
  except Exception as e:
        frappe.log_error(f"Error updating asset description: {str(e)}")
        return {"success": False, "error": str(e)}
  
@frappe.whitelist()
def create_inspection_log(asset, work_order):
    try:
        frappe.logger().info(f"Creating inspection log for asset {asset} and work order {work_order}")
        
        # Check if an inspection log already exists for this asset and work order
        existing_log = frappe.get_all(
            "GM Inspection Log",
            filters={
                "asset": asset,
                "work_order": work_order
            },
            fields=["name"]
        )
        if existing_log:
            frappe.logger().info(f"Existing inspection log found: {existing_log[0].name}")
            return {"name": existing_log[0].name}

        # Fetch asset details
        asset_doc = frappe.get_doc("GM Asset", asset)
        
        # Fetch work order details
        work_order_doc = frappe.get_doc("GM Work Order", work_order)
        
        # Create a new inspection log
        new_log = frappe.new_doc("GM Inspection Log")
        new_log.asset = asset
        new_log.work_order = work_order
        new_log.work_description = work_order_doc.work_description
        
        new_log.insert()
        frappe.db.commit()
        
        frappe.logger().info(f"New inspection log created: {new_log.name}")
        return {"name": new_log.name}
    except Exception as e:
        frappe.logger().error(f"Error creating inspection log: {str(e)}")
        frappe.log_error(f"Error creating inspection log: {str(e)}")
        return {"error": str(e)}

@frappe.whitelist()
def delete_asset_and_inspection_log(work_order, asset_name):
    try:
        # Get the Work Order document
        wo_doc = frappe.get_doc("GM Work Order", work_order)

        # Find and remove the asset from assets_to_review
        for asset in wo_doc.assets_to_review:
            if asset.name == asset_name:
                wo_doc.remove(asset)
                break

        # Save the Work Order document
        wo_doc.save()

        # Find and delete the associated Inspection Log
        inspection_logs = frappe.get_all("GM Inspection Log", 
                                         filters={"work_order": work_order, "asset": asset_name},
                                         fields=["name"])
        for log in inspection_logs:
            frappe.delete_doc("GM Inspection Log", log.name)

        frappe.db.commit()
        return {"success": True, "message": "Asset and inspection log deleted successfully"}
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(f"Error deleting asset and inspection log: {str(e)}")
        return {"success": False, "message": str(e)}