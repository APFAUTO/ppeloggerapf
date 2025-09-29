document.addEventListener('DOMContentLoaded', function() {
    let topItemsChart, secondaryChartBar, secondaryChartPie;
    let currentChartType = 'bar';

    const filterBtn = document.getElementById('filter-btn');
    const resetBtn = document.getElementById('reset-btn');
    const deptFilter = document.getElementById('department-filter');
    const ppeFilter = document.getElementById('ppe-item-filter');

    // --- Populate Filters ---
    async function populateFilters() {
        const deptResponse = await fetch('/api/departments');
        const departments = await deptResponse.json();
        departments.forEach(dept => {
            const option = document.createElement('option');
            option.value = dept.id;
            option.textContent = dept.name;
            deptFilter.appendChild(option);
        });

        const ppeResponse = await fetch('/api/ppe_items');
        const ppeItems = await ppeResponse.json();
        ppeItems.forEach(item => {
            const option = document.createElement('option');
            option.value = item.id;
            option.textContent = item.name;
            ppeFilter.appendChild(option);
        });
    }

    // --- Main Update Function ---
    async function updateDashboard() {
        const departmentId = deptFilter.value;
        const params = new URLSearchParams({
            start_date: document.getElementById('start-date').value,
            end_date: document.getElementById('end-date').value,
            department_id: departmentId,
            ppe_item_id: ppeFilter.value
        });

        const response = await fetch(`/api/dashboard-summary?${params.toString()}`);
        const data = await response.json();

        // Update KPIs
        document.getElementById('total-units').textContent = data.kpis.total_units;
        document.getElementById('employees-served').textContent = data.kpis.employees_served;
        document.getElementById('departments-served').textContent = data.kpis.departments_served;

        // Render Top Items Chart
        const topItemsCtx = document.getElementById('top-items-chart').getContext('2d');
        if (topItemsChart) topItemsChart.destroy();
        topItemsChart = new Chart(topItemsCtx, {
            type: 'bar',
            data: {
                labels: data.top_items.labels,
                datasets: [{ label: 'Total Issued', data: data.top_items.data, backgroundColor: 'rgba(13, 110, 253, 0.6)' }]
            },
            options: chartConfigs.bar.options
        });

        // --- Secondary Chart Logic ---
        const ppeViewBtn = document.querySelector('[data-view="ppe"]');
        const empViewBtn = document.querySelector('[data-view="employee"]');
        const activeViewBtn = document.querySelector('.chart-view-btn.active');
        let activeView = activeViewBtn ? activeViewBtn.dataset.view : 'department';

        // Enable/disable and manage view state
        ppeViewBtn.disabled = !departmentId;
        empViewBtn.disabled = !departmentId;
        if (!departmentId && activeView !== 'department') {
            document.querySelector('.chart-view-btn.active').classList.remove('active');
            document.querySelector('[data-view="department"]').classList.add('active');
            activeView = 'department';
        }

        // Determine chart data based on the active view
        let chartData, chartTitle;
        switch (activeView) {
            case 'ppe':
                chartData = data.ppe_usage_in_dept;
                chartTitle = 'PPE Usage by Type';
                break;
            case 'employee':
                chartData = data.employee_usage_in_dept;
                chartTitle = 'Top Employee Usage';
                break;
            default: // 'department'
                chartData = data.department_usage;
                chartTitle = 'Usage by Department';
                break;
        }

        // Render the secondary charts (both bar and pie) side-by-side
        document.getElementById('secondary-chart-title').textContent = chartTitle;

        // BAR chart
        const barCtx = document.getElementById('secondary-chart-bar').getContext('2d');
        if (secondaryChartBar) secondaryChartBar.destroy();
        secondaryChartBar = new Chart(barCtx, {
            type: 'bar',
            data: {
                labels: chartData.labels,
                datasets: [{
                    label: chartTitle,
                    data: chartData.data,
                    backgroundColor: 'rgba(13, 110, 253, 0.6)',
                    borderColor: 'rgba(13, 110, 253, 1)',
                    borderWidth: 1
                }]
            },
            options: chartConfigs.bar.options
        });

        // PIE chart
        const pieCtx = document.getElementById('secondary-chart-pie').getContext('2d');
        if (secondaryChartPie) secondaryChartPie.destroy();
        secondaryChartPie = new Chart(pieCtx, {
            type: 'pie',
            data: {
                labels: chartData.labels,
                datasets: [{
                    data: chartData.data,
                    backgroundColor: [
                        '#0d6efd', '#198754', '#ffc107', '#dc3545', '#6610f2',
                        '#0dcaf0', '#6c757d', '#20c997', '#fd7e14', '#adb5bd'
                    ],
                    borderColor: 'white',
                    borderWidth: 1
                }]
            },
            options: chartConfigs.pie.options
        });
    }

    // --- Chart Type Configuration ---
    const chartConfigs = {
        bar: {
            type: 'bar',
            options: {
                indexAxis: 'y',
                scales: {
                    x: {
                        beginAtZero: true
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        },
        pie: {
            type: 'pie',
            options: {
                plugins: {
                    legend: {
                        position: 'right'
                    }
                }
            }
        }
    };

    // --- Event Listeners ---
    filterBtn.addEventListener('click', updateDashboard);

    resetBtn.addEventListener('click', () => {
        document.getElementById('start-date').value = '';
        document.getElementById('end-date').value = '';
        deptFilter.value = '';
        ppeFilter.value = '';
        updateDashboard();
    });

    document.querySelectorAll('.chart-view-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            if (e.target.disabled || e.target.classList.contains('active')) return;
            document.querySelector('.chart-view-btn.active').classList.remove('active');
            e.target.classList.add('active');
            updateDashboard();
        });
    });

    document.querySelectorAll('.chart-type-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.chart-type-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            currentChartType = this.dataset.type;
            updateDashboard();
        });
    });

    // --- Initial Load ---
    populateFilters();
    updateDashboard();
});
