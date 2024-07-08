// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Inspection Log', {
  // Trigger when the form is refreshed
  refresh: function(frm) {
    // Set filter for asset based on address
    frm.set_query('asset', function() {
      return {
        filters: {
          address: frm.doc.address
        }
      };
    });
    
    frm.set_query('asset_range', function() {
      return {
        filters: {
          asset: frm.doc.asset
        }
      };
    });
  }
});
