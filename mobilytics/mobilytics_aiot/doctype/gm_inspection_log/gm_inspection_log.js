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
      
      // Fetch maintenance activities if all required fields are set
      if (frm.doc.asset && frm.doc.asset_range) {
        fetch_maintenance_activities(frm);
      }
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
        };
      });

      // Fetch maintenance activities if all required fields are set
      if (frm.doc.work_order && frm.doc.asset_range) {
        fetch_maintenance_activities(frm);
      }
    }
  },

  asset_range: function(frm) {
    // Fetch maintenance activities if all required fields are set
    if (frm.doc.work_order && frm.doc.asset) {
      fetch_maintenance_activities(frm);
    }
  },

  refresh: function(frm) {
    // Fetch maintenance activities if all required fields are set
    if (frm.doc.work_order && frm.doc.asset && frm.doc.asset_range) {
      fetch_maintenance_activities(frm);
    }
  }
});

function fetch_maintenance_activities(frm) {
  frappe.call({
    method: 'mobilytics.gmao_settings.utils.fetch_maintenance_activities',
    args: {
      work_order: frm.doc.work_order,
      asset: frm.doc.asset,
      asset_range: frm.doc.asset_range
    },
    callback: function(response) {
      if (response.message) {
        frm.clear_table('table_qbum');
        response.message.forEach(activity => {
          let row = frm.add_child('table_qbum');
          frappe.model.set_value(row.doctype, row.name, 'maintenance_schedule', activity.schedule);
          frappe.model.set_value(row.doctype, row.name, 'description', activity.activity);
          frappe.model.set_value(row.doctype, row.name, 'valor', activity.def_value);
          frappe.model.set_value(row.doctype, row.name, 'remarks', activity.remarks);
        });
        frm.refresh_field('table_qbum');
      }
    }
  });
}
