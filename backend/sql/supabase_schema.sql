-- Supabase SQL Editor에서 실행하는 그린즈 AI 인증 검증 기본 스키마입니다.
-- Docker를 사용하지 않으므로 로컬 init.sql 대신 이 파일을 기준으로 테이블을 생성합니다.

CREATE TABLE IF NOT EXISTS certifications (
    cert_number VARCHAR PRIMARY KEY,
    issuer VARCHAR NOT NULL,
    cert_type VARCHAR NOT NULL,
    valid_from DATE NOT NULL,
    valid_until DATE NOT NULL,
    product_name VARCHAR NOT NULL,
    status VARCHAR NOT NULL DEFAULT 'VALID'
);

CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    cert_number VARCHAR REFERENCES certifications(cert_number) ON DELETE SET NULL,
    unit_price INT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_products_cert_number
    ON products(cert_number);
