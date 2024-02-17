# -*- coding: latin-1 -*-
from __future__ import unicode_literals

import frappe
from frappe import _

@frappe.whitelist()
def is_not_administrator():
  # Check if the user does not have either 'Administrator' or 'System Manager' roles
  user_roles = frappe.get_roles(frappe.session.user)
  if 'Administrator' not in user_roles and 'System Manager' not in user_roles:
    return True
  else:
    return False
