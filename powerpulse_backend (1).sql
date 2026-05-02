-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Apr 11, 2026 at 09:26 AM
-- Server version: 10.4.28-MariaDB
-- PHP Version: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `powerpulse_backend`
--

-- --------------------------------------------------------

--
-- Table structure for table `active_recharge`
--

CREATE TABLE `active_recharge` (
  `id` int(11) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `plan_id` int(11) NOT NULL,
  `plan_name` varchar(100) DEFAULT NULL,
  `plan_price` float DEFAULT NULL,
  `total_units` float DEFAULT NULL,
  `used_units` float DEFAULT NULL,
  `remaining_units` float DEFAULT NULL,
  `validity_days` int(11) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `recharge_date` datetime DEFAULT NULL,
  `expiry_date` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `admin`
--

CREATE TABLE `admin` (
  `id` int(11) NOT NULL,
  `full_name` varchar(120) NOT NULL,
  `org_name` varchar(180) NOT NULL,
  `board_id` varchar(80) NOT NULL,
  `email` varchar(180) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `admin`
--

INSERT INTO `admin` (`id`, `full_name`, `org_name`, `board_id`, `email`, `password_hash`, `created_at`) VALUES
(1, 'rajesh', 'chennai', 'UB-838-2211', 'rajeshwarareddy85@gmail.com', '$2b$12$6gEc7Az2DNfzY5qRC8aekOt442kKG3A229FHayxiyLF1fPhVXdOoK', '2026-03-04 16:52:23'),
(2, 'hduidid', 'jjdjd', 'gash', 'ameish@gmail.com', '$2b$12$d9TXB3hOAs8t9URckL.6suILOn3kv/FKoWE1f1QuwPRjnJ0zDulCG', '2026-03-05 18:14:03'),
(3, 'raju', 'nandyala', 'UB-733-8397', 'raju@gmail.com', '$2b$12$5HX2QORbDWQ2c/tiX.Qyk.ctm4obSbpYFvndLCbornaZnxPU5OrDS', '2026-03-10 16:19:01'),
(4, 'yerva rajeshwara reddy yerva', 'kurnool', '123456', 'raj@gmail.com', '$2b$12$5eupk8VPrGomNAr6HFReme0KdqzcitsOCo9l66SMUuKNTxVMPj.Zq', '2026-03-14 05:24:00'),
(5, 'rajeshwara', 'kurnool', '987654', 'rajesh@gmail.com', '$2b$12$coTg64DWbBdv8pLYmNc8x.p8zBUR616b4kLnb4aMXjK9FAgXSIP0y', '2026-03-17 08:10:56');

-- --------------------------------------------------------

--
-- Table structure for table `alert`
--

CREATE TABLE `alert` (
  `id` int(11) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `alert_type` varchar(50) DEFAULT NULL,
  `title` varchar(100) DEFAULT NULL,
  `message` text DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `alert`
--

INSERT INTO `alert` (`id`, `consumer_no`, `alert_type`, `title`, `message`, `is_read`, `created_at`) VALUES
(1, 'CN10024', 'NEW_MESSAGE', 'New Admin Message', 'hello', 0, '2026-03-13 16:29:04'),
(2, 'CN1004', 'NEW_MESSAGE', 'New Admin Message', 'hello', 0, '2026-03-13 16:41:35');

-- --------------------------------------------------------

--
-- Table structure for table `board_usage_record`
--

CREATE TABLE `board_usage_record` (
  `id` int(11) NOT NULL,
  `consumer_id` int(11) NOT NULL,
  `reading_month` int(11) NOT NULL,
  `reading_year` int(11) NOT NULL,
  `previous_reading` float NOT NULL,
  `current_reading` float NOT NULL,
  `units_used` float NOT NULL,
  `source_file` varchar(255) DEFAULT NULL,
  `imported_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `chat_message`
--

CREATE TABLE `chat_message` (
  `id` int(11) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `sender_role` varchar(20) NOT NULL,
  `message` text NOT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `chat_message`
--

INSERT INTO `chat_message` (`id`, `consumer_no`, `sender_role`, `message`, `is_read`, `created_at`) VALUES
(1, 'CN10024', 'ADMIN', 'hello', 0, '2026-03-13 16:29:04'),
(2, 'CN1004', 'ADMIN', 'hello', 0, '2026-03-13 16:41:35');

-- --------------------------------------------------------

--
-- Table structure for table `consumer`
--

CREATE TABLE `consumer` (
  `id` int(11) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `consumer_name` varchar(120) NOT NULL,
  `mandal` varchar(120) NOT NULL,
  `sector_type` varchar(50) NOT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `daily_usage_input`
--

CREATE TABLE `daily_usage_input` (
  `id` int(11) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `usage_date` date NOT NULL,
  `usage_kwh` float NOT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `daily_usage_input`
--

INSERT INTO `daily_usage_input` (`id`, `consumer_no`, `usage_date`, `usage_kwh`, `created_at`) VALUES
(1, 'CN000001', '2026-03-07', 12, '2026-03-07 11:29:37'),
(2, 'CN1002', '2026-03-07', 12, '2026-03-07 11:52:20'),
(3, 'CN1003', '2026-03-07', 15, '2026-03-07 11:53:10'),
(5, 'CN1002', '2026-02-01', 10, '2026-03-07 17:37:29'),
(6, 'CN1002', '2026-02-02', 11, '2026-03-07 17:37:29'),
(7, 'CN1002', '2026-02-03', 12, '2026-03-07 17:37:29'),
(8, 'CN1002', '2026-02-04', 13, '2026-03-07 17:37:29'),
(9, 'CN1002', '2026-02-05', 14, '2026-03-07 17:37:29'),
(10, 'CN1002', '2026-02-06', 12, '2026-03-07 17:37:29'),
(11, 'CN1002', '2026-02-07', 11, '2026-03-07 17:37:29'),
(12, 'CN1002', '2026-02-08', 15, '2026-03-07 17:37:29'),
(13, 'CN1002', '2026-02-09', 16, '2026-03-07 17:37:29'),
(14, 'CN1002', '2026-02-10', 14, '2026-03-07 17:37:29'),
(15, 'CN1002', '2026-02-11', 13, '2026-03-07 17:37:29'),
(16, 'CN1002', '2026-02-12', 12, '2026-03-07 17:37:29'),
(17, 'CN1002', '2026-02-13', 11, '2026-03-07 17:37:29'),
(18, 'CN1002', '2026-02-14', 10, '2026-03-07 17:37:29'),
(19, 'CN1002', '2026-02-15', 12, '2026-03-07 17:37:29'),
(20, 'CN1002', '2026-02-16', 13, '2026-03-07 17:37:29'),
(21, 'CN1002', '2026-02-17', 14, '2026-03-07 17:37:29'),
(22, 'CN1002', '2026-02-18', 15, '2026-03-07 17:37:29'),
(23, 'CN1002', '2026-02-19', 16, '2026-03-07 17:37:29'),
(24, 'CN1002', '2026-02-20', 17, '2026-03-07 17:37:29'),
(25, 'CN1002', '2026-02-21', 18, '2026-03-07 17:37:29'),
(26, 'CN1002', '2026-02-22', 16, '2026-03-07 17:37:29'),
(27, 'CN1002', '2026-02-23', 15, '2026-03-07 17:37:29'),
(28, 'CN1002', '2026-02-24', 14, '2026-03-07 17:37:29'),
(29, 'CN1002', '2026-02-25', 13, '2026-03-07 17:37:29'),
(30, 'CN1002', '2026-02-26', 12, '2026-03-07 17:37:29'),
(31, 'CN1002', '2026-02-27', 11, '2026-03-07 17:37:29'),
(32, 'CN1002', '2026-02-28', 10, '2026-03-07 17:37:29'),
(33, 'CN1002', '2026-03-01', 12, '2026-03-07 17:37:29'),
(34, 'CN1002', '2026-03-02', 14, '2026-03-07 17:37:29'),
(36, 'CN1003', '2026-02-01', 15, '2026-03-07 17:40:05'),
(38, 'CN1003', '2026-02-02', 14, '2026-03-07 17:40:05'),
(40, 'CN1003', '2026-02-03', 16, '2026-03-07 17:40:05'),
(42, 'CN1003', '2026-02-04', 15, '2026-03-07 17:40:05'),
(44, 'CN1003', '2026-02-05', 17, '2026-03-07 17:40:05'),
(46, 'CN1003', '2026-02-06', 16, '2026-03-07 17:40:05'),
(48, 'CN1003', '2026-02-07', 18, '2026-03-07 17:40:05'),
(50, 'CN1003', '2026-02-08', 17, '2026-03-07 17:40:05'),
(52, 'CN1003', '2026-02-09', 19, '2026-03-07 17:40:05'),
(54, 'CN1003', '2026-02-10', 18, '2026-03-07 17:40:05'),
(56, 'CN1003', '2026-02-11', 17, '2026-03-07 17:40:05'),
(58, 'CN1003', '2026-02-12', 16, '2026-03-07 17:40:05'),
(60, 'CN1003', '2026-02-13', 15, '2026-03-07 17:40:05'),
(62, 'CN1003', '2026-02-14', 14, '2026-03-07 17:40:05'),
(64, 'CN1003', '2026-02-15', 16, '2026-03-07 17:40:05'),
(66, 'CN1003', '2026-02-16', 17, '2026-03-07 17:40:05'),
(68, 'CN1003', '2026-02-17', 18, '2026-03-07 17:40:05'),
(70, 'CN1003', '2026-02-18', 19, '2026-03-07 17:40:05'),
(72, 'CN1003', '2026-02-19', 20, '2026-03-07 17:40:05'),
(74, 'CN1003', '2026-02-20', 18, '2026-03-07 17:40:05'),
(76, 'CN1003', '2026-02-21', 17, '2026-03-07 17:40:05'),
(78, 'CN1003', '2026-02-22', 16, '2026-03-07 17:40:05'),
(80, 'CN1003', '2026-02-23', 15, '2026-03-07 17:40:05'),
(82, 'CN1003', '2026-02-24', 14, '2026-03-07 17:40:05'),
(84, 'CN1003', '2026-02-25', 13, '2026-03-07 17:40:05'),
(86, 'CN1003', '2026-02-26', 12, '2026-03-07 17:40:05'),
(88, 'CN1003', '2026-02-27', 14, '2026-03-07 17:40:05'),
(90, 'CN1003', '2026-02-28', 15, '2026-03-07 17:40:05'),
(92, 'CN1003', '2026-03-01', 16, '2026-03-07 17:40:05'),
(94, 'CN1003', '2026-03-02', 17, '2026-03-07 17:40:05'),
(95, 'CN1002', '2026-03-08', 85, '2026-03-08 04:21:40'),
(127, 'CN1004', '2026-02-01', 15.8, '2026-03-08 14:13:34'),
(128, 'CN1004', '2026-02-02', 16.1, '2026-03-08 14:13:34'),
(129, 'CN1004', '2026-02-03', 15.9, '2026-03-08 14:13:34'),
(130, 'CN1004', '2026-02-04', 16.4, '2026-03-08 14:13:34'),
(131, 'CN1004', '2026-02-05', 16, '2026-03-08 14:13:34'),
(132, 'CN1004', '2026-02-06', 16.3, '2026-03-08 14:13:34'),
(133, 'CN1004', '2026-02-07', 15.7, '2026-03-08 14:13:34'),
(134, 'CN1004', '2026-02-08', 16.5, '2026-03-08 14:13:34'),
(135, 'CN1004', '2026-02-09', 16.2, '2026-03-08 14:13:34'),
(136, 'CN1004', '2026-02-10', 15.8, '2026-03-08 14:13:34'),
(137, 'CN1004', '2026-02-11', 16.6, '2026-03-08 14:13:34'),
(138, 'CN1004', '2026-02-12', 61.1, '2026-03-08 14:13:34'),
(139, 'CN1004', '2026-02-13', 15.9, '2026-03-08 14:13:34'),
(140, 'CN1004', '2026-02-14', 62.7, '2026-03-08 14:13:34'),
(141, 'CN1004', '2026-02-15', 62.3, '2026-03-08 14:13:34'),
(142, 'CN1004', '2026-02-16', 63, '2026-03-08 14:13:34'),
(143, 'CN1004', '2026-02-17', 63.4, '2026-03-08 14:13:34'),
(144, 'CN1004', '2026-02-18', 53.8, '2026-03-08 14:13:34'),
(145, 'CN1004', '2026-02-19', 64.2, '2026-03-08 14:13:34'),
(146, 'CN1004', '2026-02-20', 65.5, '2026-03-08 14:13:34'),
(147, 'CN1004', '2026-02-21', 55.9, '2026-03-08 14:13:34'),
(148, 'CN1004', '2026-02-22', 63.3, '2026-03-08 14:13:34'),
(149, 'CN1004', '2026-02-23', 66.1, '2026-03-08 14:13:34'),
(150, 'CN1004', '2026-02-24', 65.6, '2026-03-08 14:13:34'),
(151, 'CN1004', '2026-02-25', 57.7, '2026-03-08 14:13:34'),
(152, 'CN1004', '2026-02-26', 64.4, '2026-03-08 14:13:34'),
(153, 'CN1004', '2026-02-27', 64, '2026-03-08 14:13:34'),
(154, 'CN1004', '2026-02-28', 63.2, '2026-03-08 14:13:34'),
(155, 'CN1004', '2026-03-08', 56.82, '2026-03-08 08:44:55'),
(156, 'CN1004', '2026-01-01', 59.8, '2026-03-08 14:16:51'),
(157, 'CN1005', '2026-02-01', 5.8, '2026-03-08 15:47:37'),
(158, 'CN1005', '2026-02-02', 6.1, '2026-03-08 15:47:37'),
(159, 'CN1005', '2026-02-03', 5.9, '2026-03-08 15:47:37'),
(160, 'CN1005', '2026-02-04', 6.4, '2026-03-08 15:47:37'),
(161, 'CN1005', '2026-02-05', 6, '2026-03-08 15:47:37'),
(162, 'CN1005', '2026-02-06', 6.3, '2026-03-08 15:47:37'),
(163, 'CN1005', '2026-02-07', 5.7, '2026-03-08 15:47:37'),
(164, 'CN1005', '2026-02-08', 6.5, '2026-03-08 15:47:37'),
(165, 'CN1005', '2026-02-09', 6.2, '2026-03-08 15:47:37'),
(166, 'CN1005', '2026-02-10', 5.8, '2026-03-08 15:47:37'),
(167, 'CN1005', '2026-02-11', 6.6, '2026-03-08 15:47:37'),
(168, 'CN1005', '2026-02-12', 6.1, '2026-03-08 15:47:37'),
(169, 'CN1005', '2026-02-13', 5.9, '2026-03-08 15:47:37'),
(170, 'CN1005', '2026-02-14', 6.7, '2026-03-08 15:47:37'),
(171, 'CN1005', '2026-02-15', 6.3, '2026-03-08 15:47:37'),
(172, 'CN1005', '2026-02-16', 6, '2026-03-08 15:47:37'),
(173, 'CN1005', '2026-02-17', 6.4, '2026-03-08 15:47:37'),
(174, 'CN1005', '2026-02-18', 5.8, '2026-03-08 15:47:37'),
(175, 'CN1005', '2026-02-19', 6.2, '2026-03-08 15:47:37'),
(176, 'CN1005', '2026-02-20', 6.5, '2026-03-08 15:47:37'),
(177, 'CN1005', '2026-02-21', 5.9, '2026-03-08 15:47:37'),
(178, 'CN1005', '2026-02-22', 6.3, '2026-03-08 15:47:37'),
(179, 'CN1005', '2026-02-23', 6.1, '2026-03-08 15:47:37'),
(180, 'CN1005', '2026-02-24', 6.6, '2026-03-08 15:47:37'),
(181, 'CN1005', '2026-02-25', 5.7, '2026-03-08 15:47:37'),
(182, 'CN1005', '2026-02-26', 6.4, '2026-03-08 15:47:37'),
(183, 'CN1005', '2026-02-27', 6, '2026-03-08 15:47:37'),
(184, 'CN1005', '2026-02-28', 6.2, '2026-03-08 15:47:37'),
(185, 'CN1005', '2026-03-01', 6.4, '2026-03-08 15:47:37'),
(186, 'CN1005', '2026-03-02', 6.1, '2026-03-08 15:47:37'),
(187, 'CN1005', '2026-03-03', 5.9, '2026-03-08 15:47:37'),
(188, 'CN1005', '2026-03-04', 6.5, '2026-03-08 15:47:37'),
(189, 'CN1005', '2026-03-05', 6.2, '2026-03-08 15:47:37'),
(190, 'CN1005', '2026-03-06', 6, '2026-03-08 15:47:37'),
(191, 'CN1005', '2026-03-07', 6.3, '2026-03-08 15:47:37'),
(192, 'CN1005', '2026-03-08', 6.1, '2026-03-08 15:47:37'),
(193, 'CN1005', '2026-03-09', 5.8, '2026-03-09 15:21:57'),
(194, 'CN1005', '2026-03-14', 34, '2026-03-14 05:29:47'),
(195, 'CN1005', '2026-03-15', 12, '2026-03-15 05:22:54'),
(196, 'CN1005', '2026-03-16', 35, '2026-03-16 15:46:54'),
(197, 'CN1005', '2026-03-17', 2.5, '2026-03-17 09:28:23');

-- --------------------------------------------------------

--
-- Table structure for table `live_mandal_usage`
--

CREATE TABLE `live_mandal_usage` (
  `id` int(11) NOT NULL,
  `mandal` varchar(120) NOT NULL,
  `reading_time` datetime NOT NULL,
  `current_month_usage` float NOT NULL,
  `today_usage` float NOT NULL,
  `current_load` float NOT NULL,
  `source` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `live_mandal_usage`
--

INSERT INTO `live_mandal_usage` (`id`, `mandal`, `reading_time`, `current_month_usage`, `today_usage`, `current_load`, `source`) VALUES
(1, 'ChennaiSouth', '2026-03-07 06:59:47', 12540.5, 420.75, 88.2, 'board_api'),
(2, 'Adoni', '2026-03-11 21:52:37', 4280.5, 142.3, 318.75, 'SMART_METER'),
(3, 'Adoni', '2026-03-11 21:52:37', 4315.2, 155.4, 326.1, 'SMART_METER'),
(4, 'Nandyal', '2026-03-11 21:52:37', 3892.75, 128.6, 287.45, 'SMART_METER'),
(5, 'Nandyal', '2026-03-11 21:52:37', 3925.1, 136.2, 294.8, 'SMART_METER'),
(6, 'Dhone', '2026-03-11 21:52:37', 2765.4, 98.75, 210.55, 'SMART_METER'),
(7, 'Dhone', '2026-03-11 21:52:37', 2810.9, 104.2, 216.3, 'SMART_METER'),
(8, 'Yemmiganur', '2026-03-11 21:52:37', 3522.3, 121.4, 268.9, 'SMART_METER'),
(9, 'Yemmiganur', '2026-03-11 21:52:37', 3578.85, 129.1, 274.65, 'SMART_METER'),
(10, 'Atmakur', '2026-03-11 21:52:37', 2418.6, 86.25, 192.4, 'SMART_METER'),
(11, 'Atmakur', '2026-03-11 21:52:37', 2460.75, 91.8, 198.15, 'SMART_METER'),
(12, 'Allagadda', '2026-03-11 21:52:37', 2986.2, 110.45, 228.7, 'SMART_METER'),
(13, 'Allagadda', '2026-03-11 21:52:37', 3035.55, 116.3, 234.95, 'SMART_METER'),
(14, 'Koilkuntla', '2026-03-11 21:52:37', 2654.1, 95.2, 205.8, 'SMART_METER'),
(15, 'Koilkuntla', '2026-03-11 21:52:37', 2698.45, 101.15, 211.9, 'SMART_METER'),
(16, 'Kodumur', '2026-03-11 21:52:37', 2235.8, 79.6, 184.25, 'SMART_METER'),
(17, 'Kodumur', '2026-03-11 21:52:37', 2279.35, 84.9, 189.7, 'SMART_METER'),
(18, 'Pattikonda', '2026-03-11 21:52:37', 3120.45, 118.25, 242.15, 'SMART_METER'),
(19, 'Pattikonda', '2026-03-11 21:52:37', 3168.9, 123.7, 248.35, 'SMART_METER'),
(20, 'Alur', '2026-03-11 21:52:37', 2055.25, 73.4, 171.2, 'SMART_METER'),
(21, 'Alur', '2026-03-11 21:52:37', 2099.6, 78.1, 176.85, 'SMART_METER');

-- --------------------------------------------------------

--
-- Table structure for table `password_reset_otp`
--

CREATE TABLE `password_reset_otp` (
  `id` int(11) NOT NULL,
  `role` varchar(10) NOT NULL,
  `email` varchar(180) NOT NULL,
  `org_name` varchar(180) DEFAULT NULL,
  `otp_hash` varchar(255) NOT NULL,
  `expires_at` datetime NOT NULL,
  `verified_at` datetime DEFAULT NULL,
  `reset_token_hash` varchar(255) DEFAULT NULL,
  `reset_expires_at` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `password_reset_otp`
--

INSERT INTO `password_reset_otp` (`id`, `role`, `email`, `org_name`, `otp_hash`, `expires_at`, `verified_at`, `reset_token_hash`, `reset_expires_at`, `created_at`) VALUES
(40, 'user', 'rajeshwarareddy85@gmail.com', NULL, '9d3fb57613e93ba11a1680779e0bdd469160f0b4a3c2a1c61f97901872d3b223', '2026-03-06 16:24:45', NULL, NULL, NULL, '2026-03-06 16:14:45');

-- --------------------------------------------------------

--
-- Table structure for table `recharge_order`
--

CREATE TABLE `recharge_order` (
  `id` int(11) NOT NULL,
  `order_ref` varchar(50) NOT NULL,
  `consumer_no` varchar(50) NOT NULL,
  `plan_id` int(11) DEFAULT NULL,
  `plan_name_snapshot` varchar(100) DEFAULT NULL,
  `units_snapshot` float DEFAULT NULL,
  `validity_days_snapshot` int(11) DEFAULT NULL,
  `base_amount` float NOT NULL,
  `tax_amount` float DEFAULT NULL,
  `total_amount` float NOT NULL,
  `payment_method` varchar(20) DEFAULT NULL,
  `payment_status` varchar(20) DEFAULT NULL,
  `transaction_ref` varchar(100) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `recharge_plan`
--

CREATE TABLE `recharge_plan` (
  `id` int(11) NOT NULL,
  `plan_name` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `validity_days` int(11) NOT NULL,
  `amount` float NOT NULL,
  `units` float NOT NULL,
  `status` varchar(20) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `rate_per_unit` float DEFAULT NULL,
  `tag` varchar(50) DEFAULT NULL,
  `is_recommended` tinyint(1) DEFAULT 0,
  `is_active` tinyint(1) DEFAULT 1,
  `display_order` int(11) DEFAULT 0,
  `updated_at` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `recharge_plan`
--

INSERT INTO `recharge_plan` (`id`, `plan_name`, `description`, `validity_days`, `amount`, `units`, `status`, `created_at`, `rate_per_unit`, `tag`, `is_recommended`, `is_active`, `display_order`, `updated_at`) VALUES
(1, 'Starter 10', 'Good for very low usage users', 7, 150, 10, 'ACTIVE', '2026-03-11 21:05:52', 15, 'STARTER', 0, 1, 1, '2026-03-11 21:05:52'),
(2, 'Starter 20', 'Low usage short validity plan', 10, 280, 20, 'ACTIVE', '2026-03-11 21:05:52', 14, 'STARTER', 0, 1, 2, '2026-03-11 21:05:52'),
(3, 'Mini Saver 30', 'Budget friendly plan', 12, 390, 30, 'ACTIVE', '2026-03-11 21:05:52', 13, 'POPULAR', 0, 1, 3, '2026-03-11 21:05:52'),
(4, 'Mini Saver 40', 'Compact plan for small homes', 14, 500, 40, 'ACTIVE', '2026-03-11 21:05:52', 12.5, 'POPULAR', 0, 1, 4, '2026-03-11 21:05:52'),
(5, 'Basic 50', 'Basic recharge for regular usage', 15, 600, 50, 'ACTIVE', '2026-03-11 21:05:52', 12, 'BASIC', 0, 1, 5, '2026-03-11 21:05:52'),
(6, 'Basic 60', 'Slightly higher basic plan', 18, 700, 60, 'ACTIVE', '2026-03-11 21:05:52', 11.67, 'BASIC', 0, 1, 6, '2026-03-11 21:05:52'),
(7, 'Smart 75', 'Smart choice for moderate usage', 20, 850, 75, 'ACTIVE', '2026-03-11 21:05:52', 11.33, 'SMART', 0, 1, 7, '2026-03-11 21:05:52'),
(8, 'Standard 100', 'Standard household plan', 28, 1100, 100, 'ACTIVE', '2026-03-11 21:05:52', 11, 'STANDARD', 0, 1, 8, '2026-03-11 21:05:52'),
(9, 'Value 120', 'Value pack for mid-level users', 28, 1280, 120, 'ACTIVE', '2026-03-11 21:05:52', 10.67, 'VALUE', 0, 1, 9, '2026-03-11 21:05:52'),
(10, 'Value 150', 'Good value for families', 30, 1550, 150, 'ACTIVE', '2026-03-11 21:05:52', 10.33, 'VALUE', 0, 1, 10, '2026-03-11 21:05:52'),
(11, 'Power 180', 'Better plan for higher usage', 30, 1800, 180, 'ACTIVE', '2026-03-11 21:05:52', 10, 'POWER', 0, 1, 11, '2026-03-11 21:05:52'),
(12, 'PowerPack 200', 'Perfect for predicted usage', 30, 1950, 200, 'ACTIVE', '2026-03-11 21:05:52', 9.75, 'BEST VALUE', 1, 1, 12, '2026-03-11 21:05:52'),
(13, 'Family 220', 'Suitable for medium family homes', 35, 2100, 220, 'ACTIVE', '2026-03-11 21:05:52', 9.55, 'FAMILY', 0, 1, 13, '2026-03-11 21:05:52'),
(14, 'Family 250', 'Stable family pack', 35, 2350, 250, 'ACTIVE', '2026-03-11 21:05:52', 9.4, 'FAMILY', 0, 1, 14, '2026-03-11 21:05:52'),
(15, 'Pro 300', 'High usage professional plan', 40, 2750, 300, 'ACTIVE', '2026-03-11 21:05:52', 9.17, 'PRO', 0, 1, 15, '2026-03-11 21:05:52'),
(16, 'Pro Plus 350', 'Extended high usage plan', 45, 3150, 350, 'ACTIVE', '2026-03-11 21:05:52', 9, 'PRO+', 0, 1, 16, '2026-03-11 21:05:52'),
(17, 'Mega 400', 'Large home usage plan', 45, 3500, 400, 'ACTIVE', '2026-03-11 21:05:52', 8.75, 'MEGA', 0, 1, 17, '2026-03-11 21:05:52'),
(18, 'Mega Saver 450', 'Big saver for large usage', 50, 3850, 450, 'ACTIVE', '2026-03-11 21:05:52', 8.56, 'MEGA SAVER', 0, 1, 18, '2026-03-11 21:05:52'),
(19, 'Ultra 500', 'Long validity and high units', 60, 4200, 500, 'ACTIVE', '2026-03-11 21:05:52', 8.4, 'ULTRA', 0, 1, 19, '2026-03-11 21:05:52'),
(20, 'Ultra Max 600', 'Maximum units best for heavy users', 75, 4950, 600, 'ACTIVE', '2026-03-11 21:05:52', 8.25, 'ULTRA MAX', 0, 1, 20, '2026-03-11 21:05:52');

-- --------------------------------------------------------

--
-- Table structure for table `system_settings`
--

CREATE TABLE `system_settings` (
  `id` int(11) NOT NULL,
  `one_unit_cost` float NOT NULL,
  `currency` varchar(10) NOT NULL,
  `updated_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `system_settings`
--

INSERT INTO `system_settings` (`id`, `one_unit_cost`, `currency`, `updated_at`) VALUES
(1, 10, 'INR', '2026-03-09 15:19:38');

-- --------------------------------------------------------

--
-- Table structure for table `usage_predict_plan`
--

CREATE TABLE `usage_predict_plan` (
  `id` int(11) NOT NULL,
  `plan_name` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `validity_days` int(11) NOT NULL,
  `amount` float NOT NULL,
  `units` float NOT NULL,
  `tag` varchar(50) DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `display_order` int(11) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `usage_predict_plan`
--

INSERT INTO `usage_predict_plan` (`id`, `plan_name`, `description`, `validity_days`, `amount`, `units`, `tag`, `is_active`, `display_order`, `created_at`, `updated_at`) VALUES
(1, 'AI Smart 1', 'Suggested for basic usage', 28, 250, 100, NULL, 1, 0, '2026-03-11 16:06:46', '2026-03-11 16:06:46'),
(2, 'AI Pro', 'Based on your high usage pattern', 30, 500, 250, NULL, 1, 0, '2026-03-11 16:06:46', '2026-03-11 16:06:46'),
(3, 'AI Family Saver', 'Optimized for multi-device homes', 90, 1200, 650, NULL, 1, 0, '2026-03-11 16:06:46', '2026-03-11 16:06:46');

-- --------------------------------------------------------

--
-- Table structure for table `usage_predict_plans`
--

CREATE TABLE `usage_predict_plans` (
  `id` int(11) NOT NULL,
  `plan_name` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  `predicted_for_units` int(11) NOT NULL,
  `validity_days` int(11) NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `units` int(11) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'ACTIVE',
  `created_at` datetime DEFAULT current_timestamp(),
  `rate_per_unit` decimal(10,2) NOT NULL,
  `tag` varchar(50) DEFAULT NULL,
  `is_recommended` tinyint(1) DEFAULT 0,
  `is_active` tinyint(1) DEFAULT 1,
  `display_order` int(11) DEFAULT 0,
  `updated_at` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `usage_predict_plans`
--

INSERT INTO `usage_predict_plans` (`id`, `plan_name`, `description`, `predicted_for_units`, `validity_days`, `amount`, `units`, `status`, `created_at`, `rate_per_unit`, `tag`, `is_recommended`, `is_active`, `display_order`, `updated_at`) VALUES
(1, 'Predict Saver 90', 'Ideal if your predicted usage is around 80-90 units', 90, 28, 980.00, 90, 'ACTIVE', '2026-03-11 21:12:08', 10.89, 'PREDICTED', 0, 1, 1, '2026-03-11 21:12:08'),
(2, 'Predict Smart 120', 'Recommended for predicted usage near 120 units', 120, 30, 1260.00, 120, 'ACTIVE', '2026-03-11 21:12:08', 10.50, 'SMART MATCH', 0, 1, 2, '2026-03-11 21:12:08'),
(3, 'Predict Value 150', 'Suitable for moderate predicted household usage', 150, 30, 1500.00, 150, 'ACTIVE', '2026-03-11 21:12:08', 10.00, 'POPULAR', 0, 1, 3, '2026-03-11 21:12:08'),
(4, 'Predict Power 180', 'Good match for users with 180 unit prediction', 180, 30, 1710.00, 180, 'ACTIVE', '2026-03-11 21:12:08', 9.50, 'MATCHED', 0, 1, 4, '2026-03-11 21:12:08'),
(5, 'Predict Pro 200', 'Best plan for users with 180-200 unit forecast', 180, 30, 1860.00, 200, 'ACTIVE', '2026-03-11 21:12:08', 9.30, 'BEST VALUE', 1, 1, 5, '2026-03-11 21:12:08'),
(6, 'Predict Family 220', 'Recommended for families with higher monthly forecast', 220, 35, 2000.00, 220, 'ACTIVE', '2026-03-11 21:12:08', 9.09, 'FAMILY', 0, 1, 6, '2026-03-11 21:12:08'),
(7, 'Predict Max 250', 'Balanced option for higher predicted users', 250, 35, 2225.00, 250, 'ACTIVE', '2026-03-11 21:12:08', 8.90, 'HIGH USAGE', 0, 1, 7, '2026-03-11 21:12:08'),
(8, 'Predict Ultra 300', 'Strong option for heavy electricity prediction', 300, 40, 2580.00, 300, 'ACTIVE', '2026-03-11 21:12:08', 8.60, 'ULTRA', 0, 1, 8, '2026-03-11 21:12:08');

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE `user` (
  `id` int(11) NOT NULL,
  `full_name` varchar(120) NOT NULL,
  `email` varchar(180) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `consumer_id` varchar(50) DEFAULT NULL,
  `mandal` varchar(120) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`id`, `full_name`, `email`, `password_hash`, `created_at`, `consumer_id`, `mandal`) VALUES
(12, 'ramesh', 'ramesh@gmail.com', '$2b$12$s7rCJeXWhhfmkJjLN3RvD.xAy1gRQX63X1UQWoPf4KRCg.TmvkAoa', '2026-03-07 11:20:16', 'CN000001', NULL),
(14, 'harsh', 'harsh@gmail.com', '$2b$12$OJp1q6E/UKFBeWvcYVqwRuA4au8ODRxm9J4gkm59ERrEfekCz/89.', '2026-03-07 11:48:47', 'CN1002', NULL),
(15, 'ram', 'ram@gmail.com', '$2b$12$k8ZbfQ.x.Qarp.sGYTm34.81fTN31DXBf7VxrVqfdMiWGVPHqHsjC', '2026-03-07 11:52:48', 'CN1003', NULL),
(16, 'chaitanya', 'chaitanya@gmail.com', '$2b$12$YYTPkmqEAv5//Y/Lldr5e.xkfic/lA1ic4CdXSMCgwiDZGmK5zaiy', '2026-03-08 04:39:41', 'CN1004', 'nandyala'),
(17, 'rajesh', 'rajesh@gmail.com', '$2b$12$TsoamR2QHkk97KUzNApQmO8ojHUAyvqL0gbxYZ53Heoij6WYaF3Am', '2026-03-08 10:15:21', 'CN1005', 'kurnool'),
(33, 'Ramesh Kumar', 'ramesh.kumar01@gmail.com', 'hashed_pw_101', '2026-03-11 21:43:54', 'CN1021', 'Adoni'),
(34, 'Suresh Babu', 'suresh.babu02@gmail.com', 'hashed_pw_102', '2026-03-11 21:43:54', 'CN1022', 'Yemmiganur'),
(35, 'Lakshmi Priya', 'lakshmi.priya03@gmail.com', 'hashed_pw_103', '2026-03-11 21:43:54', 'CN1023', 'Nandyal'),
(36, 'Anil Reddy', 'anil.reddy04@gmail.com', 'hashed_pw_104', '2026-03-11 21:43:54', 'CN10024', 'Banaganapalle'),
(37, 'Keerthana Devi', 'keerthana.devi05@gmail.com', 'hashed_pw_105', '2026-03-11 21:43:54', 'CN1025', 'Dhone'),
(38, 'Harish Kumar', 'harish.kumar06@gmail.com', 'hashed_pw_106', '2026-03-11 21:43:54', 'CN1006', 'Panyam'),
(39, 'Divya Sri', 'divya.sri07@gmail.com', 'hashed_pw_107', '2026-03-11 21:43:54', 'CN1007', 'Atmakur'),
(40, 'Manoj Kumar', 'manoj.kumar08@gmail.com', 'hashed_pw_108', '2026-03-11 21:43:54', 'CN1008', 'Allagadda'),
(41, 'Bhavani Teja', 'bhavani.teja09@gmail.com', 'hashed_pw_109', '2026-03-11 21:43:54', 'CN1009', 'Koilkuntla'),
(42, 'Sravanthi R', 'sravanthi.r10@gmail.com', 'hashed_pw_110', '2026-03-11 21:43:54', 'CN1010', 'Kodumur'),
(43, 'Praveen Goud', 'praveen.goud11@gmail.com', 'hashed_pw_111', '2026-03-11 21:43:54', 'CN1011', 'Pattikonda'),
(44, 'Madhavi Latha', 'madhavi.latha12@gmail.com', 'hashed_pw_112', '2026-03-11 21:43:54', 'CN1012', 'Alur'),
(45, 'Naveen Kumar', 'naveen.kumar13@gmail.com', 'hashed_pw_113', '2026-03-11 21:43:54', 'CN1013', 'Pathikonda'),
(46, 'Sindhu Priya', 'sindhu.priya14@gmail.com', 'hashed_pw_114', '2026-03-11 21:43:54', 'CN1014', 'Kurnool Rural'),
(47, 'Venkatesh Naidu', 'venkatesh.naidu15@gmail.com', 'hashed_pw_115', '2026-03-11 21:43:54', 'CN1015', 'Kallur');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `active_recharge`
--
ALTER TABLE `active_recharge`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_active_recharge_consumer_no` (`consumer_no`);

--
-- Indexes for table `admin`
--
ALTER TABLE `admin`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uniq_admin_org_email` (`org_name`,`email`),
  ADD UNIQUE KEY `uniq_admin_org_boardid` (`org_name`,`board_id`),
  ADD KEY `ix_admin_email` (`email`),
  ADD KEY `ix_admin_org_name` (`org_name`),
  ADD KEY `ix_admin_board_id` (`board_id`);

--
-- Indexes for table `alert`
--
ALTER TABLE `alert`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_alert_consumer_no` (`consumer_no`);

--
-- Indexes for table `board_usage_record`
--
ALTER TABLE `board_usage_record`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uniq_consumer_month_year_usage` (`consumer_id`,`reading_month`,`reading_year`),
  ADD KEY `ix_board_usage_record_reading_month` (`reading_month`),
  ADD KEY `ix_board_usage_record_reading_year` (`reading_year`),
  ADD KEY `ix_board_usage_record_consumer_id` (`consumer_id`);

--
-- Indexes for table `chat_message`
--
ALTER TABLE `chat_message`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_chat_message_consumer_no` (`consumer_no`);

--
-- Indexes for table `consumer`
--
ALTER TABLE `consumer`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `ix_consumer_consumer_no` (`consumer_no`),
  ADD KEY `ix_consumer_sector_type` (`sector_type`),
  ADD KEY `ix_consumer_mandal` (`mandal`);

--
-- Indexes for table `daily_usage_input`
--
ALTER TABLE `daily_usage_input`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uniq_consumer_daily_usage` (`consumer_no`,`usage_date`),
  ADD KEY `ix_daily_usage_input_consumer_no` (`consumer_no`),
  ADD KEY `ix_daily_usage_input_usage_date` (`usage_date`);

--
-- Indexes for table `live_mandal_usage`
--
ALTER TABLE `live_mandal_usage`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `password_reset_otp`
--
ALTER TABLE `password_reset_otp`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ix_password_reset_otp_email` (`email`),
  ADD KEY `ix_password_reset_otp_org_name` (`org_name`);

--
-- Indexes for table `recharge_order`
--
ALTER TABLE `recharge_order`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `ix_recharge_order_order_ref` (`order_ref`),
  ADD KEY `ix_recharge_order_consumer_no` (`consumer_no`);

--
-- Indexes for table `recharge_plan`
--
ALTER TABLE `recharge_plan`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `system_settings`
--
ALTER TABLE `system_settings`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `usage_predict_plan`
--
ALTER TABLE `usage_predict_plan`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `usage_predict_plans`
--
ALTER TABLE `usage_predict_plans`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `user`
--
ALTER TABLE `user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `ix_user_email` (`email`),
  ADD UNIQUE KEY `consumer_id` (`consumer_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `active_recharge`
--
ALTER TABLE `active_recharge`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `admin`
--
ALTER TABLE `admin`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `alert`
--
ALTER TABLE `alert`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `board_usage_record`
--
ALTER TABLE `board_usage_record`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `chat_message`
--
ALTER TABLE `chat_message`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `consumer`
--
ALTER TABLE `consumer`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `daily_usage_input`
--
ALTER TABLE `daily_usage_input`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=198;

--
-- AUTO_INCREMENT for table `live_mandal_usage`
--
ALTER TABLE `live_mandal_usage`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=22;

--
-- AUTO_INCREMENT for table `password_reset_otp`
--
ALTER TABLE `password_reset_otp`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=41;

--
-- AUTO_INCREMENT for table `recharge_order`
--
ALTER TABLE `recharge_order`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `recharge_plan`
--
ALTER TABLE `recharge_plan`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT for table `system_settings`
--
ALTER TABLE `system_settings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `usage_predict_plan`
--
ALTER TABLE `usage_predict_plan`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `usage_predict_plans`
--
ALTER TABLE `usage_predict_plans`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `user`
--
ALTER TABLE `user`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=48;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `board_usage_record`
--
ALTER TABLE `board_usage_record`
  ADD CONSTRAINT `board_usage_record_ibfk_1` FOREIGN KEY (`consumer_id`) REFERENCES `consumer` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
