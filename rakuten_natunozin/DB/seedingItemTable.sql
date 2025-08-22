-- clean the table if you have already insert any data
TRUNCATE TABLE items RESTART IDENTITY CASCADE;

-- copy data from csv to database
COPY items (name, category, rakuten_search_url) 
FROM 'C:\temp\items.csv' -- <--- Change it to the DIR of your csv path
WITH (FORMAT CSV, HEADER);