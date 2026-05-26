# TeleSupport Hub 📡
Cloud-based Telecom Support Portal — Flask + AWS EC2 + Amazon RDS (MySQL)

---

## Project Structure

```
telesupport/
├── app.py                  # Flask backend (all routes)
├── schema.sql              # MySQL schema + sample data
├── requirements.txt        # Python dependencies
├── static/
│   └── css/
│       └── style.css       # Full stylesheet
└── templates/
    ├── base.html           # Shared layout + navbar
    ├── home.html           # Landing page
    ├── login.html          # Customer login
    ├── agent_login.html    # Agent login
    ├── register.html       # Customer registration
    ├── choose_category.html
    ├── raise_ticket.html
    ├── buy_service.html
    ├── customer_dashboard.html
    ├── admin_dashboard.html
    └── view_tickets.html
```

---

## Step 1 — RDS Database Setup

1. Go to **AWS Console → RDS → Create database**
2. Engine: **MySQL** | Template: **Free tier** (for testing)
3. DB instance identifier: `telesupport-db`
4. Master username: `admin` | Set a strong password
5. Under **Connectivity**, enable **Public access: Yes**
6. Create or select a **Security Group** that allows port **3306** inbound from your IP

Once created, copy the **Endpoint** (looks like `telesupport-db.xxxx.us-east-1.rds.amazonaws.com`)

### Connect via MySQL Workbench
- Hostname: `<your-rds-endpoint>`
- Port: `3306`
- Username: `admin`
- Password: `<your-password>`

Run `schema.sql` to create tables and insert sample data.

---

## Step 2 — Update app.py

Edit the `DB_CONFIG` block in `app.py`:

```python
DB_CONFIG = {
    'host': 'your-rds-endpoint.rds.amazonaws.com',
    'user': 'admin',
    'password': 'your_actual_password',
    'database': 'telesupport_db',
    'port': 3306
}
```

---

## Step 3 — EC2 Instance Setup

1. **Launch EC2**: Amazon Linux 2023 | t2.micro (free tier)
2. **Security Group inbound rules**:
   - SSH (22) — Your IP
   - HTTP (80) — Anywhere
   - Custom TCP (5000) — Anywhere (for Flask dev server)
3. **Download** the `.pem` key pair

### SSH into EC2
```bash
chmod 400 your-key.pem
ssh -i your-key.pem ec2-user@<your-ec2-public-ip>
```

---

## Step 4 — Deploy on EC2

```bash
# Update system
sudo yum update -y

# Install Python 3
sudo yum install python3 python3-pip git -y

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Clone your repo (or SCP files)
git clone https://github.com/your-username/telesupport.git
cd telesupport

# Install dependencies
pip install -r requirements.txt

# Run the app
python3 app.py
```

App runs at: `http://<your-ec2-public-ip>:5000`

---

## Demo Credentials

| Role     | Email                      | Password   |
|----------|----------------------------|------------|
| Agent    | agent@telesupport.com      | Agent@123  |
| Customer | rahul@example.com          | Test@123   |
| Customer | priya@example.com          | Test@123   |

---

## Pages / Routes

| URL                  | Description            |
|----------------------|------------------------|
| `/`                  | Home / Landing page    |
| `/login`             | Customer login         |
| `/register`          | Customer registration  |
| `/agent_login`       | Agent login            |
| `/customer_dashboard`| Customer portal        |
| `/choose_category`   | Support categories     |
| `/raise_ticket`      | Submit support ticket  |
| `/buy_service`       | Purchase service plan  |
| `/admin_dashboard`   | Admin overview         |
| `/view_tickets`      | Agent ticket manager   |
| `/logout`            | Clear session          |

---

## AWS Architecture

```
Internet
   │
   ▼
EC2 Instance (Flask App on port 5000)
   │
   ▼  (Private subnet / Security Group)
RDS MySQL (telesupport_db)
   │
   └── customers table
   └── purchases table
   └── tickets table
```

---

## CloudWatch Monitoring (Optional)

1. Go to **CloudWatch → Alarms → Create alarm**
2. Select metric: **EC2 → CPUUtilization** or **RDS → DatabaseConnections**
3. Set threshold (e.g., CPU > 80%)
4. Add SNS email notification

---

## Tables

### customers
| Column    | Type          |
|-----------|---------------|
| id        | INT PK AUTO   |
| name      | VARCHAR(100)  |
| mobile    | VARCHAR(15)   |
| email     | VARCHAR(100) UNIQUE |
| password  | VARCHAR(256)  |
| address   | TEXT          |
| created_at| TIMESTAMP     |

### purchases
| Column       | Type         |
|--------------|--------------|
| id           | INT PK AUTO  |
| customer_id  | INT FK       |
| service_name | VARCHAR(100) |
| purchase_date| TIMESTAMP    |

### tickets
| Column      | Type                        |
|-------------|-----------------------------|
| id          | INT PK AUTO                 |
| customer_id | INT FK                      |
| description | TEXT                        |
| plan_type   | VARCHAR(50)                 |
| priority    | ENUM(High, Medium, Low)     |
| status      | VARCHAR(20) default 'Open'  |
| date_raised | TIMESTAMP                   |
