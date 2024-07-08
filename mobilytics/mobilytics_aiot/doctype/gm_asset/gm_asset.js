// Copyright (c) 2024, pibiCo and contributors
// For license information, please see license.txt

frappe.ui.form.on('GM Asset', {
	onload: function(frm) {
    if (frm.doc.address && !frm.doc.project) {
      // Call the server-side method to get related projects
      frappe.call({
        method: "mobilytics.gmao_settings.utils.get_first_related_project",
        args: {
          address: frm.doc.address
        },
        callback: function(response) {
          if (response.message) {
            const project_name = response.message
            frm.set_value('project', project_name);
            frm.refresh_field('project');
          }
        },
        error: function(err) {
          console.error("Error fetching related project:", err);
        }
      });
    }
  },
  refresh: function(frm) {
    if(!frm.doc.__islocal && frm.doc.address) {
      frappe.db.get_doc("Address", frm.doc.address).then(address => {
        // Fallback for undefined fields with empty string
        const address_line1 = address.address_line1 || '';
        const postal_code = address.postal_code || '';
        const city = address.city || '';
        const state = address.state || '';
        const country = address.country || '';

        const address_html = `
          <div class="container">
            <p><b>${address_line1}</b></p>
            <p>${postal_code}-${city} <b>(${state})</b> <big>${country}</big></p>
          </div>
        `;

        // Set the formatted address HTML to the address_html field on the form
        frm.set_df_property('address_html', 'options', address_html);
        frm.refresh_field('address_html');
        
        frm.save();
      }).catch(err => {
        console.error("Error fetching address:", err);
      });
    }
  },
  project: function(frm) {
    if (frm.doc.project) {
      frm.set_value('address', null);
      frappe.call({
        method: 'mobilytics.gmao_settings.utils.get_addresses_from_project',
        args: {
          project: frm.doc.project
        },
        callback: function(r) {
          if (r.message && r.message.length > 0) {
            frm.set_query('address', function() {
              return {
                filters: [
                  ['name', 'in', r.message]
                ]
              };
            });
          } else {
            frm.set_query('address', function() {
              return {
                filters: {
                  name: ''
                }
              };
            });
          }
        }
      });
    } else {
      frm.set_query('address', function() {
        return {
          filters: {
            name: ''
          }
        };
      });
    }
  },
  address: function(frm) {
    if (frm.doc.address) {
      // Call the server-side method to get related projects
      frappe.call({
        method: "mobilytics.gmao_settings.utils.get_first_related_project",
        args: {
          address: frm.doc.address
        },
        callback: function(response) {
          if (response.message) {
            const project_name = response.message
            frm.set_value('project', project_name);
            frm.refresh_field('project');
          }
        },
        error: function(err) {
          console.error("Error fetching related project:", err);
        }
      });
    }
  },
  preffix: function(frm) {
    if (frm.doc.preffix) {
      frappe.call({
        method: 'mobilytics.gmao_settings.utils.get_new_id_asset',
        args: {
          preffix: frm.doc.preffix
        },
        callback: function(r) {
          if (r.message) {
            frm.set_value('id_asset', r.message);
          }
        }
      });
    }
  },
  validate: function(frm) {
    if (!frm.doc.id_asset && frm.doc.preffix) {
      frappe.call({
        method: 'mobilytics.gmao_settings.utils.get_new_id_asset',
        args: {
          preffix: frm.doc.preffix
        },
        callback: function(r) {
          if (r.message) {
            frm.set_value('id_asset', r.message);
          }
        }
      });
    }
  }
});