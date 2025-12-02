-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable full-text search for Spanish
CREATE EXTENSION IF NOT EXISTS unaccent;

-- Create custom text search configuration for Spanish
DROP TEXT SEARCH CONFIGURATION IF EXISTS spanish_unaccent CASCADE;
CREATE TEXT SEARCH CONFIGURATION spanish_unaccent (COPY = spanish);
ALTER TEXT SEARCH CONFIGURATION spanish_unaccent
    ALTER MAPPING FOR hword, hword_part, word WITH unaccent, spanish_stem;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE aula_db TO aula_user;