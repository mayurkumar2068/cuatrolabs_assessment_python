-- Cuatro Labs - Slot Booking System
CREATE TABLE IF NOT EXISTS partners (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    partner_id INTEGER NOT NULL REFERENCES partners(id),
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    slot_start TIMESTAMP NOT NULL,
    slot_end TIMESTAMP NOT NULL,
    status VARCHAR(30) DEFAULT 'pending_payment' 
        CHECK (status IN ('confirmed', 'cancelled', 'completed', 'pending_payment')),
    assignment_status VARCHAR(30) DEFAULT 'pending_assignment'
        CHECK (assignment_status IN ('pending_assignment', 'assigned')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(partner_id, slot_start)
);

CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    payment_id VARCHAR(255) UNIQUE NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    status VARCHAR(30) NOT NULL 
        CHECK (status IN ('pending', 'completed', 'failed', 'refunded', 'partially_refunded')),
    gateway_event_id VARCHAR(255) UNIQUE,
    gateway_response JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS refunds (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_bookings_partner_slot ON bookings(partner_id, slot_start) WHERE status NOT IN ('cancelled');
CREATE INDEX IF NOT EXISTS idx_bookings_slot_status ON bookings(slot_start, status);
CREATE INDEX IF NOT EXISTS idx_partners_city_active ON partners(city) WHERE is_active = true;
CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_event_id ON payments(gateway_event_id) WHERE gateway_event_id IS NOT NULL;

INSERT INTO partners (name, city, is_active) VALUES
  ('Partner Mumbai 1', 'Mumbai', true),
  ('Partner Mumbai 2', 'Mumbai', true),
  ('Partner Mumbai 3', 'Mumbai', true),
  ('Partner Delhi 1', 'Delhi', true),
  ('Partner Delhi 2', 'Delhi', true),
  ('Partner Bangalore 1', 'Bangalore', true);

INSERT INTO customers (name, email, city) VALUES
  ('Customer A', 'a@test.com', 'Mumbai'),
  ('Customer B', 'b@test.com', 'Mumbai'),
  ('Customer C', 'c@test.com', 'Delhi');
