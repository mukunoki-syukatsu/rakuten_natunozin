-- Rakuten Login (dummy)
CREATE TABLE supporters (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL 
);

-- devided from shelers
-- depended by shelters
CREATE TABLE areas (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- shelter informations
-- depended by shelter_users
-- depended by wishlist
CREATE TABLE shelters (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    area_id INT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (area_id) REFERENCES areas (id)
);

-- Login for shelter-side
-- support multi-user feature for same sheler
CREATE TABLE shelter_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    privilege INT NOT NULL DEFAULT 1, -- 1=admin, 2=normal
    shelter_id INT NOT NULL,
    FOREIGN KEY (shelter_id) REFERENCES shelters (id) ON DELETE CASCADE
);

-- item information
-- depended by wishlist
CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    category VARCHAR(100),
    rakuten_search_url TEXT NOT NULL
);

-- wishlist
CREATE TABLE wishlist(
    id SERIAL PRIMARY KEY,
    shelter_id INT NOT NULL,
    item_id INT NOT NULL,
    needed_quantity INT NOT NULL CHECK (needed_quantity >= 0),
    received_quantity INT NOT NULL DEFAULT 0 CHECK (received_quantity >= 0),
    priority INT NOT NULL DEFAULT 3, -- 1=high 2=medium, 3=low
    user_note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (shelter_id) REFERENCES shelters (id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE
);