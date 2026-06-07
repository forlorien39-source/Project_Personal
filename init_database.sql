-- 创建数据库
CREATE DATABASE IF NOT EXISTS study_room_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE study_room_db;

-- 初始化系统配置数据
-- 注意：Django 会自动创建表结构，这里只插入初始数据

-- 插入默认系统配置
INSERT INTO `system_config` (`key`, `value`, `description`, `updated_at`) VALUES
('max_booking_hours', '2', '单次最长预约时长（小时）', NOW()),
('violation_threshold', '3', '违规阈值（次）', NOW()),
('ban_duration_days', '1', '禁用时长（天）', NOW());

-- 插入管理员账号（用户名: admin, 密码: admin123）
-- 密码 admin123 的 MD5 值: 0192023a7bbd73250516f069df18b500
INSERT INTO `user` (`username`, `password`, `name`, `role`, `is_staff`, `is_superuser`, `is_active`, `violation_count`, `is_banned`, `created_at`) VALUES
('admin', '0192023a7bbd73250516f069df18b500', '系统管理员', 'admin', 1, 1, 1, 0, 0, NOW());

-- 插入测试学生账号（用户名: 20210001, 密码: 123456）
-- 密码 123456 的 MD5 值: e10adc3949ba59abbe56e057f20f883e
INSERT INTO `user` (`username`, `password`, `name`, `role`, `is_staff`, `is_superuser`, `is_active`, `violation_count`, `is_banned`, `created_at`) VALUES
('20210001', 'e10adc3949ba59abbe56e057f20f883e', '张三', 'student', 0, 0, 1, 0, 0, NOW()),
('20210002', 'e10adc3949ba59abbe56e057f20f883e', '李四', 'student', 0, 0, 1, 0, 0, NOW()),
('20210003', 'e10adc3949ba59abbe56e057f20f883e', '王五', 'student', 0, 0, 1, 0, 0, NOW());

-- 插入自习室数据
INSERT INTO `study_room` (`name`, `building`, `floor`, `total_seats`, `available_seats`, `description`, `is_active`, `created_at`, `updated_at`) VALUES
('第一自习室', 'A栋', 1, 0, 0, '安静的学习环境', 1, NOW(), NOW()),
('第二自习室', 'A栋', 2, 0, 0, '宽敞明亮', 1, NOW(), NOW()),
('第三自习室', 'B栋', 1, 0, 0, '配备空调', 1, NOW(), NOW()),
('第四自习室', 'B栋', 2, 0, 0, '临窗位置多', 1, NOW(), NOW());

-- 插入座位数据（为每个自习室创建20个座位）
-- A栋1楼 第一自习室
INSERT INTO `seat` (`study_room_id`, `seat_number`, `status`, `has_power`, `has_lamp`, `is_active`, `created_at`)
SELECT 1, CONCAT('A1-', LPAD(n, 3, '0')), 'available', 1, IF(n % 2 = 0, 1, 0), 1, NOW()
FROM (
  SELECT 1 AS n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) AS numbers;

-- A栋2楼 第二自习室
INSERT INTO `seat` (`study_room_id`, `seat_number`, `status`, `has_power`, `has_lamp`, `is_active`, `created_at`)
SELECT 2, CONCAT('A2-', LPAD(n, 3, '0')), 'available', 1, IF(n % 2 = 0, 1, 0), 1, NOW()
FROM (
  SELECT 1 AS n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) AS numbers;

-- B栋1楼 第三自习室
INSERT INTO `seat` (`study_room_id`, `seat_number`, `status`, `has_power`, `has_lamp`, `is_active`, `created_at`)
SELECT 3, CONCAT('B1-', LPAD(n, 3, '0')), 'available', 1, IF(n % 2 = 0, 1, 0), 1, NOW()
FROM (
  SELECT 1 AS n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) AS numbers;

-- B栋2楼 第四自习室
INSERT INTO `seat` (`study_room_id`, `seat_number`, `status`, `has_power`, `has_lamp`, `is_active`, `created_at`)
SELECT 4, CONCAT('B2-', LPAD(n, 3, '0')), 'available', 1, IF(n % 2 = 0, 1, 0), 1, NOW()
FROM (
  SELECT 1 AS n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) AS numbers;

-- 更新自习室座位统计
UPDATE `study_room` SET `total_seats` = 20, `available_seats` = 20 WHERE `id` IN (1, 2, 3, 4);
