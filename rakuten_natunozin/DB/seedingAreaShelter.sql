-- (If you need) clean the table if you have already insert any data
TRUNCATE TABLE areas RESTART IDENTITY CASCADE;
TRUNCATE TABLE shelters RESTART IDENTITY CASCADE;
TRUNCATE TABLE wishlist RESTART IDENTITY CASCADE;

-- id = 1,2,3,4
INSERT INTO areas (name) VALUES
('品川区'),
('渋谷区'),
('港区'),
('新宿区'),
('横浜市'),
('千葉市'),
('さいたま市');


INSERT INTO shelters (name, address, area_id) VALUES
('品川第一小学校避難所', '東京都品川区北品川３丁目', 1),
('渋谷区総合文化センター大和田', '東京都渋谷区桜丘町２３−２１', 2),
('港区立生涯学習センター', '東京都港区新橋３丁目１６−３', 3),
('防災ひろば', '東京都品川区勝島１丁目３', 1),
('新宿区立新宿文化センター','東京都新宿区新宿6-14-1','4'),
('横浜アリーナ','神奈川県横浜市港北区新横浜3-10','5'),
('千葉ポートアリーナ','千葉県千葉市中央区問屋町1-20','6'),
('さいたまスーパーアリーナ','埼玉県さいたま市中央区新都心8','7');


INSERT INTO wishlist (shelter_id, item_id, needed_quantity, received_quantity, priority, user_note) VALUES
(1, 9, 30, 15, 3, '健康状態記録用'),
(1, 16, 200, 20, 1, '極めて少ない状態になっています'),
(2, 16, 200, 120, 1, '水の消耗ペースが想定より少し早いです'),
(2, 12, 100, 20, 1, '食料品の消耗ペースが想定より少し早いです'),
(4, 38, 50, 0, 1, '乳幼児の食料が不足しています。ご支援をお願いします！'),
(4, 53, 10, 0, 2, 'こちらには手足の不自由な高齢者や怪我人がおります。杖などを支援していただけると、大変助かります。');