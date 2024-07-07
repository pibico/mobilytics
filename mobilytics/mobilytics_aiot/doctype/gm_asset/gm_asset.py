# Copyright (c) 2024, pibiCo and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import re

class GMAsset(Document):
  def on_update(self):
    self.generate_id_asset()
    self.update_search_index()

  def before_insert(self):
    self.generate_id_asset()

  def update_search_index(self):
    search_terms = []

    for item in self.data_sheet:
      if not item.value in search_terms:
        search_terms.append(item.value)

    # Join the values with commas
    search_index = ', '.join(search_terms)
    
    # Truncate the search index to 140 characters
    if len(search_index) > 140:
      search_index = search_index[:137] + '...'

    # Update the search_index field directly in the database to avoid recursion
    frappe.db.set_value('GM Asset', self.name, 'search_index', search_index)
    
  def generate_id_asset(self):
    if not self.preffix:
      return

    # Fetch all assets with the same prefix
    existing_assets = frappe.get_all('GM Asset', filters={'preffix': self.preffix}, fields=['id_asset'])

    # Extract the numeric part of id_asset and find the maximum
    max_id = 0
    for asset in existing_assets:
      id_asset = asset.id_asset
      try:
        numeric_part = int(id_asset.replace(self.preffix + '-', ''))
        if numeric_part > max_id:
          max_id = numeric_part
      except ValueError:
        continue

    # Increment the maximum ID by 1 and format with leading zeros
    new_id = max_id + 1
    new_id_asset = f"{self.preffix}-{new_id:06d}"
    
    # Assign the new id_asset to the document
    self.id_asset = new_id_asset

# Ensure the on_update method is called when the document is updated
def on_doctype_update():
  frappe.db.add_index("GM Asset", ["search_index"])