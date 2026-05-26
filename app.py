from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import hashlib

app = Flask(__name__)
app.secret_key = 'telesupport_secret_key_2024'

# ─── Database Configuration ───────────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'telesupport_db',
    'port': 3306
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('home.html')

# ── Customer Login ────────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = hash_password(request.form['password'])
        try:
            conn   = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM customers WHERE email=%s AND password=%s",
                (email, password)
            )
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            if user:
                session['customer_id']   = user['id']
                session['customer_name'] = user['name']
                return redirect(url_for('customer_dashboard'))
            else:
                flash('Invalid email or password.', 'danger')
        except Exception as e:
            flash(f'Database error: {e}', 'danger')
    return render_template('login.html')

# ── Agent Login ───────────────────────────────────────────────────────────────
@app.route('/agent_login', methods=['GET', 'POST'])
def agent_login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        # Hardcoded agent credentials (in production use an agents table)
        if email == 'agent@telesupport.com' and password == 'Agent@123':
            session['agent'] = True
            session['agent_email'] = email
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid agent credentials.', 'danger')
    return render_template('agent_login.html')

# ── Customer Registration ─────────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name']
        mobile   = request.form['mobile']
        email    = request.form['email']
        password = hash_password(request.form['password'])
        address  = request.form['address']
        try:
            conn   = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO customers (name, mobile, email, password, address) VALUES (%s,%s,%s,%s,%s)",
                (name, mobile, email, password, address)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Email already registered.', 'danger')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('register.html')

# ── Choose Category ───────────────────────────────────────────────────────────
@app.route('/choose_category')
def choose_category():
    if 'customer_id' not in session:
        return redirect(url_for('login'))
    return render_template('choose_category.html')

# ── Customer Dashboard ────────────────────────────────────────────────────────
@app.route('/customer_dashboard')
def customer_dashboard():
    if 'customer_id' not in session:
        return redirect(url_for('login'))
    cid = session['customer_id']
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers WHERE id=%s", (cid,))
        customer = cursor.fetchone()
        cursor.execute(
            "SELECT * FROM purchases WHERE customer_id=%s ORDER BY purchase_date DESC",
            (cid,)
        )
        purchases = cursor.fetchall()
        cursor.execute(
            "SELECT * FROM tickets WHERE customer_id=%s ORDER BY date_raised DESC",
            (cid,)
        )
        tickets = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('customer_dashboard.html',
                               customer=customer,
                               purchases=purchases,
                               tickets=tickets)
    except Exception as e:
        flash(f'Error loading dashboard: {e}', 'danger')
        return redirect(url_for('home'))

# ── Raise Ticket ──────────────────────────────────────────────────────────────
@app.route('/raise_ticket', methods=['GET', 'POST'])
def raise_ticket():
    if 'customer_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        cid         = session['customer_id']
        description = request.form['description']
        plan_type   = request.form['plan_type']
        priority    = request.form['priority']
        try:
            conn   = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tickets (customer_id, description, plan_type, priority) VALUES (%s,%s,%s,%s)",
                (cid, description, plan_type, priority)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash('Ticket raised successfully!', 'success')
            return redirect(url_for('customer_dashboard'))
        except Exception as e:
            flash(f'Error raising ticket: {e}', 'danger')
    return render_template('raise_ticket.html')

# ── Buy a Service ─────────────────────────────────────────────────────────────
@app.route('/buy_service', methods=['GET', 'POST'])
def buy_service():
    if 'customer_id' not in session:
        return redirect(url_for('login'))
    services = [
        'Basic Plan - ₹199/month',
        'Standard Plan - ₹399/month',
        'Premium Plan - ₹699/month',
        'Enterprise Plan - ₹1299/month',
        'International Roaming - ₹499/month',
        'Data Booster 5GB - ₹99',
    ]
    if request.method == 'POST':
        cid          = session['customer_id']
        service_name = request.form['service_name']
        try:
            conn   = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO purchases (customer_id, service_name) VALUES (%s,%s)",
                (cid, service_name)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash(f'"{service_name}" purchased successfully!', 'success')
            return redirect(url_for('customer_dashboard'))
        except Exception as e:
            flash(f'Error purchasing service: {e}', 'danger')
    return render_template('buy_service.html', services=services)

# ── View Tickets (Agent) ──────────────────────────────────────────────────────
@app.route('/view_tickets', methods=['GET', 'POST'])
def view_tickets():
    if 'agent' not in session:
        return redirect(url_for('agent_login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.*, c.name AS customer_name, c.email AS customer_email, c.mobile
            FROM tickets t
            JOIN customers c ON t.customer_id = c.id
            ORDER BY t.date_raised DESC
        """)
        tickets = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('view_tickets.html', tickets=tickets)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return redirect(url_for('admin_dashboard'))

# ── Update Ticket Status (Agent) ──────────────────────────────────────────────
@app.route('/update_ticket/<int:ticket_id>', methods=['POST'])
def update_ticket(ticket_id):
    if 'agent' not in session:
        return redirect(url_for('agent_login'))
    new_status = request.form['status']
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tickets SET status=%s WHERE id=%s", (new_status, ticket_id))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Ticket status updated.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('view_tickets'))

# ── Admin Dashboard ───────────────────────────────────────────────────────────
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'agent' not in session:
        return redirect(url_for('agent_login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total FROM customers")
        total_customers = cursor.fetchone()['total']
        cursor.execute("SELECT COUNT(*) AS total FROM tickets")
        total_tickets = cursor.fetchone()['total']
        cursor.execute("SELECT COUNT(*) AS total FROM tickets WHERE status='Open'")
        open_tickets = cursor.fetchone()['total']
        cursor.execute("SELECT COUNT(*) AS total FROM purchases")
        total_purchases = cursor.fetchone()['total']
        cursor.execute("""
            SELECT t.*, c.name AS customer_name
            FROM tickets t JOIN customers c ON t.customer_id=c.id
            ORDER BY t.date_raised DESC LIMIT 5
        """)
        recent_tickets = cursor.fetchall()
        cursor.execute("SELECT * FROM customers ORDER BY id DESC LIMIT 5")
        recent_customers = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('admin_dashboard.html',
                               total_customers=total_customers,
                               total_tickets=total_tickets,
                               open_tickets=open_tickets,
                               total_purchases=total_purchases,
                               recent_tickets=recent_tickets,
                               recent_customers=recent_customers)
    except Exception as e:
        flash(f'Error loading dashboard: {e}', 'danger')
        return render_template('admin_dashboard.html',
                               total_customers=0, total_tickets=0,
                               open_tickets=0, total_purchases=0,
                               recent_tickets=[], recent_customers=[])

# ── Logout ────────────────────────────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
