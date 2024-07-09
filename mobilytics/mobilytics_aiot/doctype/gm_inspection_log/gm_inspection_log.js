// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Inspection Log', {
  work_order: function(frm) {
    if (frm.doc.work_order) {
      console.log(frm.doc.work_order);
      frappe.db.get_value('GM Work Order', frm.doc.work_order, 'address')
        .then(r => {
          if (r.message && r.message.address) {
            frm.set_query('asset', function() {
              return {
                filters: {
                  'address': r.message.address
                }
              };
            });
          } else {
            frappe.msgprint(__('Address not found for the given Work Order'));
          }
        })
        .catch(err => {
          console.error(err);
          frappe.msgprint(__('An error occurred while fetching the address'));
        });
    } else {
      frm.set_query('asset', function() {
        return {
          filters: {
            name: ''
          }
        };
      });
    }
  },
  asset: function(frm) {
    if (frm.doc.asset) {
      frm.set_query('asset_range', function() {
        return {
          filters: {
            'name': ['like', frm.doc.asset_class + '%']
          }
        }
      });
    }
  }
});