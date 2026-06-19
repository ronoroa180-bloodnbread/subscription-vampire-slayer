"""
╔══════════════════════════════════════════════════════════════════╗
║          THE SUBSCRIPTION VAMPIRE SLAYER — BACKEND API           ║
║        REST API for tracking and managing subscriptions          ║
╚══════════════════════════════════════════════════════════════════╝
"""

import sqlite3
import os
import json
from datetime import datetime, date
from flask import Flask, request, jsonify
from flask_cors import CORS

# ══════════════════════════════════════════════════════════════════
#  APP SETUP
# ══════════════════════════════════════════════════════════════════

app = Flask(__name__)
CORS(app)

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), 'subscriptions.db')

# ══════════════════════════════════════════════════════════════════
#  CUSTOM EXCEPTIONS & OOP CLASSES
# ══════════════════════════════════════════════════════════════════

class PastRenewalError(Exception):
    """Raised when renewal date is in the past."""
    pass


class Subscription:
    """Base subscription class."""
    def __init__(self, name, cost, billing_cycle, usage_rating):
        self.name = name
        self.cost = cost
        self.billing_cycle = billing_cycle
        self.usage_rating = usage_rating

    def yearly_cost(self):
        if self.billing_cycle == "monthly":
            return self.cost * 12
        return self.cost

    def cost_per_use(self):
        rating = self.usage_rating if self.usage_rating > 0 else 1
        return self.yearly_cost() / rating


class StreamingSubscription(Subscription):
    """Streaming service with 5% tax buffer."""
    TAX_BUFFER = 1.05

    def yearly_cost(self):
        base = super().yearly_cost()
        return round(base * self.TAX_BUFFER, 2)


class UtilitySubscription(Subscription):
    """Utility service capped at $999.99."""
    YEARLY_CAP = 999.99

    def yearly_cost(self):
        base = super().yearly_cost()
        return min(round(base, 2), self.YEARLY_CAP)


# ══════════════════════════════════════════════════════════════════
#  DATABASE HELPERS
# ══════════════════════════════════════════════════════════════════

def init_db():
    """Initialize database and create table if needed."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    UNIQUE NOT NULL,
            cost          REAL    NOT NULL,
            billing_cycle TEXT    NOT NULL,
            renewal_date  TEXT    NOT NULL,
            usage_rating  INTEGER NOT NULL,
            sub_type      TEXT    NOT NULL,
            extra_field   TEXT
        )
    """)
    conn.commit()
    conn.close()


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def build_obj(row):
    """Factory to create correct OOP object from DB row."""
    kwargs = {
        'name': row['name'],
        'cost': row['cost'],
        'billing_cycle': row['billing_cycle'],
        'usage_rating': row['usage_rating']
    }
    if row['sub_type'] == 'streaming':
        return StreamingSubscription(**kwargs)
    return UtilitySubscription(**kwargs)


def yearly_cost_for_row(row):
    """Get polymorphic yearly cost."""
    return build_obj(row).yearly_cost()


# ══════════════════════════════════════════════════════════════════
#  API ROUTES — CRUD OPERATIONS
# ══════════════════════════════════════════════════════════════════

@app.route('/api/subscriptions', methods=['GET'])
def get_subscriptions():
    """Fetch all subscriptions."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subscriptions ORDER BY name")
        rows = cursor.fetchall()
        conn.close()

        subscriptions = []
        grand_total = 0.0
        for row in rows:
            yearly = yearly_cost_for_row(row)
            grand_total += yearly
            subscriptions.append({
                'id': row['id'],
                'name': row['name'],
                'cost': row['cost'],
                'billing_cycle': row['billing_cycle'],
                'renewal_date': row['renewal_date'],
                'usage_rating': row['usage_rating'],
                'sub_type': row['sub_type'],
                'extra_field': row['extra_field'],
                'yearly_cost': yearly,
                'currency': '₹'
            })

        return jsonify({
            'status': 'success',
            'data': subscriptions,
            'grand_total': round(grand_total, 2)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/subscriptions', methods=['POST'])
def add_subscription():
    """Add a new subscription."""
    try:
        data = request.get_json()
        
        # Validate renewal date
        renewal_date = data.get('renewal_date')
        renewal_dt = datetime.strptime(renewal_date, "%Y-%m-%d").date()
        if renewal_dt < date.today():
            return jsonify({
                'status': 'error',
                'message': f"Renewal date '{renewal_date}' is in the past"
            }), 400

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO subscriptions
            (name, cost, billing_cycle, renewal_date, usage_rating, sub_type, extra_field)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('name'),
            data.get('cost'),
            data.get('billing_cycle'),
            renewal_date,
            data.get('usage_rating'),
            data.get('sub_type'),
            data.get('extra_field', '')
        ))
        conn.commit()
        
        new_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'status': 'success',
            'message': f"'{data.get('name')}' added successfully",
            'id': new_id
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            'status': 'error',
            'message': f"Subscription name '{data.get('name')}' already exists"
        }), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/subscriptions/<int:sub_id>', methods=['PUT'])
def update_subscription(sub_id):
    """Update a subscription."""
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE subscriptions 
            SET cost = ?, usage_rating = ?
            WHERE id = ?
        """, (data.get('cost'), data.get('usage_rating'), sub_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Subscription not found'}), 404
        
        conn.commit()
        conn.close()

        return jsonify({'status': 'success', 'message': 'Subscription updated'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/subscriptions/<int:sub_id>', methods=['DELETE'])
def delete_subscription(sub_id):
    """Delete a subscription."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM subscriptions WHERE id = ?", (sub_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Subscription not found'}), 404
        
        cursor.execute("DELETE FROM subscriptions WHERE id = ?", (sub_id,))
        conn.commit()
        conn.close()

        return jsonify({'status': 'success', 'message': f"'{row['name']}' has been deleted"})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ══════════════════════════════════════════════════════════════════
#  API ROUTES — ANALYTICS
# ══════════════════════════════════════════════════════════════════

@app.route('/api/analytics/spend', methods=['GET'])
def analyze_spend():
    """Analytics: yearly costs, vampires, and best value."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subscriptions")
        rows = cursor.fetchall()
        conn.close()

        # Dictionary Comprehension: yearly cost map
        yearly_map = {
            row['name']: yearly_cost_for_row(row)
            for row in rows
        }

        # List Comprehension: find vampires
        vampires = [
            {
                'id': r['id'],
                'name': r['name'],
                'cost': r['cost'],
                'yearly': r['cost'] * 12
            }
            for r in rows
            if r['billing_cycle'] == 'monthly' and r['cost'] > 20.0
        ]

        # Lambda + sorted: best value (top 3)
        objects = [build_obj(row) for row in rows]
        ranked = sorted(objects, key=lambda obj: obj.cost_per_use())
        best_value = []
        
        for obj in ranked[:3]:
            cost_per_use = obj.cost_per_use()
            best_value.append({
                'name': obj.name,
                'yearly_cost': obj.yearly_cost(),
                'rating': obj.usage_rating,
                'cost_per_use': round(cost_per_use, 2)
            })

        return jsonify({
            'status': 'success',
            'yearly_map': yearly_map,
            'total_yearly': round(sum(yearly_map.values()), 2),
            'vampires': vampires,
            'vampire_count': len(vampires),
            'best_value': best_value
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/analytics/savings-simulator', methods=['POST'])
def savings_simulator():
    """Recursive backtracking to find cheapest cancellation combo."""
    try:
        data = request.get_json()
        target = data.get('target')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subscriptions")
        rows = cursor.fetchall()
        conn.close()

        items = [
            {'id': r['id'], 'name': r['name'], 'cost': yearly_cost_for_row(r)}
            for r in rows
        ]

        best_solution = {'ids': None, 'names': None, 'total': None}

        def backtrack(index, chosen_ids, chosen_names, savings_so_far):
            if savings_so_far >= target:
                current_count = len(chosen_ids)
                if best_solution['ids'] is None:
                    better = True
                else:
                    prev_count = len(best_solution['ids'])
                    if current_count < prev_count:
                        better = True
                    elif (current_count == prev_count and 
                          savings_so_far < best_solution['total']):
                        better = True
                    else:
                        better = False

                if better:
                    best_solution['ids'] = list(chosen_ids)
                    best_solution['names'] = list(chosen_names)
                    best_solution['total'] = savings_so_far
                return

            if index >= len(items):
                return

            remaining = sum(items[j]['cost'] for j in range(index, len(items)))
            if savings_so_far + remaining < target:
                return

            item = items[index]
            chosen_ids.append(item['id'])
            chosen_names.append(item['name'])
            backtrack(index + 1, chosen_ids, chosen_names, 
                     savings_so_far + item['cost'])
            chosen_ids.pop()
            chosen_names.pop()

            backtrack(index + 1, chosen_ids, chosen_names, savings_so_far)

        backtrack(0, [], [], 0.0)

        if best_solution['ids'] is None:
            total_possible = sum(item['cost'] for item in items)
            return jsonify({
                'status': 'success',
                'found': False,
                'message': f"Even cancelling all saves only ${total_possible:.2f}",
                'max_possible': round(total_possible, 2)
            })
        else:
            details = []
            for sid, sname in zip(best_solution['ids'], best_solution['names']):
                cost = next(it['cost'] for it in items if it['id'] == sid)
                details.append({'id': sid, 'name': sname, 'saves': round(cost, 2)})

            return jsonify({
                'status': 'success',
                'found': True,
                'subscriptions_to_cancel': details,
                'total_savings': round(best_solution['total'], 2),
                'surplus': round(best_solution['total'] - target, 2)
            })

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/analytics/report', methods=['GET'])
def generate_report():
    """Generate financial health report data."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subscriptions ORDER BY name")
        rows = cursor.fetchall()
        conn.close()

        yearly_costs = {row['name']: yearly_cost_for_row(row) for row in rows}
        grand_total = sum(yearly_costs.values())

        # Find vampires
        vampires = [r for r in rows if r['billing_cycle'] == 'monthly' and r['cost'] > 20.0]
        
        # Find low-rated
        low_rated = [r for r in rows if r['usage_rating'] <= 4]
        
        # Find best value
        objects = [build_obj(row) for row in rows]
        best = min(objects, key=lambda o: o.cost_per_use()) if objects else None

        advice = []
        if grand_total > 500:
            advice.append(f"⚠️  Your annual spend of ${grand_total:.2f} exceeds $500. Consider cancelling low-rated subscriptions.")
            for r in low_rated:
                advice.append(f"  • {r['name']} (rating {r['usage_rating']}/10) saves ${yearly_costs[r['name']]:.2f}/year")
        
        if vampires:
            advice.append(f"🧛 {len(vampires)} vampire(s) detected (monthly > $20):")
            for v in vampires:
                advice.append(f"  • {v['name']}: ${v['cost']:.2f}/month = ${v['cost'] * 12:.2f}/year")
        
        if best:
            advice.append(f"🏆 Best value: '{best.name}' at ${best.cost_per_use():.2f} per use-point. Keep it!")

        return jsonify({
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'subscriptions': len(rows),
            'total_yearly': round(grand_total, 2),
            'advice': advice if advice else ["✅ Your portfolio looks healthy!"]
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    init_db()
    print("🧛  THE SUBSCRIPTION VAMPIRE SLAYER — Backend API")
    print("📡  Starting server on http://localhost:5000")
    print("🌐  Frontend available at http://localhost:5000/static/index.html\n")
    app.run(debug=True, port=5000)
