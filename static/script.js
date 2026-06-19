// ══════════════════════════════════════════════════════════════════
//  FRONTEND JAVASCRIPT — API Client & UI Logic
// ══════════════════════════════════════════════════════════════════

const API_BASE = 'http://localhost:5000/api';

// ──────────────────────────────────────────────────────────────────
// ALERT UTILITIES
// ──────────────────────────────────────────────────────────────────

function showAlert(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.getElementById('alertContainer').appendChild(alertDiv);
    setTimeout(() => alertDiv.remove(), 4000);
}

// ──────────────────────────────────────────────────────────────────
// LOAD SUBSCRIPTIONS
// ──────────────────────────────────────────────────────────────────

async function loadSubscriptions() {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE}/subscriptions`);
        const data = await response.json();

        if (data.status === 'error') {
            showAlert(data.message, 'danger');
            return;
        }

        const tbody = document.getElementById('subscriptionsTable');
        tbody.innerHTML = '';

        if (data.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="text-center text-muted">No subscriptions yet. Add one!</td></tr>';
            document.getElementById('grandTotal').innerHTML = '<strong>💸 Grand Total Yearly Spend: $0.00</strong>';
        } else {
            data.data.forEach(sub => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${sub.id}</td>
                    <td><strong>${sub.name}</strong></td>
                    <td>${sub.billing_cycle}</td>
                    <td><span class="badge ${sub.sub_type === 'streaming' ? 'bg-info' : 'bg-success'}">${sub.sub_type}</span></td>
                    <td>Rs. ${sub.cost.toFixed(2)}</td>
                    <td><strong>Rs. ${sub.yearly_cost.toFixed(2)}</strong></td>
                    <td>${sub.usage_rating}/10</td>
                    <td>${sub.renewal_date}</td>
                    <td>
                        <div class="action-buttons">
                            <button class="btn btn-sm btn-warning" onclick="editSubscription(${sub.id}, ${sub.cost}, ${sub.usage_rating})">✏️</button>
                            <button class="btn btn-sm btn-danger" onclick="deleteSubscription(${sub.id}, '${sub.name}')">🗑️</button>
                        </div>
                    </td>
                `;
                tbody.appendChild(row);
            });

            document.getElementById('grandTotal').innerHTML = 
                `<strong>💸 Grand Total Yearly Spend: Rs. ${data.grand_total.toFixed(2)}</strong>`;
        }

        showLoading(false);
    } catch (error) {
        showAlert('Error loading subscriptions: ' + error.message, 'danger');
        showLoading(false);
    }
}

// ──────────────────────────────────────────────────────────────────
// ADD SUBSCRIPTION
// ──────────────────────────────────────────────────────────────────

document.getElementById('addForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = {
        name: document.getElementById('name').value,
        cost: parseFloat(document.getElementById('cost').value),
        billing_cycle: document.getElementById('billing_cycle').value,
        sub_type: document.getElementById('sub_type').value,
        extra_field: document.getElementById('extra_field').value,
        usage_rating: parseInt(document.getElementById('usage_rating').value),
        renewal_date: document.getElementById('renewal_date').value
    };

    try {
        const response = await fetch(`${API_BASE}/subscriptions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (data.status === 'success') {
            showAlert(data.message, 'success');
            document.getElementById('addForm').reset();
            loadSubscriptions();
            // Switch to subscriptions tab
            document.getElementById('subscriptions-tab').click();
        } else {
            showAlert(data.message, 'danger');
        }
    } catch (error) {
        showAlert('Error adding subscription: ' + error.message, 'danger');
    }
});

// ──────────────────────────────────────────────────────────────────
// EDIT SUBSCRIPTION
// ──────────────────────────────────────────────────────────────────

function editSubscription(id, cost, rating) {
    document.getElementById('editId').value = id;
    document.getElementById('editCost').value = cost;
    document.getElementById('editRating').value = rating;
    new bootstrap.Modal(document.getElementById('editModal')).show();
}

async function saveEdit() {
    const id = document.getElementById('editId').value;
    const cost = parseFloat(document.getElementById('editCost').value);
    const rating = parseInt(document.getElementById('editRating').value);

    try {
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ cost, usage_rating: rating })
        });

        const data = await response.json();

        if (data.status === 'success') {
            showAlert('Subscription updated successfully', 'success');
            bootstrap.Modal.getInstance(document.getElementById('editModal')).hide();
            loadSubscriptions();
        } else {
            showAlert(data.message, 'danger');
        }
    } catch (error) {
        showAlert('Error updating subscription: ' + error.message, 'danger');
    }
}

// ──────────────────────────────────────────────────────────────────
// DELETE SUBSCRIPTION
// ──────────────────────────────────────────────────────────────────

function deleteSubscription(id, name) {
    if (confirm(`Are you sure you want to delete "${name}"?`)) {
        fetch(`${API_BASE}/subscriptions/${id}`, { method: 'DELETE' })
            .then(r => r.json())
            .then(data => {
                if (data.status === 'success') {
                    showAlert(data.message, 'success');
                    loadSubscriptions();
                } else {
                    showAlert(data.message, 'danger');
                }
            })
            .catch(e => showAlert('Error deleting subscription: ' + e.message, 'danger'));
    }
}

// ──────────────────────────────────────────────────────────────────
// ANALYTICS
// ──────────────────────────────────────────────────────────────────

async function loadAnalytics() {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE}/analytics/spend`);
        const data = await response.json();

        if (data.status === 'error') {
            showAlert(data.message, 'danger');
            showLoading(false);
            return;
        }

        // Yearly Cost Map
        let yearlyHtml = '<table class="table table-sm"><thead><tr><th>Subscription</th><th class="text-end">Yearly Cost</th></tr></thead><tbody>';
        Object.entries(data.yearly_map)
            .sort((a, b) => b[1] - a[1])
            .forEach(([name, cost]) => {
                yearlyHtml += `<tr><td>${name}</td><td class="text-end"><strong>Rs. ${cost.toFixed(2)}</strong></td></tr>`;
            });
        yearlyHtml += `</tbody><tr class="table-dark"><th>TOTAL</th><th class="text-end">Rs. ${data.total_yearly.toFixed(2)}</th></tr></table>`;
        document.getElementById('yearlyMapContainer').innerHTML = yearlyHtml;

        // Vampires
        let vampiresHtml = '';
        if (data.vampires.length === 0) {
            vampiresHtml = '<p class="text-success">✅ No vampires detected!</p>';
        } else {
            vampiresHtml = `<p><strong>${data.vampire_count} vampire(s) found</strong></p>`;
            data.vampires.forEach(v => {
                vampiresHtml += `
                    <div class="vampire-item">
                        <strong>${v.name}</strong><br>
                        💸 Rs. ${v.cost.toFixed(2)}/month = Rs. ${v.yearly.toFixed(2)}/year
                    </div>
                `;
            });
        }
        document.getElementById('vampiresContainer').innerHTML = vampiresHtml;

        // Best Value
        let bestHtml = '';
        if (data.best_value.length === 0) {
            bestHtml = '<p class="text-muted">No subscriptions to rank.</p>';
        } else {
            data.best_value.forEach((item, idx) => {
                bestHtml += `
                    <div class="best-value-item">
                        <strong>#${idx + 1} ${item.name}</strong><br>
                        💰 Rs. ${item.cost_per_use} per use-point | Rating: ${item.rating}/10 | Yearly: Rs. ${item.yearly_cost.toFixed(2)}
                    </div>
                `;
            });
        }
        document.getElementById('bestValueContainer').innerHTML = bestHtml;

        showLoading(false);
    } catch (error) {
        showAlert('Error loading analytics: ' + error.message, 'danger');
        showLoading(false);
    }
}

// ──────────────────────────────────────────────────────────────────
// SAVINGS SIMULATOR
// ──────────────────────────────────────────────────────────────────

document.getElementById('simulatorForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const target = parseFloat(document.getElementById('savingsTarget').value);

    try {
        const response = await fetch(`${API_BASE}/analytics/savings-simulator`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ target })
        });

        const data = await response.json();

        if (data.status === 'error') {
            showAlert(data.message, 'danger');
            return;
        }

        let resultsHtml = '';

        if (!data.found) {
            resultsHtml = `
                <div class="alert alert-warning">
                    <strong>⚠️ Target Not Reachable</strong><br>
                    Even cancelling all subscriptions saves only Rs. ${data.max_possible.toFixed(2)}/year,
                    which is less than your target of Rs. ${target.toFixed(2)}.
                </div>
            `;
        } else {
            resultsHtml = `
                <div class="alert alert-success">
                    <h5>✅ Cheapest Cancellation Plan Found!</h5>
                    <p>Cancel ${data.subscriptions_to_cancel.length} subscription(s):</p>
                    <ul>
            `;

            data.subscriptions_to_cancel.forEach(sub => {
                resultsHtml += `<li><strong>${sub.name}</strong> - saves Rs. ${sub.saves.toFixed(2)}/year</li>`;
            });

            resultsHtml += `
                    </ul>
                    <hr>
                    <p><strong>Total Annual Savings: Rs. ${data.total_savings.toFixed(2)}</strong></p>
                    <p>Your target was: Rs. ${target.toFixed(2)}</p>
            `;

            if (data.surplus > 0) {
                resultsHtml += `<p class="text-success">🎉 Bonus savings: Rs. ${data.surplus.toFixed(2)}</p>`;
            }

            resultsHtml += `</div>`;
        }

        document.getElementById('simulatorResultsContent').innerHTML = resultsHtml;
        document.getElementById('simulatorResults').classList.remove('d-none');
    } catch (error) {
        showAlert('Error running simulator: ' + error.message, 'danger');
    }
});

// ──────────────────────────────────────────────────────────────────
// REPORT GENERATION
// ──────────────────────────────────────────────────────────────────

async function loadReport() {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE}/analytics/report`);
        const data = await response.json();

        if (data.status === 'error') {
            showAlert(data.message, 'danger');
            showLoading(false);
            return;
        }

        let reportHtml = `
            <div class="card mt-3">
                <div class="card-header bg-info">
                    <h5 class="mb-0">📄 Financial Health Report</h5>
                </div>
                <div class="card-body">
                    <p><strong>Generated:</strong> ${new Date(data.timestamp).toLocaleString()}</p>
                    <p><strong>Subscriptions on Record:</strong> ${data.subscriptions}</p>
                    <p><strong>Total Yearly Spend:</strong> <span class="h5" style="color: #8b0000;">Rs. ${data.total_yearly.toFixed(2)}</span></p>
                    
                    <hr>
                    <h6>📋 Personalized Advice</h6>
                    <ul>
        `;

        data.advice.forEach(advice => {
            reportHtml += `<li>${advice}</li>`;
        });

        reportHtml += `
                    </ul>
                </div>
            </div>
        `;

        document.getElementById('reportContainer').innerHTML = reportHtml;
        showLoading(false);
    } catch (error) {
        showAlert('Error generating report: ' + error.message, 'danger');
        showLoading(false);
    }
}

// ──────────────────────────────────────────────────────────────────
// UPDATE EXTRA FIELD LABEL
// ──────────────────────────────────────────────────────────────────

function updateExtraField() {
    const type = document.getElementById('sub_type').value;
    const label = document.getElementById('extraFieldLabel');
    const input = document.getElementById('extra_field');

    if (type === 'streaming') {
        label.textContent = 'Content Rating (e.g., PG-13, R, All Ages)';
        input.placeholder = 'e.g., PG-13';
    } else if (type === 'utility') {
        label.textContent = 'Usage Unit (e.g., kWh, GB, Users)';
        input.placeholder = 'e.g., kWh';
    } else {
        label.textContent = 'Extra Info';
        input.placeholder = '';
    }
}

// ──────────────────────────────────────────────────────────────────
// UTILITY FUNCTIONS
// ──────────────────────────────────────────────────────────────────

function showLoading(show) {
    document.getElementById('loadingSpinner').classList.toggle('d-none', !show);
}

// ──────────────────────────────────────────────────────────────────
// INITIALIZE ON PAGE LOAD
// ──────────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    loadSubscriptions();
    loadAnalytics();

    // Refresh on tab change
    document.getElementById('analytics-tab').addEventListener('shown.bs.tab', loadAnalytics);
    document.getElementById('report-tab').addEventListener('shown.bs.tab', loadReport);
});
