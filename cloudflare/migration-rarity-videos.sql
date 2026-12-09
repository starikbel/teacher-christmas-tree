CREATE TABLE IF NOT EXISTS rarity_videos (
 teacher_id INTEGER NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
 level INTEGER NOT NULL CHECK(level BETWEEN 0 AND 4),
 mime TEXT NOT NULL,
 data BLOB NOT NULL,
 crop_x REAL NOT NULL DEFAULT 50,
 crop_y REAL NOT NULL DEFAULT 50,
 crop_zoom REAL NOT NULL DEFAULT 1,
 PRIMARY KEY(teacher_id,level)
);
CREATE TABLE IF NOT EXISTS migration_history (id TEXT PRIMARY KEY);
INSERT OR IGNORE INTO rarity_videos(teacher_id,level,mime,data,crop_x,crop_y,crop_zoom)
SELECT v.teacher_id,
 CASE
 WHEN t.votes>=COALESCE(json_extract(s.value,'$[4]'),60) THEN 4
 WHEN t.votes>=COALESCE(json_extract(s.value,'$[3]'),30) THEN 3
 WHEN t.votes>=COALESCE(json_extract(s.value,'$[2]'),15) THEN 2
 WHEN t.votes>=COALESCE(json_extract(s.value,'$[1]'),5) THEN 1
 ELSE 0 END,
 v.mime,v.data,v.crop_x,v.crop_y,v.crop_zoom
FROM teacher_videos v JOIN teachers t ON t.id=v.teacher_id
LEFT JOIN settings s ON s.key='thresholds'
WHERE NOT EXISTS (SELECT 1 FROM migration_history WHERE id='rarity-videos-v1');
INSERT OR IGNORE INTO migration_history(id) VALUES('rarity-videos-v1');
