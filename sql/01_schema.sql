USE saas_analytics;

CREATE TABLE users (
    user_id INT PRIMARY KEY,
    signup_date DATE NOT NULL,
    acquisition_channel VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    company_size VARCHAR(30) NOT NULL
);

CREATE TABLE subscriptions (
    subscription_id INT PRIMARY KEY,
    user_id INT NOT NULL,
    plan_name VARCHAR(30) NOT NULL,          -- Starter, Pro, Enterprise
    monthly_price DECIMAL(10, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NULL,                      -- NULL means currently active
    status VARCHAR(20) NOT NULL,             -- active, canceled, upgraded
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX idx_sub_user_dates (user_id, start_date, end_date)
);

CREATE TABLE payments (
    payment_id INT PRIMARY KEY,
    subscription_id INT NOT NULL,
    user_id INT NOT NULL,
    payment_date DATE NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL,     -- paid, failed, refunded
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(subscription_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX idx_pay_date_status (payment_date, payment_status)
);

CREATE TABLE events (
    event_id BIGINT PRIMARY KEY,
    user_id INT NOT NULL,
    event_name VARCHAR(50) NOT NULL,         -- login, feature_used, export_report, invite_teammate
    event_timestamp DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX idx_events_user_time (user_id, event_timestamp)
);