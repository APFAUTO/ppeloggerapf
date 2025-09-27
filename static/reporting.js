document.addEventListener('DOMContentLoaded', function() {
    const reportForm = document.querySelector('.report-options form');
    const mainChartCtx = document.getElementById('mainChart').getContext('2d');
    const departmentChartCtx = document.getElementById('departmentChart').getContext('2d');
    const dataTableBody = document.querySelector('#dataTable tbody');

    let mainChart, departmentChart;

    reportForm.addEventListener('submit', function(event) {
        event.preventDefault();
        fetchReportData();
    });

    function fetchReportData() {
        const formData = new FormData(reportForm);
        const params = new URLSearchParams(formData);

        fetch(`/api/dashboard-data?${params.toString()}`)
            .then(response => response.json())
            .then(data => {
                updateMainChart(data.main_chart);
                updateDepartmentChart(data.department_bar_chart);
                updateDataTable(data.table_data);
            });
    }

    function updateMainChart(chartData) {
        if (mainChart) {
            mainChart.destroy();
        }
        mainChart = new Chart(mainChartCtx, {
            type: 'line',
            data: {
                labels: chartData.labels,
                datasets: [{
                    label: 'Total Units Issued',
                    data: chartData.data,
                    borderColor: 'rgba(75, 192, 192, 1)',
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    fill: true
                }]
            }
        });
    }

    function updateDepartmentChart(chartData) {
        if (departmentChart) {
            departmentChart.destroy();
        }
        departmentChart = new Chart(departmentChartCtx, {
            type: 'bar',
            data: {
                labels: chartData.labels,
                datasets: [{
                    label: 'Units by Department',
                    data: chartData.data,
                    backgroundColor: 'rgba(153, 102, 255, 0.2)',
                    borderColor: 'rgba(153, 102, 255, 1)',
                    borderWidth: 1
                }]
            }
        });
    }

    function updateDataTable(tableData) {
        dataTableBody.innerHTML = '';
        tableData.forEach(row => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${row[0]}</td>
                <td>${row[1]}</td>
                <td>${row[2]}</td>
            `;
            dataTableBody.appendChild(tr);
        });
    }

    // Initial data load
    fetchReportData();
});
