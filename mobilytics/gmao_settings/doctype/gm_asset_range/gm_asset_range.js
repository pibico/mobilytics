// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Asset Range', {
  customer: function(frm) {
    if (frm.doc.customer) {
      // Filter project based on the selected customer
      frm.set_query('project', function() {
        return {
          filters: {
            'customer': frm.doc.customer
          }
        };
      });
    } else {
      // Clear project field if customer is cleared
      frm.set_value('project', null);
    }
  },
  project: function(frm) {
    if (frm.doc.project) {
      // Get the project document to check its gm_locations
      frappe.db.get_doc('Project', frm.doc.project)
        .then(project_doc => {
          let location_names = project_doc.gm_locations.map(location => location.address);
          
          // Filter address field based on the locations available in the project
          frm.set_query('address', function() {
            return {
              filters: [
                ['name', 'in', location_names]
              ]
            };
          });
        });
    } else {
      // Clear address field if project is cleared
      frm.set_value('address', null);
    }
  }
});