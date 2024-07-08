frappe.ui.form.on('GM Work Order', {
  onload: function(frm) {
    setup_address_query(frm);
    fill_address(frm);
  },
  refresh: function(frm) {
    set_asset_query(frm);
    set_inspection_log_query(frm);
    setup_fill_assets_button(frm);
    setup_address_query(frm);
    fill_address(frm);
    // Custom script to add button in child table rows
    frm.fields_dict['assets_to_review'].grid.add_custom_button(__('Create Inspection Log'), function() {
      const selected_rows = frm.fields_dict['assets_to_review'].grid.get_selected_children();
      if (selected_rows.length > 0) {
        selected_rows.forEach(row => {
          console.log(row);
          create_inspection_log(frm, row);
        });
      } else {
        frappe.msgprint(__('Please select at least one row in the Assets to Review table.'));
      }
    });
  },
  maintenance_type: function(frm) {
    generate_work_order_number(frm);
  },
  responsible: function(frm) {
    if (frm.doc.responsible) {
      frm.set_value('work_status', 'Assigned');
      frm.refresh_field('work_status');
    }
  },
  project: function(frm) {
    frm.set_value('address', null);
    setup_address_query(frm);
  },
  address: function(frm) {
    fill_address(frm);
  }
});

function create_inspection_log(frm, row) {
  
  frappe.call({
    method: 'mobilytics.gmao_settings.utils.create_inspection_log',
    args: {
      work_order: frm.doc.name,
      project: frm.doc.project,
      project_name: frm.doc.project_name,
      address: frm.doc.address,
      asset: row.asset,
      schedule: null,
      asset_class: row.asset_class,
      maintenance_type: frm.doc.maintenance_type,
      inspection_date: frm.doc.start_intervention
    },
    callback: function(response) {
      if (response.message) {
        frappe.msgprint(__('Inspection Log created successfully: ' + response.message));
      }
    }
  });
}

function fill_address(frm) {
  if (frm.doc.address) {
    frappe.call({
      method: 'frappe.client.get',
      args: {
        doctype: 'Address',
        name: frm.doc.address
      },
      callback: function(r) {
        if (r.message) {
          let address = r.message;
          let address_details = `
            <h4 class="m-0 p-0">${__("Address")}</h4>
            <p class="m-0 p-0">${address.address_line1 || ''}<br>
              ${address.address_line2 || ''}<br>
              ${address.city || ''}<br>
              ${address.state || ''}<br>
              ${address.pincode || ''}</p>
          `;
          frm.fields_dict.address_html.$wrapper.html(address_details);
        }
      }
    });
  } else {
    frm.fields_dict.address_html.$wrapper.html('');
  }
}

function set_asset_query(frm) {
  frm.fields_dict['assets_to_review'].grid.get_field('asset').get_query = function() {
    return {
      filters: {
        'address': frm.doc.address
      }
    };
  };
}

function set_inspection_log_query(frm) {
  frm.fields_dict['assets_to_review'].grid.get_field('inspection_log').get_query = function(doc, cdt, cdn) {
    var child = locals[cdt][cdn];
    var filters = {
      'project': frm.doc.project
    };
    if (child.asset) {
      filters['asset'] = child.asset;
    }
    return { filters: filters };
  };
}

function setup_fill_assets_button(frm) {
  frm.add_custom_button(__('Fill Assets'), function() {
    if (!frm.doc.project) {
      frappe.msgprint(__('Please select a project first.'));
      return;
    }
    frappe.db.get_list('GM Asset', {
      fields: ['name', 'id_asset', 'search_index'],
      filters: {
        'address': frm.doc.address
      },
      limit: 3000
    }).then(assets => {
      if (assets.length > 0) {
        frm.clear_table('assets_to_review');
        assets.forEach(asset => {
          const child = frm.add_child('assets_to_review');
          child.asset = asset.name;
          child.search_index = asset.search_index;
        });
        frm.refresh_field('assets_to_review');
      } else {
        frappe.msgprint(__('No assets found for this project and location.'));
      }
    });
  });
}

function setup_address_query(frm) {
  if (frm.doc.project) {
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
}

function generate_work_order_number(frm) {
  let abbreviation = frm.doc.abbreviation;
  frappe.db.get_list('GM Work Order', {
    fields: ['work_order_number'],
    filters: {
      'work_order_number': ['like', abbreviation + '%']
    },
    order_by: 'name desc'
  }).then(records => {
    let nextNumber = 1;
    if (records.length > 0) {
      let numbers = records.map(record => {
        return parseInt(record.work_order_number.replace(abbreviation, '')) || 0;
      });
      nextNumber = Math.max(...numbers) + 1;
    }
    let formattedNumber = nextNumber.toString().padStart(9, '0');
    frm.set_value('work_order_number', abbreviation + formattedNumber);
  });
}
