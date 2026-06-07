-- 完整的数据库表结构创建脚本
USE study_room_db;

-- 1. 创建用户表
CREATE TABLE IF NOT EXISTS `user` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL DEFAULT 0,
  `username` varchar(50) NOT NULL,
  `name` varchar(50) DEFAULT NULL,
  `role` varchar(10) NOT NULL DEFAULT 'student',
  `phone` varchar(11) DEFAULT NULL,
  `email` varchar(254) DEFAULT NULL,
  `violation_count` int NOT NULL DEFAULT 0,
  `is_banned` tinyint(1) NOT NULL DEFAULT 0,
  `ban_until` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `is_staff` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 创建用户组关联表
CREATE TABLE IF NOT EXISTS `user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_groups_user_id_group_id` (`user_id`,`group_id`),
  KEY `user_groups_group_id` (`group_id`),
  CONSTRAINT `user_groups_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 创建用户权限关联表
CREATE TABLE IF NOT EXISTS `user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_user_permissions_user_id_permission_id` (`user_id`,`permission_id`),
  KEY `user_user_permissions_permission_id` (`permission_id`),
  CONSTRAINT `user_user_permissions_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 创建自习室表
CREATE TABLE IF NOT EXISTS `study_room` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `building` varchar(50) NOT NULL,
  `floor` int NOT NULL,
  `total_seats` int NOT NULL DEFAULT 0,
  `available_seats` int NOT NULL DEFAULT 0,
  `description` longtext,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 创建座位表
CREATE TABLE IF NOT EXISTS `seat` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `seat_number` varchar(20) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'available',
  `has_power` tinyint(1) NOT NULL DEFAULT 1,
  `has_lamp` tinyint(1) NOT NULL DEFAULT 0,
  `description` varchar(200) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `study_room_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `seat_study_room_id_seat_number` (`study_room_id`,`seat_number`),
  CONSTRAINT `seat_study_room_id_fk` FOREIGN KEY (`study_room_id`) REFERENCES `study_room` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. 创建预约表
CREATE TABLE IF NOT EXISTS `booking` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `booking_date` date NOT NULL,
  `start_time` time(6) NOT NULL,
  `end_time` time(6) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'pending',
  `check_in_time` datetime(6) DEFAULT NULL,
  `check_out_time` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  `seat_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `booking_seat_id` (`seat_id`),
  KEY `booking_user_id` (`user_id`),
  CONSTRAINT `booking_seat_id_fk` FOREIGN KEY (`seat_id`) REFERENCES `seat` (`id`) ON DELETE CASCADE,
  CONSTRAINT `booking_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. 创建违规记录表
CREATE TABLE IF NOT EXISTS `violation_record` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `violation_type` varchar(20) NOT NULL,
  `description` longtext,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `booking_id` bigint DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `violation_record_booking_id` (`booking_id`),
  KEY `violation_record_user_id` (`user_id`),
  CONSTRAINT `violation_record_booking_id_fk` FOREIGN KEY (`booking_id`) REFERENCES `booking` (`id`) ON DELETE SET NULL,
  CONSTRAINT `violation_record_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. 创建系统配置表
CREATE TABLE IF NOT EXISTS `system_config` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `key` varchar(100) NOT NULL,
  `value` varchar(500) NOT NULL,
  `description` varchar(200) DEFAULT NULL,
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `key` (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入测试数据
-- 清空旧数据
DELETE FROM `user` WHERE username IN ('admin', '20210001', '20210002', '20210003');

-- 管理员账号（密码: admin123 的 MD5）
INSERT INTO `user` (`username`, `password`, `name`, `role`, `is_staff`, `is_superuser`, `is_active`, `violation_count`, `is_banned`, `created_at`) 
VALUES ('admin', '0192023a7bbd73250516f069df18b500', '系统管理员', 'admin', 1, 1, 1, 0, 0, NOW());

-- 学生账号（密码: 123456 的 MD5）
INSERT INTO `user` (`username`, `password`, `name`, `role`, `is_staff`, `is_superuser`, `is_active`, `violation_count`, `is_banned`, `created_at`)
VALUES 
('20210001', 'e10adc3949ba59abbe56e057f20f883e', '张三', 'student', 0, 0, 1, 0, 0, NOW()),
('20210002', 'e10adc3949ba59abbe56e057f20f883e', '李四', 'student', 0, 0, 1, 0, 0, NOW()),
('20210003', 'e10adc3949ba59abbe56e057f20f883e', '王五', 'student', 0, 0, 1, 0, 0, NOW());

-- 插入系统配置
DELETE FROM `system_config`;
INSERT INTO `system_config` (`key`, `value`, `description`, `updated_at`) VALUES
('max_booking_hours', '2', '单次最长预约时长（小时）', NOW()),
('violation_threshold', '3', '违规阈值（次）', NOW()),
('ban_duration_days', '1', '禁用时长（天）', NOW());

-- 插入自习室数据
DELETE FROM `study_room`;
INSERT INTO `study_room` (`name`, `building`, `floor`, `total_seats`, `available_seats`, `description`, `is_active`, `created_at`, `updated_at`) VALUES
('第一自习室', 'A栋', 1, 20, 20, '安静的学习环境', 1, NOW(), NOW()),
('第二自习室', 'A栋', 2, 20, 20, '宽敞明亮', 1, NOW(), NOW()),
('第三自习室', 'B栋', 1, 20, 20, '配备空调', 1, NOW(), NOW()),
('第四自习室', 'B栋', 2, 20, 20, '临窗位置多', 1, NOW(), NOW());

SELECT '✓ 数据库表创建成功！' AS status;
SELECT '✓ 测试账号已创建' AS status;
SELECT 'admin / admin123 (管理员)' AS account;
SELECT '20210001 / 123456 (学生)' AS account;
