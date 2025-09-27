document.addEventListener('DOMContentLoaded', function() {
    const departmentFilter = document.getElementById('department_filter');
    const employeeSearch = document.getElementById('employee_search');
    const employeeSuggestions = document.getElementById('employee_suggestions');
    const reportResults = document.getElementById('report-results');
    const employeeDetails = document.getElementById('employee-details');
    const usageLogTableBody = document.querySelector('#usageLogTable tbody');
    const comparisonChartCtx = document.getElementById('comparisonChart').getContext('2d');

    let employees = [];
    let comparisonChart;

    function fetchEmployees(departmentId = '') {
        let url = '/api/employees';
        if (departmentId) {
            url += `?department_id=${departmentId}`;
        }
        fetch(url)
            .then(response => response.json())
            .then(data => {
                employees = data;
            });
    }

    departmentFilter.addEventListener('change', function() {
        fetchEmployees(this.value);
        employeeSearch.value = '';
        reportResults.style.display = 'none';
    });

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
                    employeeSuggestions.innerHTML = '';
                    generateReport(emp.id);
                });
                employeeSuggestions.appendChild(div);
            });
        }
    });

    function generateReport(employeeId) {
        fetch(`/api/employee-report/${employeeId}`)
            .then(response => response.json())
            .then(data => {
                displayReport(data);
            });
    }

    function displayReport(data) {
        reportResults.style.display = 'block';

        // Display employee details
        employeeDetails.innerHTML = `
            <div class="kpi-value">${data.details.name}</div>
            <div class="kpi-label">${data.details.department}</div>
        `;

        // Populate usage log
        usageLogTableBody.innerHTML = '';
        data.usage_log.forEach(log => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${log.item}</td>
                <td>${log.quantity}</td>
                <td>${log.date}</td>
            `;
            usageLogTableBody.appendChild(row);
        });

        // Render comparison chart
        if (comparisonChart) {
            comparisonChart.destroy();
        }
        comparisonChart = new Chart(comparisonChartCtx, {
            type: 'bar',
            data: {
                labels: data.comparison_chart.labels,
                datasets: [{
                    label: 'Total Units Issued',
                    data: data.comparison_chart.data,
                    backgroundColor: [
                        'rgba(75, 192, 192, 0.2)',
                        'rgba(255, 99, 132, 0.2)'
                    ],
                    borderColor: [
                        'rgba(75, 192, 192, 1)',
                        'rgba(255, 99, 132, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Initial load
    fetchEmployees();
});
