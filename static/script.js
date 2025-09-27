
document.addEventListener('DOMContentLoaded', function() {
    const departmentSearch = document.getElementById('department_search');
    const departmentIdInput = document.getElementById('department_id');
    const departmentSuggestions = document.getElementById('department_suggestions');

    const employeeSearch = document.getElementById('employee_search');
    const employeeIdInput = document.getElementById('employee_id');
    const employeeSuggestions = document.getElementById('employee_suggestions');

    const ppeSearch = document.getElementById('ppe_search');
    const ppeSuggestions = document.getElementById('ppe_suggestions');
    const selectedPpeItems = document.getElementById('selected-ppe-items');

    let departments = [];
    let employees = [];

    // Fetch all departments for searching
    fetch('/api/departments')
        .then(response => response.json())
        .then(data => {
            departments = data;
        });

    // Department Search
    departmentSearch.addEventListener('keyup', function() {
        const searchTerm = this.value.toLowerCase();
        departmentSuggestions.innerHTML = '';
        if (searchTerm) {
            const filteredDepartments = departments.filter(dept => dept.name.toLowerCase().includes(searchTerm));
            filteredDepartments.forEach(dept => {
                const div = document.createElement('div');
                div.textContent = dept.name;
                div.classList.add('suggestion');
                div.addEventListener('click', function() {
                    departmentSearch.value = dept.name;
                    departmentIdInput.value = dept.id;
                    departmentSuggestions.innerHTML = '';
                    employeeSearch.disabled = false;
                    employeeSearch.value = '';
                    employeeIdInput.value = '';
                    fetchEmployees(dept.id);
                });
                departmentSuggestions.appendChild(div);
            });
        }
    });

    function fetchEmployees(departmentId) {
        fetch(`/api/employees/${departmentId}`)
            .then(response => response.json())
            .then(data => {
                employees = data;
            });
    }

    // Employee Search
    employeeSearch.addEventListener('keyup', function() {
        const searchTerm = this.value.toLowerCase();
        employeeSuggestions.innerHTML = '';
        if (searchTerm) {
            const filteredEmployees = employees.filter(emp => emp.name.toLowerCase().includes(searchTerm));
            filteredEmployees.forEach(emp => {
                const div = document.createElement('div');
                div.textContent = emp.name;
                div.classList.add('suggestion');
                div.addEventListener('click', function() {
                    employeeSearch.value = emp.name;
                    employeeIdInput.value = emp.id;
                    employeeSuggestions.innerHTML = '';
                });
                employeeSuggestions.appendChild(div);
            });
        }
    });

    let ppeItems = [];
    fetch('/api/ppe_items') // Assuming you create this endpoint
        .then(response => response.json())
        .then(data => {
            ppeItems = data;
        });

    ppeSearch.addEventListener('keyup', function() {
        const searchTerm = this.value.toLowerCase();
        ppeSuggestions.innerHTML = '';
        if (searchTerm) {
            const filteredItems = ppeItems.filter(item => item.name.toLowerCase().includes(searchTerm));
            filteredItems.forEach(item => {
                const div = document.createElement('div');
                div.textContent = item.name;
                div.classList.add('suggestion');
                div.addEventListener('click', function() {
                    addPpeItem(item);
                    ppeSearch.value = '';
                    ppeSuggestions.innerHTML = '';
                });
                ppeSuggestions.appendChild(div);
            });
        }
    });

    function addPpeItem(item) {
        const existingItem = document.getElementById(`item-row-${item.id}`);
        if (existingItem) {
            return; // Item already added
        }

        const itemRow = document.createElement('div');
        itemRow.id = `item-row-${item.id}`;
        itemRow.classList.add('selected-ppe-item');
        itemRow.innerHTML = `
            <span>${item.name}</span>
            <input type="number" name="item_${item.id}" min="1" value="1" required>
            <button type="button" class="remove-item">Remove</button>
        `;
        selectedPpeItems.appendChild(itemRow);

        itemRow.querySelector('.remove-item').addEventListener('click', function() {
            itemRow.remove();
        });
    }
});
