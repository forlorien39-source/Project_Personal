DROP PROCEDURE IF EXISTS generate_all_seats;

DELIMITER //
CREATE PROCEDURE generate_all_seats()
BEGIN
    DECLARE room_id INT;
    DECLARE room_seats INT;
    DECLARE seat_num INT;
    DECLARE done INT DEFAULT 0;
    
    DECLARE cur CURSOR FOR SELECT id, total_seats FROM study_room WHERE id > 1;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    
    OPEN cur;
    
    read_loop: LOOP
        FETCH cur INTO room_id, room_seats;
        
        IF done THEN
            LEAVE read_loop;
        END IF;
        
        SET seat_num = 1;
        
        WHILE seat_num <= room_seats DO
            INSERT INTO seat (seat_number, status, has_power, has_lamp, is_active, created_at, study_room_id)
            VALUES (
                CONCAT(LPAD(seat_num, 2, '0'), '座'),
                'available',
                IF(seat_num MOD 2 = 1, 1, 0),
                IF(seat_num MOD 3 = 0, 1, 0),
                1,
                NOW(),
                room_id
            );
            
            SET seat_num = seat_num + 1;
        END WHILE;
    END LOOP;
    
    CLOSE cur;
END//

DELIMITER ;

CALL generate_all_seats();
DROP PROCEDURE generate_all_seats;
