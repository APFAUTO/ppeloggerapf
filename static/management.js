document.addEventListener('DOMContentLoaded', function() {
    // General elements
    const modal = document.getElementById('edit-modal');
    const closeModalBtn = document.querySelector('.close-btn');
    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');

    // Department elements
    const departmentList = document.getElementById('department-list');
    const addDepartmentBtn = document.getElementById('add-department-btn');
    const newDepartmentNameInput = document.getElementById('new-department-name');

    // Employee elements
    const employeeList = document.getElementById('employee-list');
    const addEmployeeBtn = document.getElementById('add-employee-btn');
    const newEmployeeIdInput = document.getElementById('new-employee-id');
    const newEmployeeFirstNameInput = document.getElementById('new-employee-first-name');
    const newEmployeeLastNameInput = document.getElementById('new-employee-last-name');
    const newEmployeeDepartmentSelect = document.getElementById('new-employee-department');

    // --- Modal Logic ---
    closeModalBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });

    window.addEventListener('click', (event) => {
        if (event.target == modal) {
            modal.style.display = 'none';
        }
    });

    function showModal(title, content) {
        modalTitle.textContent = title;
        modalBody.innerHTML = '';
        modalBody.appendChild(content);
        modal.style.display = 'block';
    }

    // --- Toggle/Collapse Logic ---
    document.querySelectorAll('.toggle-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const content = btn.closest('.management-section').querySelector('.collapsible-content');
            content.classList.toggle('collapsed');
            btn.textContent = content.classList.contains('collapsed') ? '[+]' : '[-]';
        });
    });

    // --- Search Logic ---
    const departmentSearchInput = document.getElementById('department-search');
    const employeeSearchInput = document.getElementById('employee-search');

    departmentSearchInput.addEventListener('keyup', () => {
        const searchTerm = departmentSearchInput.value.toLowerCase();
        document.querySelectorAll('#department-list .list-item').forEach(item => {
            const name = item.querySelector('.item-name').textContent.toLowerCase();
            item.style.display = name.includes(searchTerm) ? '' : 'none';
        });
    });

    employeeSearchInput.addEventListener('keyup', () => {
        const searchTerm = employeeSearchInput.value.toLowerCase();
        document.querySelectorAll('#employee-list .list-item').forEach(item => {
            const name = item.querySelector('.item-name').textContent.toLowerCase();
            item.style.display = name.includes(searchTerm) ? '' : 'none';
        });
    });

    // --- Department Logic ---
    addDepartmentBtn.addEventListener('click', async () => {
        const name = newDepartmentNameInput.value.trim();
        if (!name) {
            alert('Department name cannot be empty.');
            return;
        }

        const response = await fetch('/api/department', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: name })
        });

        if (response.ok) {
            const newDept = await response.json();
            const newItem = createDepartmentElement(newDept.id, newDept.name);
            departmentList.appendChild(newItem);
            newDepartmentNameInput.value = '';
        } else {
            const error = await response.json();
            alert(`Error: ${error.error}`);
        }
    });

    departmentList.addEventListener('click', async (event) => {
        const listItem = event.target.closest('.list-item');
        if (!listItem) return;

        const departmentId = listItem.dataset.id;

        if (event.target.classList.contains('edit-btn')) {
            const departmentName = listItem.querySelector('.item-name').textContent;
            showDepartmentEditModal(departmentId, departmentName);
        }

        if (event.target.classList.contains('delete-btn')) {
            if (confirm('Are you sure you want to delete this department? This might fail if employees are assigned to it.')) {
                const response = await fetch(`/api/department/${departmentId}`, { method: 'DELETE' });
                if (response.ok) {
                    listItem.remove();
                } else {
                    const error = await response.json();
                    alert(`Error: ${error.error}`);
                }
            }
        }
    });

    function showDepartmentEditModal(id, name) {
        const form = document.createElement('div');
        form.innerHTML = `
            <div class="form-group">
                <label>Department Name</label>
                <input type="text" class="edit-input" value="${name}">
            </div>
            <button class="save-btn">Save</button>
        `;

        form.querySelector('.save-btn').addEventListener('click', async () => {
            const newName = form.querySelector('.edit-input').value.trim();
            if (!newName) {
                alert('Department name cannot be empty.');
                return;
            }

            const response = await fetch(`/api/department/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: newName })
            });

            if (response.ok) {
                const updatedDept = await response.json();
                const listItem = departmentList.querySelector(`[data-id='${id}'] .item-name`);
                listItem.textContent = updatedDept.name;
                modal.style.display = 'none';
            } else {
                const error = await response.json();
                alert(`Error: ${error.error}`);
            }
        });

        showModal('Edit Department', form);
    }

    function createDepartmentElement(id, name) {
        const div = document.createElement('div');
        div.classList.add('list-item');
        div.dataset.id = id;
        div.innerHTML = `
            <span class="item-name">${name}</span>
            <div class="item-actions">
                <button class="edit-btn">Edit</button>
            </div>
        `;
        return div;
    }

    // --- Employee Logic ---
    addEmployeeBtn.addEventListener('click', async () => {
        const employeeData = {
            employee_id: newEmployeeIdInput.value.trim(),
            first_name: newEmployeeFirstNameInput.value.trim(),
            last_name: newEmployeeLastNameInput.value.trim(),
            department_id: newEmployeeDepartmentSelect.value
        };

        if (!Object.values(employeeData).every(Boolean)) {
            alert('All employee fields are required.');
            return;
        }

        const response = await fetch('/api/employee', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(employeeData)
        });

        if (response.ok) {
            const newEmp = await response.json();
            const newItem = createEmployeeElement(newEmp.id, newEmp.first_name, newEmp.last_name, newEmp.employee_id, newEmp.department_name);
            employeeList.appendChild(newItem);
            // Clear form
            newEmployeeIdInput.value = '';
            newEmployeeFirstNameInput.value = '';
            newEmployeeLastNameInput.value = '';
            newEmployeeDepartmentSelect.value = '';
        } else {
            const error = await response.json();
            alert(`Error: ${error.error}`);
        }
    });

    employeeList.addEventListener('click', async (event) => {
        const listItem = event.target.closest('.list-item');
        if (!listItem) return;

        const employeeId = listItem.dataset.id;

        if (event.target.classList.contains('edit-btn')) {
            const departmentId = listItem.dataset.departmentId;
            const fullName = listItem.querySelector('.item-name').textContent;
            const nameParts = fullName.match(/(.+?)\s(.+?)\s\((.+?)\)/);
            if (nameParts) {
                const firstName = nameParts[1];
                const lastName = nameParts[2];
                const employeeIdStr = nameParts[3];
                showEmployeeEditModal(employeeId, firstName, lastName, employeeIdStr, departmentId);
            }
        }

        if (event.target.classList.contains('delete-btn')) {
            if (confirm('Are you sure you want to delete this employee?')) {
                const response = await fetch(`/api/employee/${employeeId}`, { method: 'DELETE' });
                if (response.ok) {
                    listItem.remove();
                } else {
                    alert('Error deleting employee.');
                }
            }
        }
    });

    async function showEmployeeEditModal(id, firstName, lastName, employeeIdStr, departmentId) {
        const form = document.createElement('div');

        // Fetch departments for the dropdown
        const response = await fetch('/api/departments');
        const departments = await response.json();
        const departmentOptions = departments.map(dept => 
            `<option value="${dept.id}" ${dept.id == departmentId ? 'selected' : ''}>${dept.name}</option>`
        ).join('');

        form.innerHTML = `
            <div class="form-group">
                <label>First Name</label>
                <input type="text" id="edit-first-name" class="edit-input" value="${firstName}">
            </div>
            <div class="form-group">
                <label>Last Name</label>
                <input type="text" id="edit-last-name" class="edit-input" value="${lastName}">
            </div>
            <div class="form-group">
                <label>Employee ID</label>
                <input type="text" id="edit-employee-id" class="edit-input" value="${employeeIdStr}">
            </div>
            <div class="form-group">
                <label>Department</label>
                <select id="edit-department-id" class="edit-input">${departmentOptions}</select>
            </div>
            <button class="save-btn">Save</button>
        `;

        form.querySelector('.save-btn').addEventListener('click', async () => {
            const updatedEmployee = {
                first_name: form.querySelector('#edit-first-name').value.trim(),
                last_name: form.querySelector('#edit-last-name').value.trim(),
                employee_id: form.querySelector('#edit-employee-id').value.trim(),
                department_id: form.querySelector('#edit-department-id').value
            };

            if (!Object.values(updatedEmployee).every(Boolean)) {
                alert('All employee fields are required.');
                return;
            }

            const putResponse = await fetch(`/api/employee/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(updatedEmployee)
            });

            if (putResponse.ok) {
                const savedEmp = await putResponse.json();
                const listItem = employeeList.querySelector(`[data-id='${id}']`);
                listItem.querySelector('.item-name').textContent = `${savedEmp.first_name} ${savedEmp.last_name} (${savedEmp.employee_id})`;
                listItem.querySelector('.item-detail').textContent = savedEmp.department_name;
                listItem.dataset.departmentId = updatedEmployee.department_id;
                modal.style.display = 'none';
            } else {
                const error = await putResponse.json();
                alert(`Error: ${error.error}`);
            }
        });

        showModal('Edit Employee', form);
    }

    function createEmployeeElement(id, firstName, lastName, employeeId, departmentName) {
        const div = document.createElement('div');
        div.classList.add('list-item');
        div.dataset.id = id;
        div.innerHTML = `
            <span class="item-name">${firstName} ${lastName} (${employeeId})</span>
            <span class="item-detail">${departmentName}</span>
            <div class="item-actions">
                <button class="edit-btn">Edit</button>
            </div>
        `;
        return div;
    }

});
