document.addEventListener('DOMContentLoaded', function() {
    let topItemsChart, secondaryChart;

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
                datasets: [{ label: 'Total Issued', data: data.top_items.data, backgroundColor: 'rgba(54, 162, 235, 0.6)' }]
            },
            options: chartOptions('bar')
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

        // Determine chart data and type based on the active view
        let chartType, chartData, chartTitle;
        switch (activeView) {
            case 'ppe':
                chartType = 'pie';
                chartData = data.ppe_usage_in_dept;
                chartTitle = 'PPE Usage by Type';
                break;
            case 'employee':
                chartType = 'bar';
                chartData = data.employee_usage_in_dept;
                chartTitle = 'Top Employee Usage';
                break;
            default: // 'department'
                chartType = 'pie';
                chartData = data.department_usage;
                chartTitle = 'Usage by Department';
                break;
        }

        // Render the secondary chart
        document.getElementById('secondary-chart-title').textContent = chartTitle;
        const secondaryCtx = document.getElementById('secondary-chart').getContext('2d');
        if (secondaryChart) secondaryChart.destroy();
        secondaryChart = new Chart(secondaryCtx, {
            type: chartType,
            data: {
                labels: chartData.labels,
                datasets: [{
                    data: chartData.data,
                    backgroundColor: chartType === 'bar' ? 'rgba(75, 192, 192, 0.6)' : chartColors()
                }]
            },
            options: chartOptions(chartType)
        });
    }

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

    // --- Chart Helpers ---
    function chartColors() {
        return [
            'rgba(255, 99, 132, 0.6)', 'rgba(54, 162, 235, 0.6)',
            'rgba(255, 206, 86, 0.6)', 'rgba(75, 192, 192, 0.6)',
            'rgba(153, 102, 255, 0.6)', 'rgba(255, 159, 64, 0.6)'
        ];
    }

    function chartOptions(type) {
        const options = {
            responsive: true,
            plugins: { legend: { position: 'top' } }
        };
        if (type === 'bar') {
            options.scales = { y: { beginAtZero: true } };
            options.plugins.legend.display = false;
        }
        return options;
    }

    // --- Initial Load ---
    populateFilters();
    updateDashboard();
});
