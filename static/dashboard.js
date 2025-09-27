
document.addEventListener('DOMContentLoaded', function() {
    const mainChartCanvas = document.getElementById('mainChart').getContext('2d');
    const departmentBarChartCanvas = document.getElementById('departmentBarChart').getContext('2d');
    const departmentPieChartCanvas = document.getElementById('departmentPieChart').getContext('2d');
    let mainChart, departmentBarChart, departmentPieChart;

    const timeFilterButtons = document.querySelectorAll('.time-filter-btn');

    function fetchData(timeRange) {
        fetch(`/api/dashboard-data?time_range=${timeRange}`)
            .then(response => response.json())
            .then(data => {
                updateKPIs(data.kpis);
                updateMainChart(data.main_chart);
                updateDepartmentBarChart(data.department_bar_chart);
                updateDepartmentPieChart(data.department_bar_chart); // Pie chart uses the same data as the bar chart
                updateDataTable(data.table_data);
            });
    }

    function updateKPIs(kpis) {
        document.getElementById('total-units').textContent = kpis.total_units;
        document.getElementById('employees-served').textContent = kpis.employees_served;
        document.getElementById('departments-served').textContent = kpis.departments_served;
    }

    function updateMainChart(chartData) {
        if (mainChart) {
            mainChart.destroy();
        }
        mainChart = new Chart(mainChartCanvas, {
            type: 'line',
            data: {
                labels: chartData.labels,
                datasets: [{
                    label: 'Total Units Checked Out',
                    data: chartData.data,
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    borderColor: 'rgba(0, 123, 255, 1)',
                    borderWidth: 2,
                    fill: true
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

    function updateDepartmentBarChart(chartData) {
        if (departmentBarChart) {
            departmentBarChart.destroy();
        }
        departmentBarChart = new Chart(departmentBarChartCanvas, {
            type: 'bar',
            data: {
                labels: chartData.labels,
                datasets: [{
                    label: 'Units by Department',
                    data: chartData.data,
                    backgroundColor: 'rgba(0, 123, 255, 0.5)',
                    borderColor: 'rgba(0, 123, 255, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y',
                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    function updateDepartmentPieChart(chartData) {
        if (departmentPieChart) {
            departmentPieChart.destroy();
        }
        departmentPieChart = new Chart(departmentPieChartCanvas, {
            type: 'pie',
            data: {
                labels: chartData.labels,
                datasets: [{
                    data: chartData.data,
                    backgroundColor: [
                        '#007bff', '#28a745', '#ffc107', '#dc3545', '#17a2b8', '#6c757d',
                        '#343a40', '#6610f2', '#20c997', '#e83e8c', '#fd7e14', '#28a745'
                    ],
                }]
            }
        });
    }

    function updateDataTable(tableData) {
        const tableBody = document.getElementById('data-table-body');
        tableBody.innerHTML = '';
        tableData.forEach(row => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${row[0]}</td><td>${row[1]}</td><td>${row[2]}</td>`;
            tableBody.appendChild(tr);
        });
    }

    timeFilterButtons.forEach(button => {
        button.addEventListener('click', function() {
            timeFilterButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            const timeRange = this.dataset.range;
            fetchData(timeRange);
        });
    });

    // Initial data fetch
    timeFilterButtons[1].classList.add('active');
    fetchData('month');
});
