-- Database indexes for performance optimization
-- Run this migration to add indexes for frequently queried columns

-- Indexes for slang_terms table
CREATE INDEX IF NOT EXISTS idx_slang_terms_word ON slang_terms(word);
CREATE INDEX IF NOT EXISTS idx_slang_terms_category ON slang_terms(category);
CREATE INDEX IF NOT EXISTS idx_slang_terms_is_pg13 ON slang_terms(is_pg13_approved);
CREATE INDEX IF NOT EXISTS idx_slang_terms_created_at ON slang_terms(created_at);

-- Indexes for songs table
CREATE INDEX IF NOT EXISTS idx_songs_title ON songs(title);
CREATE INDEX IF NOT EXISTS idx_songs_artist ON songs(artist);
CREATE INDEX IF NOT EXISTS idx_songs_genre ON songs(genre);
CREATE INDEX IF NOT EXISTS idx_songs_is_trending ON songs(is_trending);
CREATE INDEX IF NOT EXISTS idx_songs_created_at ON songs(created_at);

-- Indexes for users table
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_is_premium ON users(is_premium);
CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);

-- Indexes for user_sessions table
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(token);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires_at ON user_sessions(expires_at);

-- Indexes for user_favorites table
CREATE INDEX IF NOT EXISTS idx_user_favorites_user_id ON user_favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_user_favorites_slang_term_id ON user_favorites(slang_term_id);
CREATE INDEX IF NOT EXISTS idx_user_favorites_song_id ON user_favorites(song_id);

-- Indexes for song_slang table
CREATE INDEX IF NOT EXISTS idx_song_slang_song_id ON song_slang(song_id);
CREATE INDEX IF NOT EXISTS idx_song_slang_slang_term_id ON song_slang(slang_term_id);

-- Indexes for audit_logs table
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- Indexes for api_logs table
CREATE INDEX IF NOT EXISTS idx_api_logs_user_id ON api_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_api_logs_endpoint ON api_logs(endpoint);
CREATE INDEX IF NOT EXISTS idx_api_logs_created_at ON api_logs(created_at);

-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_song_slang_lookup ON song_slang(song_id, slang_term_id);
CREATE INDEX IF NOT EXISTS idx_user_favorites_lookup ON user_favorites(user_id, slang_term_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_lookup ON user_sessions(user_id, token);
