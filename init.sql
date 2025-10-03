-- Database initialization script for AureliaHR
-- This script creates the database and initializes basic data

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS aureliahr_db;

-- Connect to the database
\c aureliahr_db;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create a simple function to update timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';


