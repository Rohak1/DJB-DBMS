-- ============================================================
-- Delhi Jal Board - SQL Database Management System
-- Database creation script (tables + sample data)
-- All names, phone numbers and e-mails are fictional.
-- WARNING: running this script resets the database to the sample data.
-- ============================================================

CREATE DATABASE IF NOT EXISTS delhi_jal_board;
USE delhi_jal_board;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS bills;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS water_connections;
DROP TABLE IF EXISTS consumers;

-- Consumer master table: stores identity, address and connection classification.
CREATE TABLE consumers (
    consumer_id       INT AUTO_INCREMENT PRIMARY KEY,
    full_name         VARCHAR(100) NOT NULL,
    address           VARCHAR(200) NOT NULL,
    locality          VARCHAR(60)  NOT NULL,
    contact_number    CHAR(10)     NOT NULL,
    email             VARCHAR(100),
    connection_type   ENUM('Domestic','Commercial','Industrial') NOT NULL DEFAULT 'Domestic',
    connection_date   DATE NOT NULL,
    connection_status ENUM('Active','Inactive','Disconnected') NOT NULL DEFAULT 'Active',
    CONSTRAINT chk_contact CHECK (contact_number REGEXP '^[0-9]{10}$')
);

-- Meter/connection table: one water connection is linked to each consumer.
CREATE TABLE water_connections (
    connection_id     INT AUTO_INCREMENT PRIMARY KEY,
    consumer_id       INT NOT NULL,
    meter_number      VARCHAR(20) NOT NULL UNIQUE,
    meter_type        ENUM('Mechanical','Digital','Smart') NOT NULL DEFAULT 'Digital',
    installation_date DATE NOT NULL,
    connection_status ENUM('Active','Inactive','Disconnected') NOT NULL DEFAULT 'Active',
    FOREIGN KEY (consumer_id) REFERENCES consumers(consumer_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- Billing table: stores meter readings, consumption, due amount and payment state.
CREATE TABLE bills (
    bill_id                INT AUTO_INCREMENT PRIMARY KEY,
    consumer_id            INT NOT NULL,
    connection_id          INT NOT NULL,
    billing_month          CHAR(7) NOT NULL,            -- format YYYY-MM
    previous_reading       INT NOT NULL,
    current_reading        INT NOT NULL,
    water_consumption      INT NOT NULL,                -- in kilolitres (kL)
    amount_due             DECIMAL(10,2) NOT NULL,
    due_date               DATE NOT NULL,
    payment_status         ENUM('Pending','Paid','Overdue') NOT NULL DEFAULT 'Pending',
    CONSTRAINT chk_readings CHECK (current_reading >= previous_reading),
    CONSTRAINT uq_connection_month UNIQUE (connection_id, billing_month),
    FOREIGN KEY (consumer_id)   REFERENCES consumers(consumer_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (connection_id) REFERENCES water_connections(connection_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- Payments table: records the transaction used to settle a bill.
CREATE TABLE payments (
    payment_id            INT AUTO_INCREMENT PRIMARY KEY,
    bill_id               INT NOT NULL,
    payment_date          DATE NOT NULL,
    amount_paid           DECIMAL(10,2) NOT NULL,
    payment_mode          ENUM('UPI','Cash','Net Banking','Card','Cheque') NOT NULL,
    transaction_reference VARCHAR(40) NOT NULL UNIQUE,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- Complaints table: tracks service issues through their resolution lifecycle.
CREATE TABLE complaints (
    complaint_id          INT AUTO_INCREMENT PRIMARY KEY,
    consumer_id           INT NOT NULL,
    complaint_category    ENUM('Water Leakage','Low Pressure','Contaminated Water',
                               'No Water Supply','Billing Issue','Meter Problem','Other') NOT NULL,
    complaint_description VARCHAR(300) NOT NULL,
    complaint_date        DATE NOT NULL,
    complaint_status      ENUM('Open','In Progress','Resolved') NOT NULL DEFAULT 'Open',
    resolution_date       DATE,
    resolution_details    VARCHAR(300),
    FOREIGN KEY (consumer_id) REFERENCES consumers(consumer_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ------------------------------------------------------------
-- Sample data: consumers
-- ------------------------------------------------------------

INSERT INTO consumers (full_name, address, locality, contact_number, email, connection_type, connection_date, connection_status) VALUES
('Rajesh Kumar Sharma', 'B-12, Sector 7, Dwarka', 'Dwarka', '9585738843', 'rajesh1@example.com', 'Domestic', '2018-03-14', 'Active'),
('Sunita Devi Verma', 'H-45, Sector 11, Rohini', 'Rohini', '9701051017', 'sunita2@example.com', 'Domestic', '2016-07-21', 'Active'),
('Amit Singh Chauhan', 'A-3/22, Janakpuri', 'Janakpuri', '9938826497', 'amit3@example.com', 'Domestic', '2019-01-09', 'Active'),
('Priya Malhotra', 'C-18, Lajpat Nagar II', 'Lajpat Nagar', '9599987952', 'priya4@example.com', 'Domestic', '2020-05-30', 'Active'),
('Mohammad Imran Khan', '2415, Gali Qasim Jan, Ballimaran', 'Chandni Chowk', '9585151261', NULL, 'Commercial', '2015-11-02', 'Active'),
('Kavita Rani Gupta', 'F-9, Pitampura Extension', 'Pitampura', '9645290415', 'kavita6@example.com', 'Domestic', '2017-09-18', 'Active'),
('Harpreet Singh Bedi', 'D-77, Karol Bagh Market Road', 'Karol Bagh', '9730699660', 'harpreet7@example.com', 'Commercial', '2014-04-25', 'Active'),
('Neha Agarwal', 'Flat 304, Mayur Vihar Phase 1', 'Mayur Vihar', '9303905758', 'neha8@example.com', 'Domestic', '2021-02-11', 'Active'),
('Vikram Yadav', 'WZ-118, Najafgarh Road', 'Najafgarh', '9298277534', 'vikram9@example.com', 'Domestic', '2013-08-05', 'Active'),
('Anjali Mehta', 'E-22, Saket', 'Saket', '9963181386', 'anjali10@example.com', 'Domestic', '2022-06-17', 'Active'),
('Tyagi Plastics Pvt Ltd', 'Plot 14, Okhla Industrial Area Phase II', 'Okhla', '9649657712', 'tyagi11@example.com', 'Industrial', '2012-10-10', 'Active'),
('Seema Kapoor', 'J-6, Vasant Kunj', 'Vasant Kunj', '9610846881', 'seema12@example.com', 'Domestic', '2019-12-03', 'Active'),
('Ramesh Chandra Joshi', '48, Gali No. 5, Shahdara', 'Shahdara', '9776331422', NULL, 'Domestic', '2011-06-29', 'Active'),
('Pooja Bansal', 'B-205, Laxmi Nagar', 'Laxmi Nagar', '9759233275', 'pooja14@example.com', 'Domestic', '2018-10-22', 'Active'),
('Sanjay Khurana', 'Shop 9, Model Town Market', 'Model Town', '9951452436', 'sanjay15@example.com', 'Commercial', '2016-03-08', 'Active'),
('Farhan Qureshi', 'House 31, Mehrauli Main Road', 'Mehrauli', '9299902473', 'farhan16@example.com', 'Domestic', '2020-09-14', 'Inactive'),
('Lakshmi Narayanan', 'C-4, Sector 15, Rohini', 'Rohini', '9201064292', 'lakshmi17@example.com', 'Domestic', '2017-01-27', 'Active'),
('Ashok Kumar Dahiya', 'Block C, Narela Village', 'Narela', '9579525745', NULL, 'Domestic', '2010-05-19', 'Active'),
('Ritu Saxena', 'A-81, Preet Vihar', 'Preet Vihar', '9425774624', 'ritu19@example.com', 'Domestic', '2023-04-06', 'Active'),
('Hotel Rajdhani Residency', '17, Main Bazaar, Paharganj', 'Paharganj', '9252251367', 'rajdhani20@example.com', 'Commercial', '2013-02-12', 'Active'),
('Gurmeet Kaur', 'G-14, Tilak Nagar', 'Tilak Nagar', '9197356745', 'gurmeet21@example.com', 'Domestic', '2015-08-30', 'Active'),
('Manish Pandey', 'Flat 12, Sector 22, Dwarka', 'Dwarka', '9678417751', 'manish22@example.com', 'Domestic', '2021-11-19', 'Active'),
('Shabnam Begum', 'Gali 3, Seelampur', 'Seelampur', '9969349199', NULL, 'Domestic', '2012-12-01', 'Disconnected'),
('Rohit Bhatia', 'K-33, Greater Kailash', 'Greater Kailash', '9844573897', 'rohit24@example.com', 'Domestic', '2019-07-07', 'Active'),
('Anita Choudhary', 'RZ-56, Palam Colony', 'Palam', '9781238488', 'anita25@example.com', 'Domestic', '2018-02-16', 'Active'),
('Dinesh Rawat', 'Mandir Marg, Mayur Vihar Phase 2', 'Mayur Vihar', '9144968665', 'dinesh26@example.com', 'Domestic', '2020-03-23', 'Active');

-- Sample data: water connections (one meter per consumer)

INSERT INTO water_connections (consumer_id, meter_number, meter_type, installation_date, connection_status) VALUES
(1, 'DJB20180001', 'Digital', '2018-03-19', 'Active'),
(2, 'DJB20160002', 'Mechanical', '2016-07-26', 'Active'),
(3, 'DJB20190003', 'Digital', '2019-01-14', 'Active'),
(4, 'DJB20200004', 'Smart', '2020-06-04', 'Active'),
(5, 'DJB20150005', 'Mechanical', '2015-11-07', 'Active'),
(6, 'DJB20170006', 'Digital', '2017-09-23', 'Active'),
(7, 'DJB20140007', 'Mechanical', '2014-04-30', 'Active'),
(8, 'DJB20210008', 'Smart', '2021-02-16', 'Active'),
(9, 'DJB20130009', 'Mechanical', '2013-08-10', 'Active'),
(10, 'DJB20220010', 'Smart', '2022-06-22', 'Active'),
(11, 'DJB20120011', 'Digital', '2012-10-15', 'Active'),
(12, 'DJB20190012', 'Digital', '2019-12-08', 'Active'),
(13, 'DJB20110013', 'Mechanical', '2011-07-04', 'Active'),
(14, 'DJB20180014', 'Digital', '2018-10-27', 'Active'),
(15, 'DJB20160015', 'Digital', '2016-03-13', 'Active'),
(16, 'DJB20200016', 'Mechanical', '2020-09-19', 'Inactive'),
(17, 'DJB20170017', 'Digital', '2017-02-01', 'Active'),
(18, 'DJB20100018', 'Mechanical', '2010-05-24', 'Active'),
(19, 'DJB20230019', 'Smart', '2023-04-11', 'Active'),
(20, 'DJB20130020', 'Digital', '2013-02-17', 'Active'),
(21, 'DJB20150021', 'Mechanical', '2015-09-04', 'Active'),
(22, 'DJB20210022', 'Smart', '2021-11-24', 'Active'),
(23, 'DJB20120023', 'Mechanical', '2012-12-06', 'Disconnected'),
(24, 'DJB20190024', 'Digital', '2019-07-12', 'Active'),
(25, 'DJB20180025', 'Mechanical', '2018-02-21', 'Active'),
(26, 'DJB20200026', 'Digital', '2020-03-28', 'Active');

-- Sample data: bills (Sep, Oct, Nov 2026). Rate: Rs 100 fixed + Rs 12/35/50 per kL (Domestic/Commercial/Industrial)

INSERT INTO bills (consumer_id, connection_id, billing_month, previous_reading, current_reading, water_consumption, amount_due, due_date, payment_status) VALUES
(1, 1, '2026-09', 424, 446, 22, 364.00, '2026-10-20', 'Overdue'),
(1, 1, '2026-10', 446, 476, 30, 460.00, '2026-11-20', 'Overdue'),
(1, 1, '2026-11', 476, 506, 30, 460.00, '2026-12-20', 'Paid'),
(2, 2, '2026-09', 152, 163, 11, 232.00, '2026-10-20', 'Paid'),
(2, 2, '2026-10', 163, 173, 10, 220.00, '2026-11-20', 'Overdue'),
(2, 2, '2026-11', 173, 193, 20, 340.00, '2026-12-20', 'Pending'),
(3, 3, '2026-09', 551, 567, 16, 292.00, '2026-10-20', 'Paid'),
(3, 3, '2026-10', 567, 598, 31, 472.00, '2026-11-20', 'Paid'),
(3, 3, '2026-11', 598, 610, 12, 244.00, '2026-12-20', 'Pending'),
(4, 4, '2026-09', 281, 298, 17, 304.00, '2026-10-20', 'Paid'),
(4, 4, '2026-10', 298, 311, 13, 256.00, '2026-11-20', 'Paid'),
(4, 4, '2026-11', 311, 321, 10, 220.00, '2026-12-20', 'Pending'),
(5, 5, '2026-09', 120, 173, 53, 1955.00, '2026-10-20', 'Paid'),
(5, 5, '2026-10', 173, 258, 85, 3075.00, '2026-11-20', 'Paid'),
(5, 5, '2026-11', 258, 338, 80, 2900.00, '2026-12-20', 'Paid'),
(6, 6, '2026-09', 279, 299, 20, 340.00, '2026-10-20', 'Paid'),
(6, 6, '2026-10', 299, 316, 17, 304.00, '2026-11-20', 'Overdue'),
(6, 6, '2026-11', 316, 326, 10, 220.00, '2026-12-20', 'Paid'),
(7, 7, '2026-09', 406, 458, 52, 1920.00, '2026-10-20', 'Paid'),
(7, 7, '2026-10', 458, 506, 48, 1780.00, '2026-11-20', 'Paid'),
(7, 7, '2026-11', 506, 572, 66, 2410.00, '2026-12-20', 'Pending'),
(8, 8, '2026-09', 120, 138, 18, 316.00, '2026-10-20', 'Overdue'),
(8, 8, '2026-10', 138, 166, 28, 436.00, '2026-11-20', 'Paid'),
(8, 8, '2026-11', 166, 188, 22, 364.00, '2026-12-20', 'Pending'),
(9, 9, '2026-09', 428, 458, 30, 460.00, '2026-10-20', 'Paid'),
(9, 9, '2026-10', 458, 482, 24, 388.00, '2026-11-20', 'Paid'),
(9, 9, '2026-11', 482, 494, 12, 244.00, '2026-12-20', 'Paid'),
(10, 10, '2026-09', 445, 462, 17, 304.00, '2026-10-20', 'Paid'),
(10, 10, '2026-10', 462, 486, 24, 388.00, '2026-11-20', 'Paid'),
(10, 10, '2026-11', 486, 500, 14, 268.00, '2026-12-20', 'Pending'),
(11, 11, '2026-09', 213, 523, 310, 15600.00, '2026-10-20', 'Paid'),
(11, 11, '2026-10', 523, 736, 213, 10750.00, '2026-11-20', 'Overdue'),
(11, 11, '2026-11', 736, 926, 190, 9600.00, '2026-12-20', 'Pending'),
(12, 12, '2026-09', 403, 419, 16, 292.00, '2026-10-20', 'Paid'),
(12, 12, '2026-10', 419, 431, 12, 244.00, '2026-11-20', 'Paid'),
(12, 12, '2026-11', 431, 457, 26, 412.00, '2026-12-20', 'Pending'),
(13, 13, '2026-09', 242, 274, 32, 484.00, '2026-10-20', 'Paid'),
(13, 13, '2026-10', 274, 299, 25, 400.00, '2026-11-20', 'Paid'),
(13, 13, '2026-11', 299, 313, 14, 268.00, '2026-12-20', 'Paid'),
(14, 14, '2026-09', 589, 605, 16, 292.00, '2026-10-20', 'Paid'),
(14, 14, '2026-10', 605, 629, 24, 388.00, '2026-11-20', 'Paid'),
(14, 14, '2026-11', 629, 650, 21, 352.00, '2026-12-20', 'Pending'),
(15, 15, '2026-09', 187, 232, 45, 1675.00, '2026-10-20', 'Paid'),
(15, 15, '2026-10', 232, 318, 86, 3110.00, '2026-11-20', 'Overdue'),
(15, 15, '2026-11', 318, 395, 77, 2795.00, '2026-12-20', 'Pending'),
(17, 17, '2026-09', 422, 433, 11, 232.00, '2026-10-20', 'Overdue'),
(17, 17, '2026-10', 433, 458, 25, 400.00, '2026-11-20', 'Overdue'),
(17, 17, '2026-11', 458, 490, 32, 484.00, '2026-12-20', 'Paid'),
(18, 18, '2026-09', 445, 457, 12, 244.00, '2026-10-20', 'Paid'),
(18, 18, '2026-10', 457, 469, 12, 244.00, '2026-11-20', 'Paid'),
(18, 18, '2026-11', 469, 501, 32, 484.00, '2026-12-20', 'Paid'),
(19, 19, '2026-09', 470, 495, 25, 400.00, '2026-10-20', 'Overdue'),
(19, 19, '2026-10', 495, 518, 23, 376.00, '2026-11-20', 'Overdue'),
(19, 19, '2026-11', 518, 528, 10, 220.00, '2026-12-20', 'Pending'),
(20, 20, '2026-09', 413, 453, 40, 1500.00, '2026-10-20', 'Paid'),
(20, 20, '2026-10', 453, 493, 40, 1500.00, '2026-11-20', 'Paid'),
(20, 20, '2026-11', 493, 540, 47, 1745.00, '2026-12-20', 'Pending'),
(21, 21, '2026-09', 570, 593, 23, 376.00, '2026-10-20', 'Paid'),
(21, 21, '2026-10', 593, 621, 28, 436.00, '2026-11-20', 'Paid'),
(21, 21, '2026-11', 621, 633, 12, 244.00, '2026-12-20', 'Pending'),
(22, 22, '2026-09', 383, 393, 10, 220.00, '2026-10-20', 'Paid'),
(22, 22, '2026-10', 393, 410, 17, 304.00, '2026-11-20', 'Overdue'),
(22, 22, '2026-11', 410, 423, 13, 256.00, '2026-12-20', 'Pending'),
(24, 24, '2026-09', 434, 465, 31, 472.00, '2026-10-20', 'Overdue'),
(24, 24, '2026-10', 465, 483, 18, 316.00, '2026-11-20', 'Overdue'),
(24, 24, '2026-11', 483, 504, 21, 352.00, '2026-12-20', 'Paid'),
(25, 25, '2026-09', 206, 226, 20, 340.00, '2026-10-20', 'Paid'),
(25, 25, '2026-10', 226, 246, 20, 340.00, '2026-11-20', 'Paid'),
(25, 25, '2026-11', 246, 269, 23, 376.00, '2026-12-20', 'Pending'),
(26, 26, '2026-09', 506, 522, 16, 292.00, '2026-10-20', 'Overdue'),
(26, 26, '2026-10', 522, 544, 22, 364.00, '2026-11-20', 'Paid'),
(26, 26, '2026-11', 544, 558, 14, 268.00, '2026-12-20', 'Pending');

-- Sample data: payments (only for bills marked Paid)

INSERT INTO payments (bill_id, payment_date, amount_paid, payment_mode, transaction_reference) VALUES
(3, '2026-12-03', 460.00, 'Cash', 'CASH-RCPT-00003'),
(4, '2026-10-10', 232.00, 'Cash', 'CASH-RCPT-00004'),
(7, '2026-10-12', 292.00, 'Card', 'CAR26101210602'),
(8, '2026-11-11', 472.00, 'Card', 'CAR26111182255'),
(10, '2026-10-03', 304.00, 'UPI', 'UPI26100383812'),
(11, '2026-11-12', 256.00, 'Card', 'CAR26111218759'),
(13, '2026-10-04', 1955.00, 'Card', 'CAR26100459212'),
(14, '2026-11-05', 3075.00, 'Cash', 'CASH-RCPT-00014'),
(15, '2026-12-11', 2900.00, 'Net Banking', 'NET26121121422'),
(16, '2026-10-16', 340.00, 'UPI', 'UPI26101627641'),
(18, '2026-12-18', 220.00, 'UPI', 'UPI26121899401'),
(19, '2026-10-09', 1920.00, 'Cheque', 'CHQ906902'),
(20, '2026-11-15', 1780.00, 'UPI', 'UPI26111561754'),
(23, '2026-11-03', 436.00, 'UPI', 'UPI26110334550'),
(25, '2026-10-04', 460.00, 'UPI', 'UPI26100437950'),
(26, '2026-11-13', 388.00, 'Net Banking', 'NET26111360616'),
(27, '2026-12-09', 244.00, 'Cash', 'CASH-RCPT-00027'),
(28, '2026-10-14', 304.00, 'Net Banking', 'NET26101491546'),
(29, '2026-11-18', 388.00, 'Cash', 'CASH-RCPT-00029'),
(31, '2026-10-10', 15600.00, 'Cash', 'CASH-RCPT-00031'),
(34, '2026-10-15', 292.00, 'Card', 'CAR26101589106'),
(35, '2026-11-06', 244.00, 'UPI', 'UPI26110615072'),
(37, '2026-10-16', 484.00, 'Cash', 'CASH-RCPT-00037'),
(38, '2026-11-08', 400.00, 'Cheque', 'CHQ172116'),
(39, '2026-12-05', 268.00, 'Net Banking', 'NET26120537839'),
(40, '2026-10-05', 292.00, 'Net Banking', 'NET26100563926'),
(41, '2026-11-04', 388.00, 'UPI', 'UPI26110446957'),
(43, '2026-10-17', 1675.00, 'Net Banking', 'NET26101796105'),
(48, '2026-12-04', 484.00, 'UPI', 'UPI26120488429'),
(49, '2026-10-12', 244.00, 'Net Banking', 'NET26101227905'),
(50, '2026-11-14', 244.00, 'Cheque', 'CHQ146624'),
(51, '2026-12-13', 484.00, 'Net Banking', 'NET26121321131'),
(55, '2026-10-15', 1500.00, 'Card', 'CAR26101586372'),
(56, '2026-11-05', 1500.00, 'UPI', 'UPI26110593808'),
(58, '2026-10-15', 376.00, 'Cheque', 'CHQ827875'),
(59, '2026-11-17', 436.00, 'Cash', 'CASH-RCPT-00059'),
(61, '2026-10-05', 220.00, 'Card', 'CAR26100512921'),
(66, '2026-12-09', 352.00, 'Cash', 'CASH-RCPT-00066'),
(67, '2026-10-17', 340.00, 'Card', 'CAR26101741651'),
(68, '2026-11-11', 340.00, 'UPI', 'UPI26111193122'),
(71, '2026-11-13', 364.00, 'UPI', 'UPI26111327848');

-- Sample data: complaints

INSERT INTO complaints (consumer_id, complaint_category, complaint_description, complaint_date, complaint_status, resolution_date, resolution_details) VALUES
(1, 'Low Pressure', 'Water pressure is very low on the third floor during morning hours.', '2026-11-03', 'Resolved', '2026-11-07', 'Valve at the street junction was adjusted by the field team.'),
(5, 'Billing Issue', 'October bill seems higher than usual consumption.', '2026-11-25', 'In Progress', NULL, NULL),
(9, 'No Water Supply', 'No supply for the last two days in our lane.', '2026-12-10', 'Open', NULL, NULL),
(13, 'Contaminated Water', 'Muddy and foul-smelling water since morning.', '2026-12-12', 'In Progress', NULL, NULL),
(2, 'Water Leakage', 'Main pipeline is leaking outside gate no. 2.', '2026-10-15', 'Resolved', '2026-10-18', 'Leaking pipe joint was replaced.'),
(7, 'Meter Problem', 'Meter display is not working.', '2026-11-14', 'Resolved', '2026-11-20', 'Faulty meter display unit was replaced.'),
(18, 'No Water Supply', 'Irregular supply in Block C, tanker requested.', '2026-12-15', 'Open', NULL, NULL),
(11, 'Billing Issue', 'Need a duplicate bill copy for company records.', '2026-12-05', 'Resolved', '2026-12-08', 'Duplicate bill issued from the zonal office.'),
(4, 'Other', 'Request to update contact number in records.', '2026-11-28', 'Resolved', '2026-11-29', 'Contact details updated in the records.'),
(14, 'Water Leakage', 'Underground leakage near the meter chamber.', '2026-12-17', 'Open', NULL, NULL),
(22, 'Low Pressure', 'Very weak flow in the evening supply slot.', '2026-12-08', 'In Progress', NULL, NULL),
(6, 'Contaminated Water', 'Yellowish water after pipeline repair work nearby.', '2026-09-22', 'Resolved', '2026-09-26', 'Pipeline was flushed and chlorination completed.'),
(20, 'Meter Problem', 'Meter reading looks stuck for the last three weeks.', '2026-12-14', 'Open', NULL, NULL),
(25, 'No Water Supply', 'No water in the morning slot since Monday.', '2026-12-16', 'In Progress', NULL, NULL),
(8, 'Other', 'Need a duplicate copy of the November bill.', '2026-12-03', 'Resolved', '2026-12-04', 'Bill copy sent to the registered e-mail.');

-- ------------------------------------------------------------
-- Login accounts: one row per person who can log in.
-- The password is stored as plain text and compared directly.
-- The admin has no consumer record, so consumer_id is NULL for the admin.
-- ------------------------------------------------------------
CREATE TABLE users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(100) NOT NULL UNIQUE,
    password    VARCHAR(50)  NOT NULL,
    role        ENUM('admin','consumer') NOT NULL DEFAULT 'consumer',
    consumer_id INT NULL UNIQUE,
    FOREIGN KEY (consumer_id) REFERENCES consumers(consumer_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- The admin account. Login: admin / admin123
INSERT INTO users (username, password, role, consumer_id)
VALUES ('admin', 'admin123', 'admin', NULL);

-- Every sample consumer gets a login: their full name + the password consumer123
INSERT INTO users (username, password, role, consumer_id)
SELECT full_name, 'consumer123', 'consumer', consumer_id FROM consumers;
