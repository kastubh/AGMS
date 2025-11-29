/**
 * HarvestHub - Dashboard JavaScript Utilities
 * Chart.js configuration and helper functions
 */

// ========================================
// Chart.js Default Configuration
// ========================================
const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            display: true,
            position: 'bottom',
            labels: {
                padding: 15,
                font: {
                    family: 'Inter, sans-serif',
                    size: 12
                }
            }
        },
        tooltip: {
            backgroundColor: 'rgba(0, 0, 0, 0.8)',
            padding: 12,
            cornerRadius: 8,
            titleFont: {
                size: 14,
                weight: 'bold'
            },
            bodyFont: {
                size: 13
            }
        }
    },
    animation: {
        duration: 800,
        easing: 'easeInOutQuart'
    }
};

// ========================================
// Color Palette
// ========================================
const colors = {
    primary: '#28a745',
    secondary: '#20c997',
    accent: '#fd7e14',
    info: '#17a2b8',
    warning: '#ffc107',
    danger: '#dc3545',
    success: '#28a745',

    // Chart colors
    chartColors: [
        '#28a745', '#fd7e14', '#17a2b8', '#ffc107',
        '#20c997', '#6f42c1', '#e83e8c', '#007bff'
    ],

    chartBackgrounds: [
        'rgba(40, 167, 69, 0.2)',
        'rgba(253, 126, 20, 0.2)',
        'rgba(23, 162, 184, 0.2)',
        'rgba(255, 193, 7, 0.2)',
        'rgba(32, 201, 151, 0.2)',
        'rgba(111, 66, 193, 0.2)',
        'rgba(232, 62, 140, 0.2)',
        'rgba(0, 123, 255, 0.2)'
    ]
};

// ========================================
// Chart Creation Helpers
// ========================================

/**
 * Create a line chart
 */
function createLineChart(canvasId, labels, datasets, options = {}) {
    const ctx = document.getElementById(canvasId).getContext('2d');

    const config = {
        type: 'line',
        data: {
            labels: labels,
            datasets: datasets.map((dataset, index) => ({
                ...dataset,
                borderColor: dataset.borderColor || colors.chartColors[index],
                backgroundColor: dataset.backgroundColor || colors.chartBackgrounds[index],
                borderWidth: 3,
                tension: 0.4,
                fill: dataset.fill !== undefined ? dataset.fill : true,
                pointRadius: 4,
                pointHoverRadius: 6,
                pointBackgroundColor: '#fff',
                pointBorderWidth: 2
            }))
        },
        options: {
            ...chartDefaults,
            ...options,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        font: {
                            size: 11
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        font: {
                            size: 11
                        }
                    }
                }
            }
        }
    };

    return new Chart(ctx, config);
}

/**
 * Create a bar chart
 */
function createBarChart(canvasId, labels, datasets, options = {}) {
    const ctx = document.getElementById(canvasId).getContext('2d');

    const config = {
        type: 'bar',
        data: {
            labels: labels,
            datasets: datasets.map((dataset, index) => ({
                ...dataset,
                backgroundColor: dataset.backgroundColor || colors.chartColors[index],
                borderColor: dataset.borderColor || colors.chartColors[index],
                borderWidth: 2,
                borderRadius: 8
            }))
        },
        options: {
            ...chartDefaults,
            ...options,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    };

    return new Chart(ctx, config);
}

/**
 * Create a pie/doughnut chart
 */
function createPieChart(canvasId, labels, data, options = {}, isDoughnut = false) {
    const ctx = document.getElementById(canvasId).getContext('2d');

    const config = {
        type: isDoughnut ? 'doughnut' : 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors.chartColors,
                borderColor: '#fff',
                borderWidth: 3
            }]
        },
        options: {
            ...chartDefaults,
            ...options,
            cutout: isDoughnut ? '60%' : '0%'
        }
    };

    return new Chart(ctx, config);
}

/**
 * Create a doughnut chart
 */
function createDoughnutChart(canvasId, labels, data, options = {}) {
    return createPieChart(canvasId, labels, data, options, true);
}

// ========================================
// Data Fetching Helpers
// ========================================

/**
 * Fetch data from API with authorization
 */
async function fetchData(endpoint) {
    const token = localStorage.getItem('access_token');

    try {
        const response = await fetch(endpoint, {
            headers: {
                'Authorization': 'Bearer ' + token,
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error fetching data:', error);
        return null;
    }
}

/**
 * Show loading state
 */
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '<div class="loading-spinner" style="margin: 2rem auto;"></div>';
    }
}

/**
 * Hide loading state
 */
function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '';
    }
}

// ========================================
// Utility Functions
// ========================================

/**
 * Format currency in INR
 */
function formatCurrency(amount) {
    return '₹' + parseFloat(amount).toLocaleString('en-IN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return parseFloat(num).toLocaleString('en-IN');
}

/**
 * Get month name from number
 */
function getMonthName(monthNum) {
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return months[monthNum - 1] || '';
}

/**
 * Generate last N months labels
 */
function getLastNMonths(n) {
    const months = [];
    const now = new Date();

    for (let i = n - 1; i >= 0; i--) {
        const date = new Date(now.getFullYear(), now.getMonth() - i, 1);
        months.push(getMonthName(date.getMonth() + 1) + ' ' + date.getFullYear());
    }

    return months;
}

/**
 * Get crop image URL from mapping
 */
async function getCropImage(cropName) {
    try {
        const response = await fetch('/static/crop_images.json');
        const imageMap = await response.json();

        const normalizedName = cropName.toLowerCase().trim();

        // Check all categories
        for (const category in imageMap) {
            if (category !== 'default' && imageMap[category][normalizedName]) {
                return imageMap[category][normalizedName];
            }
        }

        return imageMap.default;
    } catch (error) {
        console.error('Error loading crop images:', error);
        return 'https://images.unsplash.com/photo-1597362925123-77861d3fbac7?w=300&h=300&fit=crop';
    }
}

/**
 * Load crop images for all crop cards
 */
async function loadCropImages() {
    // Load the crop images mapping
    let imageMap;
    try {
        const response = await fetch('/crop_images.json');
        imageMap = await response.json();
    } catch (error) {
        console.error('Error loading crop image mapping:', error);
        return;
    }

    // Apply images to all crop cards
    document.querySelectorAll('[data-crop-name]').forEach(async element => {
        const cropName = element.getAttribute('data-crop-name').toLowerCase().trim();
        let imageUrl = imageMap.default;

        // Search in all categories
        for (const category in imageMap) {
            if (category !== 'default' && imageMap[category][cropName]) {
                imageUrl = imageMap[category][cropName];
                break;
            }
        }

        // Set the image
        const img = element.querySelector('.crop-image');
        if (img) {
            img.src = imageUrl;
            img.alt = cropName;
        }
    });
}

/**
 * Animate counting numbers
 */
function animateValue(elementId, start, end, duration) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const range = end - start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(duration / range));
    let current = start;

    const timer = setInterval(() => {
        current += increment;
        element.textContent = formatNumber(current);

        if (current === end) {
            clearInterval(timer);
        }
    }, stepTime);
}

// ========================================
// Export for use in dashboard pages
// ========================================
window.ChartUtils = {
    createLineChart,
    createBarChart,
    createPieChart,
    createDoughnutChart,
    fetchData,
    showLoading,
    hideLoading,
    formatCurrency,
    formatNumber,
    getMonthName,
    getLastNMonths,
    getCropImage,
    loadCropImages,
    animateValue,
    colors
};
