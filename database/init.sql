CREATE TABLE IF NOT EXISTS files (
    id UUID PRIMARY KEY,
    original_name VARCHAR(255) NOT NULL,
    stored_name VARCHAR(255) NOT NULL,
    upload_time TIMESTAMP NOT NULL,
    expiry_time TIMESTAMP NOT NULL,
    download_count INTEGER DEFAULT 0
);
