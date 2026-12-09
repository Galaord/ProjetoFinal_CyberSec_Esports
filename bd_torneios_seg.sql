-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Tempo de geração: 03-Dez-2026 às 18:57
-- Versão do servidor: 10.11.16-MariaDB
-- versão do PHP: 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de dados: `bd_torneios_seg`
--

-- --------------------------------------------------------

--
-- Estrutura da tabela `convites_equipa`
--

CREATE TABLE `convites_equipa` (
  `id` int(11) NOT NULL,
  `equipa_id` int(11) NOT NULL,
  `remetente_id` int(11) NOT NULL,
  `destinatario_id` int(11) NOT NULL,
  `tipo` tinyint(1) NOT NULL COMMENT '0: Convite, 1: Pedido de adesao',
  `data_criacao` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Estrutura da tabela `equipas`
--

CREATE TABLE `equipas` (
  `id` int(11) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `tag` varchar(10) NOT NULL,
  `pais` varchar(60) DEFAULT NULL,
  `vitorias` int(11) NOT NULL DEFAULT 0,
  `derrotas` int(11) NOT NULL DEFAULT 0,
  `criador_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `equipas`
--

INSERT INTO `equipas` (`id`, `nome`, `tag`, `pais`, `vitorias`, `derrotas`, `criador_id`) VALUES
(1, 'Lusitanos Gaming', 'LUS', 'Portugal', 5, 1, 1),
(2, 'Brazil Storm', 'BST', 'Brasil', 1, 4, 6),
(3, 'European Wolves', 'EUW', 'Alemanha', 5, 1, 11),
(4, 'Atlantic Five', 'ATF', 'Portugal', 1, 4, 16),
(5, 'Nordic Valkyries', 'NDV', 'Suécia', 1, 2, 21),
(6, 'Iberia Strike', 'IBR', 'Espanha', 3, 1, 26),
(7, 'Andes Titans', 'ADT', 'Chile', 0, 2, 31),
(8, 'Alpine Apex', 'APX', 'Suíça', 2, 1, 36),
(9, 'Balkan Force', 'BKF', 'Sérvia', 0, 2, 41),
(10, 'Pacific Surge', 'PCS', 'Canadá', 1, 2, 46),
(11, 'Medusa Squad', 'MDS', 'Itália', 3, 0, 51),
(12, 'Celtic Vanguard', 'CLV', 'Irlanda', 0, 2, 56),
(13, 'Equipa Teste', 'TES', 'Áustria', 0, 0, 61);

-- --------------------------------------------------------

--
-- Estrutura da tabela `estatisticas_jogador`
--

CREATE TABLE `estatisticas_jogador` (
  `id` int(11) NOT NULL,
  `partida_mapa_id` int(11) NOT NULL,
  `jogador_id` int(11) NOT NULL,
  `kills` int(11) NOT NULL DEFAULT 0,
  `deaths` int(11) NOT NULL DEFAULT 0,
  `assists` int(11) NOT NULL DEFAULT 0,
  `mvps` int(11) NOT NULL DEFAULT 0,
  `dano_total` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `estatisticas_jogador`
--

INSERT INTO `estatisticas_jogador` (`id`, `partida_mapa_id`, `jogador_id`, `kills`, `deaths`, `assists`, `mvps`, `dano_total`) VALUES
(1, 1, 1, 18, 13, 9, 3, 1845),
(2, 1, 2, 23, 13, 8, 1, 2275),
(3, 1, 3, 21, 16, 5, 2, 2040),
(4, 1, 4, 22, 15, 6, 3, 2090),
(5, 1, 5, 18, 11, 10, 1, 2070),
(6, 1, 6, 13, 18, 10, 1, 1550),
(7, 1, 7, 18, 18, 5, 0, 1980),
(8, 1, 8, 16, 21, 6, 1, 1745),
(9, 1, 9, 17, 20, 7, 0, 1795),
(10, 1, 10, 13, 16, 11, 1, 1370),
(11, 2, 11, 18, 11, 7, 2, 1980),
(12, 2, 12, 18, 12, 6, 3, 1935),
(13, 2, 13, 22, 15, 7, 1, 2270),
(14, 2, 14, 18, 13, 4, 2, 1845),
(15, 2, 15, 19, 10, 8, 3, 1895),
(16, 2, 16, 13, 16, 8, 0, 1280),
(17, 2, 17, 13, 17, 7, 1, 1235),
(18, 2, 18, 17, 20, 4, 0, 1975),
(19, 2, 19, 13, 18, 5, 1, 1550),
(20, 2, 20, 14, 15, 9, 0, 1600),
(21, 3, 1, 22, 14, 7, 2, 2180),
(22, 3, 2, 23, 14, 6, 3, 2230),
(23, 3, 3, 21, 17, 7, 1, 1995),
(24, 3, 4, 22, 15, 8, 2, 2450),
(25, 3, 5, 18, 12, 8, 3, 2025),
(26, 3, 11, 17, 19, 9, 0, 1660),
(27, 3, 12, 18, 19, 8, 1, 1710),
(28, 3, 13, 16, 22, 5, 0, 1880),
(29, 3, 14, 17, 20, 6, 1, 1930),
(30, 3, 15, 13, 17, 10, 0, 1505),
(31, 4, 1, 18, 12, 8, 3, 1980),
(32, 4, 2, 23, 12, 7, 1, 2410),
(33, 4, 3, 21, 15, 8, 2, 2175),
(34, 4, 4, 17, 14, 5, 3, 1750),
(35, 4, 5, 19, 11, 9, 1, 1895),
(36, 4, 21, 13, 17, 8, 1, 1415),
(37, 4, 22, 18, 17, 7, 0, 1845),
(38, 4, 23, 16, 20, 8, 1, 1610),
(39, 4, 24, 12, 19, 5, 0, 1185),
(40, 4, 25, 14, 16, 9, 1, 1330),
(41, 5, 1, 18, 11, 8, 1, 1755),
(42, 5, 2, 18, 11, 7, 2, 1710),
(43, 5, 3, 22, 14, 4, 3, 2450),
(44, 5, 4, 18, 13, 5, 1, 2025),
(45, 5, 5, 14, 9, 9, 2, 1600),
(46, 5, 21, 13, 16, 8, 0, 1595),
(47, 5, 22, 13, 16, 7, 1, 1550),
(48, 5, 23, 17, 19, 4, 0, 1885),
(49, 5, 24, 13, 18, 5, 1, 1460),
(50, 5, 25, 9, 14, 9, 0, 1035),
(51, 6, 26, 19, 14, 8, 3, 2120),
(52, 6, 27, 24, 14, 6, 1, 2550),
(53, 6, 28, 23, 18, 7, 2, 2410),
(54, 6, 29, 24, 16, 8, 3, 2460),
(55, 6, 30, 20, 13, 9, 1, 2035),
(56, 6, 31, 14, 19, 9, 1, 1420),
(57, 6, 32, 19, 19, 7, 0, 1850),
(58, 6, 33, 18, 23, 8, 1, 1710),
(59, 6, 34, 19, 21, 5, 0, 2165),
(60, 6, 35, 15, 18, 10, 1, 1740),
(61, 7, 26, 15, 19, 8, 1, 1515),
(62, 7, 27, 16, 19, 7, 0, 1565),
(63, 7, 28, 19, 22, 8, 1, 1805),
(64, 7, 29, 15, 20, 5, 0, 1785),
(65, 7, 30, 16, 17, 9, 1, 1835),
(66, 7, 31, 20, 14, 9, 3, 2170),
(67, 7, 32, 21, 14, 8, 1, 2220),
(68, 7, 33, 24, 17, 5, 2, 2460),
(69, 7, 34, 20, 15, 6, 3, 2035),
(70, 7, 35, 21, 12, 10, 1, 2085),
(71, 8, 26, 22, 13, 9, 2, 2360),
(72, 8, 27, 22, 13, 8, 3, 2315),
(73, 8, 28, 20, 16, 5, 1, 2080),
(74, 8, 29, 21, 15, 6, 2, 2130),
(75, 8, 30, 17, 11, 10, 3, 1705),
(76, 8, 31, 17, 18, 10, 1, 1660),
(77, 8, 32, 17, 18, 5, 0, 1615),
(78, 8, 33, 15, 21, 6, 1, 1785),
(79, 8, 34, 16, 20, 7, 0, 1835),
(80, 8, 35, 12, 16, 11, 1, 1410),
(81, 9, 1, 20, 14, 10, 2, 2260),
(82, 9, 2, 25, 14, 8, 3, 2690),
(83, 9, 3, 24, 18, 5, 1, 2550),
(84, 9, 4, 20, 16, 6, 2, 2125),
(85, 9, 5, 21, 13, 11, 3, 2175),
(86, 9, 26, 15, 19, 11, 1, 1470),
(87, 9, 27, 20, 19, 5, 0, 1900),
(88, 9, 28, 19, 23, 6, 1, 2165),
(89, 9, 29, 15, 21, 7, 0, 1740),
(90, 9, 30, 16, 18, 12, 1, 1790),
(91, 10, 1, 16, 18, 10, 1, 1655),
(92, 10, 2, 16, 18, 5, 0, 1610),
(93, 10, 3, 19, 21, 6, 1, 1850),
(94, 10, 4, 15, 20, 7, 0, 1425),
(95, 10, 5, 11, 16, 11, 1, 1405),
(96, 10, 26, 21, 13, 7, 1, 2220),
(97, 10, 27, 21, 13, 6, 2, 2175),
(98, 10, 28, 24, 16, 7, 3, 2415),
(99, 10, 29, 20, 15, 8, 1, 1990),
(100, 10, 30, 16, 11, 8, 2, 1565),
(101, 11, 1, 14, 19, 8, 0, 1645),
(102, 11, 2, 19, 19, 6, 1, 2075),
(103, 11, 3, 18, 23, 7, 0, 1935),
(104, 11, 4, 19, 21, 8, 1, 1985),
(105, 11, 5, 15, 18, 9, 0, 1560),
(106, 11, 26, 19, 14, 9, 2, 1805),
(107, 11, 27, 24, 14, 7, 3, 2640),
(108, 11, 28, 23, 18, 8, 1, 2500),
(109, 11, 29, 24, 16, 5, 2, 2550),
(110, 11, 30, 20, 13, 10, 3, 2125),
(111, 12, 6, 17, 10, 8, 1, 1885),
(112, 12, 7, 16, 10, 7, 2, 1745),
(113, 12, 8, 20, 13, 4, 3, 2080),
(114, 12, 9, 16, 12, 5, 1, 1655),
(115, 12, 10, 18, 9, 8, 2, 1800),
(116, 12, 36, 12, 15, 6, 0, 1275),
(117, 12, 37, 11, 15, 5, 1, 1135),
(118, 12, 38, 15, 18, 6, 0, 1470),
(119, 12, 39, 11, 17, 7, 1, 1045),
(120, 12, 40, 13, 14, 6, 0, 1595),
(121, 13, 6, 21, 12, 10, 2, 2040),
(122, 13, 7, 21, 12, 5, 3, 1995),
(123, 13, 8, 19, 15, 6, 1, 2165),
(124, 13, 9, 20, 14, 7, 2, 2215),
(125, 13, 10, 17, 11, 11, 3, 1885),
(126, 13, 36, 16, 17, 8, 1, 1835),
(127, 13, 37, 16, 17, 7, 0, 1790),
(128, 13, 38, 14, 20, 8, 1, 1555),
(129, 13, 39, 15, 19, 5, 0, 1605),
(130, 13, 40, 12, 16, 9, 1, 1275),
(131, 14, 11, 19, 13, 8, 2, 1805),
(132, 14, 12, 24, 13, 7, 3, 2640),
(133, 14, 13, 22, 16, 8, 1, 2405),
(134, 14, 14, 18, 15, 5, 2, 1980),
(135, 14, 15, 19, 11, 9, 3, 2030),
(136, 14, 41, 14, 18, 10, 1, 1600),
(137, 14, 42, 19, 18, 5, 0, 2030),
(138, 14, 43, 17, 21, 6, 1, 1795),
(139, 14, 44, 13, 20, 7, 0, 1370),
(140, 14, 45, 14, 16, 11, 1, 1420),
(141, 15, 11, 15, 17, 9, 0, 1605),
(142, 15, 12, 15, 17, 8, 1, 1560),
(143, 15, 13, 18, 20, 5, 0, 1800),
(144, 15, 14, 14, 19, 6, 1, 1375),
(145, 15, 15, 11, 16, 10, 0, 1045),
(146, 15, 41, 20, 12, 7, 3, 1945),
(147, 15, 42, 20, 12, 6, 1, 1900),
(148, 15, 43, 23, 15, 7, 2, 2545),
(149, 15, 44, 19, 14, 8, 3, 2120),
(150, 15, 45, 16, 11, 8, 1, 1790),
(151, 16, 11, 18, 14, 10, 1, 2070),
(152, 16, 12, 24, 14, 5, 2, 2595),
(153, 16, 13, 22, 17, 6, 3, 2360),
(154, 16, 14, 23, 15, 7, 1, 2410),
(155, 16, 15, 19, 12, 11, 2, 1985),
(156, 16, 41, 13, 19, 8, 1, 1460),
(157, 16, 42, 19, 19, 7, 0, 1985),
(158, 16, 43, 17, 22, 8, 1, 1750),
(159, 16, 44, 18, 20, 5, 0, 1800),
(160, 16, 45, 14, 17, 9, 1, 1375),
(161, 17, 6, 16, 19, 11, 1, 1880),
(162, 17, 7, 16, 19, 5, 0, 1835),
(163, 17, 8, 20, 23, 6, 1, 2170),
(164, 17, 9, 16, 21, 7, 0, 1745),
(165, 17, 10, 17, 18, 12, 1, 1795),
(166, 17, 11, 21, 14, 8, 2, 2130),
(167, 17, 12, 21, 14, 6, 3, 2085),
(168, 17, 13, 25, 18, 7, 1, 2420),
(169, 17, 14, 21, 16, 8, 2, 1995),
(170, 17, 15, 22, 13, 9, 3, 2450),
(171, 18, 6, 17, 19, 7, 0, 1750),
(172, 18, 7, 18, 19, 6, 1, 1800),
(173, 18, 8, 16, 22, 7, 0, 1565),
(174, 18, 9, 17, 20, 8, 1, 1615),
(175, 18, 10, 13, 17, 8, 0, 1595),
(176, 18, 11, 22, 14, 8, 3, 2405),
(177, 18, 12, 23, 14, 7, 1, 2455),
(178, 18, 13, 21, 17, 8, 2, 2220),
(179, 18, 14, 22, 15, 5, 3, 2270),
(180, 18, 15, 18, 12, 9, 1, 1845),
(181, 19, 16, 17, 11, 9, 3, 1885),
(182, 19, 17, 22, 12, 4, 1, 2315),
(183, 19, 18, 21, 15, 5, 2, 2175),
(184, 19, 19, 17, 13, 6, 3, 1750),
(185, 19, 20, 18, 10, 10, 1, 1800),
(186, 19, 46, 12, 16, 7, 1, 1275),
(187, 19, 47, 17, 17, 6, 0, 1705),
(188, 19, 48, 16, 20, 7, 1, 1565),
(189, 19, 49, 12, 18, 4, 0, 1140),
(190, 19, 50, 13, 15, 8, 1, 1595),
(191, 20, 51, 22, 14, 11, 3, 2180),
(192, 20, 52, 22, 14, 5, 1, 2135),
(193, 20, 53, 26, 18, 6, 2, 2470),
(194, 20, 54, 22, 16, 7, 3, 2450),
(195, 20, 55, 18, 13, 12, 1, 2025),
(196, 20, 56, 17, 19, 8, 0, 1885),
(197, 20, 57, 17, 19, 6, 1, 1840),
(198, 20, 58, 21, 23, 7, 0, 2175),
(199, 20, 59, 17, 21, 8, 1, 1750),
(200, 20, 60, 13, 18, 9, 0, 1325),
(201, 21, 16, 12, 17, 8, 1, 1365),
(202, 21, 17, 17, 17, 7, 0, 1795),
(203, 21, 18, 15, 20, 8, 1, 1560),
(204, 21, 19, 16, 19, 5, 0, 1610),
(205, 21, 20, 13, 16, 9, 1, 1280),
(206, 21, 51, 17, 12, 7, 1, 1885),
(207, 21, 52, 22, 12, 6, 2, 2315),
(208, 21, 53, 20, 15, 7, 3, 2080),
(209, 21, 54, 21, 14, 8, 1, 2130),
(210, 21, 55, 18, 11, 8, 2, 1800),
(211, 22, 1, 20, 14, 10, 3, 2170),
(212, 22, 2, 21, 14, 5, 1, 2220),
(213, 22, 3, 24, 17, 6, 2, 2460),
(214, 22, 4, 20, 15, 7, 3, 2035),
(215, 22, 5, 21, 12, 11, 1, 2085),
(216, 22, 6, 15, 19, 7, 0, 1470),
(217, 22, 7, 16, 19, 6, 1, 1520),
(218, 22, 8, 19, 22, 7, 0, 2165),
(219, 22, 9, 15, 20, 8, 1, 1740),
(220, 22, 10, 16, 17, 8, 0, 1790),
(221, 23, 1, 18, 19, 8, 0, 1755),
(222, 23, 2, 18, 19, 6, 1, 1710),
(223, 23, 3, 17, 23, 7, 0, 1975),
(224, 23, 4, 18, 21, 8, 1, 2025),
(225, 23, 5, 14, 18, 9, 0, 1600),
(226, 23, 6, 23, 14, 9, 3, 2410),
(227, 23, 7, 23, 14, 7, 1, 2365),
(228, 23, 8, 22, 18, 8, 2, 2225),
(229, 23, 9, 23, 16, 5, 3, 2275),
(230, 23, 10, 19, 13, 10, 1, 1850),
(231, 24, 1, 18, 12, 8, 2, 1935),
(232, 24, 2, 23, 12, 7, 3, 2365),
(233, 24, 3, 21, 15, 8, 1, 2130),
(234, 24, 4, 17, 14, 5, 2, 1705),
(235, 24, 5, 19, 11, 9, 3, 1850),
(236, 24, 6, 13, 17, 9, 0, 1235),
(237, 24, 7, 18, 17, 8, 1, 2070),
(238, 24, 8, 16, 20, 5, 0, 1835),
(239, 24, 9, 12, 19, 6, 1, 1410),
(240, 24, 10, 14, 16, 10, 0, 1555),
(241, 25, 1, 16, 19, 9, 0, 1520),
(242, 25, 2, 17, 19, 8, 1, 1975),
(243, 25, 3, 20, 22, 5, 0, 2215),
(244, 25, 4, 16, 20, 6, 1, 1790),
(245, 25, 5, 12, 17, 10, 0, 1365),
(246, 25, 6, 21, 14, 10, 2, 2175),
(247, 25, 7, 22, 14, 5, 3, 2225),
(248, 25, 8, 25, 17, 6, 1, 2465),
(249, 25, 9, 21, 15, 7, 2, 2040),
(250, 25, 10, 17, 12, 11, 3, 1615),
(251, 26, 1, 18, 13, 10, 1, 1890),
(252, 26, 2, 23, 13, 5, 2, 2320),
(253, 26, 3, 21, 16, 6, 3, 2085),
(254, 26, 4, 22, 15, 7, 1, 2135),
(255, 26, 5, 18, 11, 11, 2, 1710),
(256, 26, 6, 13, 18, 7, 0, 1595),
(257, 26, 7, 18, 18, 6, 1, 2025),
(258, 26, 8, 16, 21, 7, 0, 1790),
(259, 26, 9, 17, 20, 8, 1, 1840),
(260, 26, 10, 13, 16, 8, 0, 1415),
(261, 27, 21, 15, 18, 7, 0, 1695),
(262, 27, 22, 15, 18, 6, 1, 1650),
(263, 27, 23, 18, 21, 7, 0, 1890),
(264, 27, 24, 14, 20, 8, 1, 1465),
(265, 27, 25, 15, 16, 8, 0, 1515),
(266, 27, 36, 20, 13, 10, 1, 1900),
(267, 27, 37, 20, 13, 5, 2, 2260),
(268, 27, 38, 23, 16, 6, 3, 2500),
(269, 27, 39, 19, 15, 7, 1, 2075),
(270, 27, 40, 20, 11, 11, 2, 2125),
(271, 28, 21, 15, 16, 7, 1, 1470),
(272, 28, 22, 15, 17, 6, 0, 1425),
(273, 28, 23, 14, 20, 7, 1, 1690),
(274, 28, 24, 15, 18, 4, 0, 1740),
(275, 28, 25, 11, 15, 8, 1, 1315),
(276, 28, 36, 20, 11, 6, 2, 2080),
(277, 28, 37, 20, 12, 5, 3, 2035),
(278, 28, 38, 19, 15, 6, 1, 1895),
(279, 28, 39, 20, 13, 7, 2, 1945),
(280, 28, 40, 16, 10, 7, 3, 1520),
(281, 29, 26, 16, 11, 9, 2, 1520),
(282, 29, 27, 21, 11, 4, 3, 2355),
(283, 29, 28, 20, 14, 5, 1, 2215),
(284, 29, 29, 16, 13, 6, 2, 1790),
(285, 29, 30, 17, 9, 10, 3, 1840),
(286, 29, 56, 11, 16, 7, 1, 1315),
(287, 29, 57, 16, 16, 6, 0, 1745),
(288, 29, 58, 15, 19, 7, 1, 1605),
(289, 29, 59, 11, 18, 4, 0, 1180),
(290, 29, 60, 12, 14, 8, 1, 1230),
(291, 30, 26, 20, 12, 7, 3, 2080),
(292, 30, 27, 20, 12, 6, 1, 2035),
(293, 30, 28, 23, 15, 7, 2, 2275),
(294, 30, 29, 19, 14, 8, 3, 1850),
(295, 30, 30, 16, 11, 8, 1, 1520),
(296, 30, 56, 15, 17, 9, 0, 1470),
(297, 30, 57, 15, 17, 8, 1, 1425),
(298, 30, 58, 18, 20, 5, 0, 2070),
(299, 30, 59, 14, 19, 6, 1, 1645),
(300, 30, 60, 11, 16, 10, 0, 1315),
(301, 31, 26, 14, 19, 9, 1, 1690),
(302, 31, 27, 19, 19, 7, 0, 2120),
(303, 31, 28, 18, 23, 8, 1, 1980),
(304, 31, 29, 19, 21, 5, 0, 2030),
(305, 31, 30, 15, 18, 10, 1, 1605),
(306, 31, 36, 19, 14, 11, 2, 2120),
(307, 31, 37, 24, 14, 5, 3, 2550),
(308, 31, 38, 23, 18, 6, 1, 2410),
(309, 31, 39, 24, 16, 7, 2, 2460),
(310, 31, 40, 20, 13, 12, 3, 2035),
(311, 32, 26, 20, 14, 9, 2, 2035),
(312, 32, 27, 21, 14, 8, 3, 2085),
(313, 32, 28, 24, 17, 5, 1, 2325),
(314, 32, 29, 20, 15, 6, 2, 1900),
(315, 32, 30, 21, 12, 10, 3, 2355),
(316, 32, 36, 15, 19, 7, 0, 1515),
(317, 32, 37, 16, 19, 6, 1, 1565),
(318, 32, 38, 19, 22, 7, 0, 1805),
(319, 32, 39, 15, 20, 8, 1, 1785),
(320, 32, 40, 16, 17, 8, 0, 1835),
(321, 33, 26, 15, 16, 9, 1, 1740),
(322, 33, 27, 15, 17, 4, 0, 1695),
(323, 33, 28, 14, 20, 5, 1, 1555),
(324, 33, 29, 15, 18, 6, 0, 1605),
(325, 33, 30, 11, 15, 10, 1, 1180),
(326, 33, 36, 20, 11, 7, 1, 2170),
(327, 33, 37, 20, 12, 6, 2, 2125),
(328, 33, 38, 19, 15, 7, 3, 1985),
(329, 33, 39, 20, 13, 4, 1, 2035),
(330, 33, 40, 16, 10, 8, 2, 1610),
(331, 34, 11, 16, 11, 7, 1, 1880),
(332, 34, 12, 21, 11, 6, 2, 2310),
(333, 34, 13, 20, 14, 7, 3, 2170),
(334, 34, 14, 16, 13, 4, 1, 1745),
(335, 34, 15, 17, 9, 8, 2, 1795),
(336, 34, 31, 11, 16, 7, 1, 1315),
(337, 34, 32, 16, 16, 6, 0, 1745),
(338, 34, 33, 15, 19, 7, 1, 1605),
(339, 34, 34, 11, 18, 4, 0, 1180),
(340, 34, 35, 12, 14, 8, 1, 1230),
(341, 35, 41, 17, 19, 8, 0, 1615),
(342, 35, 42, 17, 19, 6, 1, 1975),
(343, 35, 43, 21, 23, 7, 0, 2310),
(344, 35, 44, 17, 21, 8, 1, 1885),
(345, 35, 45, 13, 18, 9, 0, 1460),
(346, 35, 46, 22, 14, 9, 1, 2270),
(347, 35, 47, 22, 14, 7, 2, 2225),
(348, 35, 48, 26, 18, 8, 3, 2560),
(349, 35, 49, 22, 16, 5, 1, 2135),
(350, 35, 50, 18, 13, 10, 2, 1710),
(351, 36, 11, 18, 13, 10, 3, 2025),
(352, 36, 12, 23, 13, 5, 1, 2455),
(353, 36, 13, 21, 16, 6, 2, 2220),
(354, 36, 14, 22, 15, 7, 3, 2270),
(355, 36, 15, 18, 11, 11, 1, 1845),
(356, 36, 46, 13, 18, 9, 0, 1595),
(357, 36, 47, 18, 18, 8, 1, 2025),
(358, 36, 48, 16, 21, 5, 0, 1790),
(359, 36, 49, 17, 20, 6, 1, 1840),
(360, 36, 50, 13, 16, 10, 0, 1415),
(361, 37, 16, 20, 13, 8, 3, 2170),
(362, 37, 17, 20, 13, 7, 1, 2125),
(363, 37, 18, 23, 16, 8, 2, 2365),
(364, 37, 19, 19, 15, 5, 3, 1940),
(365, 37, 20, 20, 11, 9, 1, 1990),
(366, 37, 51, 15, 18, 7, 0, 1740),
(367, 37, 52, 15, 18, 6, 1, 1695),
(368, 37, 53, 18, 21, 7, 0, 1935),
(369, 37, 54, 14, 20, 8, 1, 1510),
(370, 37, 55, 15, 16, 8, 0, 1560),
(371, 38, 16, 17, 19, 9, 0, 1660),
(372, 38, 17, 18, 19, 8, 1, 1710),
(373, 38, 18, 16, 22, 5, 0, 1880),
(374, 38, 19, 17, 20, 6, 1, 1930),
(375, 38, 20, 13, 17, 10, 0, 1505),
(376, 38, 51, 22, 14, 8, 3, 2180),
(377, 38, 52, 23, 14, 7, 1, 2230),
(378, 38, 53, 21, 17, 8, 2, 1995),
(379, 38, 54, 22, 15, 5, 3, 2450),
(380, 38, 55, 18, 12, 9, 1, 2025),
(381, 39, 16, 12, 16, 9, 1, 1365),
(382, 39, 17, 17, 17, 4, 0, 1795),
(383, 39, 18, 16, 20, 5, 1, 1655),
(384, 39, 19, 12, 18, 6, 0, 1230),
(385, 39, 20, 13, 15, 10, 1, 1280),
(386, 39, 51, 17, 11, 8, 1, 1885),
(387, 39, 52, 22, 12, 7, 2, 2315),
(388, 39, 53, 21, 15, 4, 3, 2175),
(389, 39, 54, 17, 13, 5, 1, 1750),
(390, 39, 55, 18, 10, 9, 2, 1800),
(391, 40, 16, 17, 19, 8, 0, 1615),
(392, 40, 17, 17, 19, 6, 1, 1975),
(393, 40, 18, 21, 23, 7, 0, 2310),
(394, 40, 19, 17, 21, 8, 1, 1885),
(395, 40, 20, 13, 18, 9, 0, 1460),
(396, 40, 51, 22, 14, 11, 2, 2135),
(397, 40, 52, 22, 14, 5, 3, 2090),
(398, 40, 53, 26, 18, 6, 1, 2830),
(399, 40, 54, 22, 16, 7, 2, 2405),
(400, 40, 55, 18, 13, 12, 3, 1980),
(401, 41, 1, 17, 12, 9, 1, 1660),
(402, 41, 2, 22, 12, 8, 2, 2090),
(403, 41, 3, 20, 15, 5, 3, 2260),
(404, 41, 4, 21, 14, 6, 1, 2310),
(405, 41, 5, 18, 11, 10, 2, 1980),
(406, 41, 6, 12, 17, 10, 1, 1365),
(407, 41, 7, 17, 17, 5, 0, 1795),
(408, 41, 8, 15, 20, 6, 1, 1560),
(409, 41, 9, 16, 19, 7, 0, 1610),
(410, 41, 10, 13, 16, 11, 1, 1280),
(411, 42, 1, 20, 14, 10, 2, 2125),
(412, 42, 2, 21, 14, 5, 3, 2175),
(413, 42, 3, 24, 17, 6, 1, 2415),
(414, 42, 4, 20, 15, 7, 2, 1990),
(415, 42, 5, 21, 12, 11, 3, 2040),
(416, 42, 6, 15, 19, 7, 0, 1425),
(417, 42, 7, 16, 19, 6, 1, 1880),
(418, 42, 8, 19, 22, 7, 0, 2120),
(419, 42, 9, 15, 20, 8, 1, 1695),
(420, 42, 10, 16, 17, 8, 0, 1745),
(421, 43, 11, 20, 11, 8, 1, 2260),
(422, 43, 12, 20, 12, 7, 2, 2215),
(423, 43, 13, 19, 15, 4, 3, 2075),
(424, 43, 14, 20, 13, 5, 1, 2125),
(425, 43, 15, 16, 10, 9, 2, 1700),
(426, 43, 26, 15, 16, 7, 1, 1515),
(427, 43, 27, 15, 17, 6, 0, 1470),
(428, 43, 28, 14, 20, 7, 1, 1330),
(429, 43, 29, 15, 18, 4, 0, 1785),
(430, 43, 30, 11, 15, 8, 1, 1360),
(431, 44, 11, 15, 19, 11, 1, 1560),
(432, 44, 12, 20, 19, 5, 0, 1990),
(433, 44, 13, 19, 23, 6, 1, 1850),
(434, 44, 14, 15, 21, 7, 0, 1425),
(435, 44, 15, 16, 18, 12, 1, 1880),
(436, 44, 26, 20, 14, 10, 2, 2170),
(437, 44, 27, 25, 14, 8, 3, 2600),
(438, 44, 28, 24, 18, 5, 1, 2460),
(439, 44, 29, 20, 16, 6, 2, 2035),
(440, 44, 30, 21, 13, 11, 3, 2085),
(441, 45, 16, 21, 14, 8, 2, 2085),
(442, 45, 17, 22, 14, 7, 3, 2135),
(443, 45, 18, 25, 17, 8, 1, 2375),
(444, 45, 19, 21, 15, 5, 2, 2355),
(445, 45, 20, 17, 12, 9, 3, 1930),
(446, 45, 21, 16, 19, 9, 0, 1790),
(447, 45, 22, 17, 19, 8, 1, 1840),
(448, 45, 23, 20, 22, 5, 0, 2080),
(449, 45, 24, 16, 20, 6, 1, 1655),
(450, 45, 25, 12, 17, 10, 0, 1230),
(451, 46, 16, 13, 18, 9, 0, 1505),
(452, 46, 17, 18, 18, 8, 1, 1935),
(453, 46, 18, 16, 21, 5, 0, 1700),
(454, 46, 19, 17, 20, 6, 1, 1750),
(455, 46, 20, 13, 16, 10, 0, 1325),
(456, 46, 21, 18, 13, 10, 2, 1755),
(457, 46, 22, 23, 13, 5, 3, 2185),
(458, 46, 23, 21, 16, 6, 1, 2355),
(459, 46, 24, 22, 15, 7, 2, 2405),
(460, 46, 25, 18, 11, 11, 3, 1980),
(461, 47, 16, 14, 17, 10, 1, 1375),
(462, 47, 17, 14, 17, 5, 0, 1330),
(463, 47, 18, 17, 20, 6, 1, 1975),
(464, 47, 19, 13, 19, 7, 0, 1550),
(465, 47, 20, 15, 16, 11, 1, 1695),
(466, 47, 21, 19, 12, 7, 3, 2030),
(467, 47, 22, 19, 12, 6, 1, 1985),
(468, 47, 23, 22, 15, 7, 2, 2225),
(469, 47, 24, 18, 14, 8, 3, 1800),
(470, 47, 25, 20, 11, 8, 1, 1945);

-- --------------------------------------------------------

--
-- Estrutura da tabela `inscricoes_torneio`
--

CREATE TABLE `inscricoes_torneio` (
  `id` int(11) NOT NULL,
  `torneio_id` int(11) NOT NULL,
  `equipa_id` int(11) NOT NULL,
  `data_inscricao` date NOT NULL,
  `posicao_final` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `inscricoes_torneio`
--

INSERT INTO `inscricoes_torneio` (`id`, `torneio_id`, `equipa_id`, `data_inscricao`, `posicao_final`) VALUES
(1, 1, 1, '2026-01-06', 1),
(2, 1, 3, '2026-01-06', 2),
(3, 1, 2, '2026-01-07', 3),
(4, 1, 4, '2026-01-07', 4),
(5, 2, 6, '2026-02-01', 1),
(6, 2, 1, '2026-02-01', 2),
(7, 2, 7, '2026-02-02', 3),
(8, 2, 5, '2026-02-02', 4),
(9, 3, 3, '2026-03-04', 1),
(10, 3, 2, '2026-03-04', 2),
(11, 3, 9, '2026-03-05', 3),
(12, 3, 8, '2026-03-05', 4),
(13, 4, 11, '2026-04-01', 1),
(14, 4, 4, '2026-04-01', 2),
(15, 4, 10, '2026-04-02', 3),
(16, 4, 12, '2026-04-02', 4),
(17, 5, 1, '2026-04-25', 1),
(18, 5, 2, '2026-04-25', 2),
(19, 6, 8, '2026-06-02', 1),
(20, 6, 6, '2026-06-02', 2),
(21, 6, 5, '2026-06-03', 3),
(22, 6, 12, '2026-06-03', 4),
(23, 7, 3, '2026-07-06', 1),
(24, 7, 10, '2026-07-06', 2),
(25, 7, 9, '2026-07-07', 3),
(26, 7, 7, '2026-07-07', 4),
(27, 8, 11, '2026-08-10', 1),
(28, 8, 4, '2026-08-10', 2),
(29, 9, 1, '2026-11-10', NULL),
(30, 9, 2, '2026-11-10', NULL),
(31, 9, 3, '2026-11-11', NULL),
(32, 9, 6, '2026-11-11', NULL),
(33, 10, 4, '2026-11-14', NULL),
(34, 10, 5, '2026-11-14', NULL),
(35, 10, 7, '2026-11-15', NULL),
(36, 10, 8, '2026-11-15', NULL),
(37, 11, 9, '2026-12-01', NULL),
(38, 11, 10, '2026-12-01', NULL),
(39, 11, 11, '2026-12-01', NULL),
(40, 11, 12, '2026-12-01', NULL),
(41, 12, 1, '2026-12-02', NULL),
(42, 12, 8, '2026-12-02', NULL);

-- --------------------------------------------------------

--
-- Estrutura da tabela `jogadores`
--

CREATE TABLE `jogadores` (
  `id` int(11) NOT NULL,
  `nickname` varchar(50) NOT NULL,
  `pais` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Extraindo dados da tabela `jogadores`
--

INSERT INTO `jogadores` (`id`, `nickname`, `pais`) VALUES
(1, 'ShadowPT', 'Portugal'),
(2, 'Frost', 'Portugal'),
(3, 'Viper', 'Portugal'),
(4, 'Blaze', 'Portugal'),
(5, 'Sn1per', 'Portugal'),
(6, 'Ace', 'Brasil'),
(7, 'Ghost', 'Brasil'),
(8, 'Raptor', 'Brasil'),
(9, 'Kuro', 'Brasil'),
(10, 'Zeka', 'Brasil'),
(11, 'Nova', 'República Checa'),
(12, 'Hunter', 'Alemanha'),
(13, 'Echo', 'Alemanha'),
(14, 'Valk', 'Polónia'),
(15, 'Stryker', 'Países Baixos'),
(16, 'Reaper', 'Reino Unido'),
(17, 'Tide', 'Portugal'),
(18, 'Mare', 'Portugal'),
(19, 'Solis', 'Portugal'),
(20, 'Nox', 'Portugal'),
(21, 'Freya', 'Suécia'),
(22, 'Thorne', 'Noruega'),
(23, 'Bjorn', 'Dinamarca'),
(24, 'Skadi', 'Finlândia'),
(25, 'Loki', 'Suécia'),
(26, 'FuriaPT', 'Espanha'),
(27, 'Matador', 'Espanha'),
(28, 'Alba', 'Espanha'),
(29, 'Soler', 'Portugal'),
(30, 'Reyes', 'Espanha'),
(31, 'Condor', 'Chile'),
(32, 'Puma', 'Peru'),
(33, 'Inti', 'Argentina'),
(34, 'LoboCL', 'Chile'),
(35, 'Cobre', 'Chile'),
(36, 'Glacier', 'Suíça'),
(37, 'Peak', 'Áustria'),
(38, 'Eiger', 'Suíça'),
(39, 'Helvet', 'Suíça'),
(40, 'Summit', 'Áustria'),
(41, 'Dragan', 'Sérvia'),
(42, 'Milos', 'Croácia'),
(43, 'Vuk', 'Sérvia'),
(44, 'Zoran', 'Bósnia'),
(45, 'Bora', 'Sérvia'),
(46, 'Maple', 'Canadá'),
(47, 'Orca', 'Canadá'),
(48, 'Drift', 'EUA'),
(49, 'SurgeCA', 'Canadá'),
(50, 'Harbor', 'Canadá'),
(51, 'Vento', 'Itália'),
(52, 'Roma', 'Itália'),
(53, 'Gorgon', 'Itália'),
(54, 'Flint', 'Itália'),
(55, 'Enzo', 'Itália'),
(56, 'Ember', 'Irlanda'),
(57, 'Clover', 'Irlanda'),
(58, 'Rowan', 'Irlanda'),
(59, 'Banshee', 'Reino Unido'),
(60, 'Kerry', 'Irlanda'),
(61, 'Teste', 'Áustria'),
(62, 'teste1', NULL),
(64, 'Joana', NULL),
(65, 'Admin', NULL);

-- --------------------------------------------------------

--
-- Estrutura da tabela `jogador_equipa`
--

CREATE TABLE `jogador_equipa` (
  `id` int(11) NOT NULL,
  `jogador_id` int(11) NOT NULL,
  `equipa_id` int(11) NOT NULL,
  `funcao` enum('IGL','AWPer','Entry Fragger','Lurker','Support','Coach') NOT NULL DEFAULT 'Lurker',
  `data_entrada` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Extraindo dados da tabela `jogador_equipa`
--

INSERT INTO `jogador_equipa` (`id`, `jogador_id`, `equipa_id`, `funcao`, `data_entrada`) VALUES
(1, 1, 1, 'IGL', '2026-01-05'),
(2, 2, 1, 'AWPer', '2026-01-05'),
(3, 3, 1, 'Entry Fragger', '2026-01-05'),
(4, 4, 1, 'Lurker', '2026-01-05'),
(5, 5, 1, 'Support', '2026-01-05'),
(6, 6, 2, 'IGL', '2026-01-05'),
(7, 7, 2, 'AWPer', '2026-01-05'),
(8, 8, 2, 'Entry Fragger', '2026-01-05'),
(9, 9, 2, 'Lurker', '2026-01-05'),
(10, 10, 2, 'Support', '2026-01-05'),
(11, 11, 3, 'IGL', '2026-01-05'),
(12, 12, 3, 'AWPer', '2026-01-05'),
(13, 13, 3, 'Entry Fragger', '2026-01-05'),
(14, 14, 3, 'Lurker', '2026-01-05'),
(15, 15, 3, 'Support', '2026-01-05'),
(16, 16, 4, 'IGL', '2026-01-05'),
(17, 17, 4, 'AWPer', '2026-01-05'),
(18, 18, 4, 'Entry Fragger', '2026-01-05'),
(19, 19, 4, 'Lurker', '2026-01-05'),
(20, 20, 4, 'Support', '2026-01-05'),
(21, 21, 5, 'IGL', '2026-01-20'),
(22, 22, 5, 'AWPer', '2026-01-20'),
(23, 23, 5, 'Entry Fragger', '2026-01-20'),
(24, 24, 5, 'Lurker', '2026-01-20'),
(25, 25, 5, 'Support', '2026-01-20'),
(26, 26, 6, 'IGL', '2026-01-20'),
(27, 27, 6, 'AWPer', '2026-01-20'),
(28, 28, 6, 'Entry Fragger', '2026-01-20'),
(29, 29, 6, 'Lurker', '2026-01-20'),
(30, 30, 6, 'Support', '2026-01-20'),
(31, 31, 7, 'IGL', '2026-01-20'),
(32, 32, 7, 'AWPer', '2026-01-20'),
(33, 33, 7, 'Entry Fragger', '2026-01-20'),
(34, 34, 7, 'Lurker', '2026-01-20'),
(35, 35, 7, 'Support', '2026-01-20'),
(36, 36, 8, 'IGL', '2026-02-15'),
(37, 37, 8, 'AWPer', '2026-02-15'),
(38, 38, 8, 'Entry Fragger', '2026-02-15'),
(39, 39, 8, 'Lurker', '2026-02-15'),
(40, 40, 8, 'Support', '2026-02-15'),
(41, 41, 9, 'IGL', '2026-02-15'),
(42, 42, 9, 'AWPer', '2026-02-15'),
(43, 43, 9, 'Entry Fragger', '2026-02-15'),
(44, 44, 9, 'Lurker', '2026-02-15'),
(45, 45, 9, 'Support', '2026-02-15'),
(46, 46, 10, 'IGL', '2026-03-01'),
(47, 47, 10, 'AWPer', '2026-03-01'),
(48, 48, 10, 'Entry Fragger', '2026-03-01'),
(49, 49, 10, 'Lurker', '2026-03-01'),
(50, 50, 10, 'Support', '2026-03-01'),
(51, 51, 11, 'IGL', '2026-03-01'),
(52, 52, 11, 'AWPer', '2026-03-01'),
(53, 53, 11, 'Entry Fragger', '2026-03-01'),
(54, 54, 11, 'Lurker', '2026-03-01'),
(55, 55, 11, 'Support', '2026-03-01'),
(56, 56, 12, 'IGL', '2026-03-01'),
(57, 57, 12, 'AWPer', '2026-03-01'),
(58, 58, 12, 'Entry Fragger', '2026-03-01'),
(59, 59, 12, 'Lurker', '2026-03-01'),
(60, 60, 12, 'Support', '2026-03-01'),
(61, 61, 13, 'IGL', '2026-12-02');

-- --------------------------------------------------------

--
-- Estrutura da tabela `mapas`
--

CREATE TABLE `mapas` (
  `id` int(11) NOT NULL,
  `nome` varchar(50) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Extraindo dados da tabela `mapas`
--

INSERT INTO `mapas` (`id`, `nome`, `ativo`) VALUES
(1, 'Mirage', 1),
(2, 'Inferno', 1),
(3, 'Dust2', 1),
(4, 'Nuke', 1),
(5, 'Ancient', 1),
(6, 'Anubis', 1),
(7, 'Overpass', 0);

-- --------------------------------------------------------

--
-- Estrutura da tabela `partidas_torneio`
--

CREATE TABLE `partidas_torneio` (
  `id` int(11) NOT NULL,
  `torneio_id` int(11) NOT NULL,
  `equipa1_id` int(11) NOT NULL,
  `equipa2_id` int(11) NOT NULL,
  `vencedor_id` int(11) DEFAULT NULL,
  `data_jogo` datetime NOT NULL,
  `fase` varchar(50) NOT NULL,
  `formato` enum('BO1','BO3','BO5') NOT NULL DEFAULT 'BO3',
  `estado` enum('Agendada','Em andamento','Concluida','Cancelada') NOT NULL DEFAULT 'Agendada',
  `mapas_equipa1` int(11) NOT NULL DEFAULT 0,
  `mapas_equipa2` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `partidas_torneio`
--

INSERT INTO `partidas_torneio` (`id`, `torneio_id`, `equipa1_id`, `equipa2_id`, `vencedor_id`, `data_jogo`, `fase`, `formato`, `estado`, `mapas_equipa1`, `mapas_equipa2`) VALUES
(1, 1, 1, 2, 1, '2026-01-12 15:00:00', 'Meia-final', 'BO1', 'Concluida', 1, 0),
(2, 1, 3, 4, 3, '2026-01-12 17:00:00', 'Meia-final', 'BO1', 'Concluida', 1, 0),
(3, 1, 1, 3, 1, '2026-01-20 18:00:00', 'Final', 'BO1', 'Concluida', 1, 0),
(4, 2, 1, 5, 1, '2026-02-08 15:00:00', 'Meia-final', 'BO3', 'Concluida', 2, 0),
(5, 2, 6, 7, 6, '2026-02-08 18:00:00', 'Meia-final', 'BO3', 'Concluida', 2, 1),
(6, 2, 1, 6, 6, '2026-02-18 19:00:00', 'Final', 'BO3', 'Concluida', 1, 2),
(7, 3, 2, 8, 2, '2026-03-14 15:00:00', 'Meia-final', 'BO3', 'Concluida', 2, 0),
(8, 3, 3, 9, 3, '2026-03-14 18:00:00', 'Meia-final', 'BO3', 'Concluida', 2, 1),
(9, 3, 2, 3, 3, '2026-03-25 19:00:00', 'Final', 'BO3', 'Concluida', 0, 2),
(10, 4, 4, 10, 4, '2026-04-08 16:00:00', 'Meia-final', 'BO1', 'Concluida', 1, 0),
(11, 4, 11, 12, 11, '2026-04-08 18:00:00', 'Meia-final', 'BO1', 'Concluida', 1, 0),
(12, 4, 4, 11, 11, '2026-04-16 18:30:00', 'Final', 'BO1', 'Concluida', 0, 1),
(13, 5, 1, 2, 1, '2026-05-15 17:00:00', 'Final', 'BO5', 'Concluida', 3, 2),
(14, 6, 5, 8, 8, '2026-06-11 16:00:00', 'Meia-final', 'BO3', 'Concluida', 0, 2),
(15, 6, 6, 12, 6, '2026-06-11 18:30:00', 'Meia-final', 'BO3', 'Concluida', 2, 0),
(16, 6, 8, 6, 8, '2026-06-20 19:00:00', 'Final', 'BO3', 'Concluida', 2, 1),
(17, 7, 3, 7, 3, '2026-07-15 15:00:00', 'Meia-final', 'BO1', 'Concluida', 1, 0),
(18, 7, 9, 10, 10, '2026-07-15 17:00:00', 'Meia-final', 'BO1', 'Concluida', 0, 1),
(19, 7, 3, 10, 3, '2026-07-24 18:00:00', 'Final', 'BO1', 'Concluida', 1, 0),
(20, 8, 4, 11, 11, '2026-08-28 17:00:00', 'Final', 'BO5', 'Concluida', 1, 3),
(21, 9, 1, 2, 1, '2026-11-18 16:00:00', 'Meia-final A', 'BO3', 'Concluida', 2, 0),
(22, 9, 3, 6, NULL, '2026-11-28 18:00:00', 'Meia-final B', 'BO3', 'Em andamento', 1, 1),
(23, 9, 1, 3, NULL, '2026-12-08 19:00:00', 'Final', 'BO3', 'Agendada', 0, 0),
(24, 10, 4, 5, 5, '2026-11-24 17:00:00', 'Meia-final A', 'BO3', 'Concluida', 1, 2),
(25, 10, 7, 8, NULL, '2026-12-06 17:00:00', 'Meia-final B', 'BO3', 'Agendada', 0, 0),
(26, 11, 9, 10, NULL, '2026-12-20 16:00:00', 'Meia-final A', 'BO3', 'Agendada', 0, 0),
(27, 11, 11, 12, NULL, '2026-12-20 18:30:00', 'Meia-final B', 'BO3', 'Agendada', 0, 0),
(28, 12, 1, 8, NULL, '2027-01-15 18:00:00', 'Final', 'BO5', 'Agendada', 0, 0);

-- --------------------------------------------------------

--
-- Estrutura da tabela `partida_mapa`
--

CREATE TABLE `partida_mapa` (
  `id` int(11) NOT NULL,
  `partida_id` int(11) NOT NULL,
  `mapa_id` int(11) NOT NULL,
  `numero_mapa` int(11) NOT NULL,
  `rondas_equipa1` int(11) NOT NULL DEFAULT 0,
  `rondas_equipa2` int(11) NOT NULL DEFAULT 0,
  `vencedor_id` int(11) DEFAULT NULL,
  `lado_inicial_equipa1` enum('CT','T') DEFAULT NULL,
  `overtime` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `partida_mapa`
--

INSERT INTO `partida_mapa` (`id`, `partida_id`, `mapa_id`, `numero_mapa`, `rondas_equipa1`, `rondas_equipa2`, `vencedor_id`, `lado_inicial_equipa1`, `overtime`) VALUES
(1, 1, 1, 1, 13, 9, 1, 'CT', 0),
(2, 2, 2, 1, 13, 7, 3, 'T', 0),
(3, 3, 3, 1, 13, 10, 1, 'CT', 0),
(4, 4, 1, 1, 13, 8, 1, 'CT', 0),
(5, 4, 4, 2, 13, 6, 1, 'T', 0),
(6, 5, 2, 1, 13, 11, 6, 'T', 0),
(7, 5, 3, 2, 10, 13, 7, 'CT', 0),
(8, 5, 5, 3, 13, 9, 6, 'CT', 0),
(9, 6, 1, 1, 13, 11, 1, 'CT', 0),
(10, 6, 6, 2, 9, 13, 6, 'T', 0),
(11, 6, 2, 3, 11, 13, 6, 'CT', 0),
(12, 7, 3, 1, 13, 5, 2, 'T', 0),
(13, 7, 4, 2, 13, 8, 2, 'CT', 0),
(14, 8, 1, 1, 13, 9, 3, 'CT', 0),
(15, 8, 5, 2, 8, 13, 9, 'T', 0),
(16, 8, 6, 3, 13, 10, 3, 'CT', 0),
(17, 9, 2, 1, 11, 13, 3, 'T', 0),
(18, 9, 4, 2, 10, 13, 3, 'CT', 0),
(19, 10, 1, 1, 13, 7, 4, 'CT', 0),
(20, 11, 5, 1, 13, 11, 11, 'T', 0),
(21, 12, 3, 1, 8, 13, 11, 'CT', 0),
(22, 13, 1, 1, 13, 10, 1, 'CT', 0),
(23, 13, 2, 2, 11, 13, 2, 'T', 0),
(24, 13, 3, 3, 13, 8, 1, 'CT', 0),
(25, 13, 4, 4, 10, 13, 2, 'T', 0),
(26, 13, 5, 5, 13, 9, 1, 'CT', 0),
(27, 14, 4, 1, 9, 13, 8, 'T', 0),
(28, 14, 6, 2, 7, 13, 8, 'CT', 0),
(29, 15, 1, 1, 13, 6, 6, 'CT', 0),
(30, 15, 2, 2, 13, 8, 6, 'T', 0),
(31, 16, 3, 1, 13, 11, 8, 'CT', 0),
(32, 16, 5, 2, 10, 13, 6, 'T', 0),
(33, 16, 1, 3, 13, 7, 8, 'CT', 0),
(34, 17, 2, 1, 13, 6, 3, 'CT', 0),
(35, 18, 4, 1, 11, 13, 10, 'T', 0),
(36, 19, 6, 1, 13, 9, 3, 'CT', 0),
(37, 20, 1, 1, 13, 9, 4, 'CT', 0),
(38, 20, 2, 2, 10, 13, 11, 'T', 0),
(39, 20, 3, 3, 7, 13, 11, 'CT', 0),
(40, 20, 5, 4, 11, 13, 11, 'T', 0),
(41, 21, 3, 1, 13, 8, 1, 'CT', 0),
(42, 21, 5, 2, 13, 10, 1, 'T', 0),
(43, 22, 1, 1, 13, 7, 3, 'CT', 0),
(44, 22, 4, 2, 11, 13, 6, 'T', 0),
(45, 24, 2, 1, 13, 10, 4, 'CT', 0),
(46, 24, 6, 2, 9, 13, 5, 'T', 0),
(47, 24, 1, 3, 8, 13, 5, 'CT', 0);

-- --------------------------------------------------------

--
-- Estrutura da tabela `torneios`
--

CREATE TABLE `torneios` (
  `id` int(11) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `jogo` varchar(30) NOT NULL DEFAULT 'CS2',
  `data_inicio` date NOT NULL,
  `data_fim` date DEFAULT NULL,
  `formato` varchar(10) NOT NULL DEFAULT 'BO3',
  `estado` enum('Planeado','Em andamento','Concluido','Cancelado') NOT NULL DEFAULT 'Planeado'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Extraindo dados da tabela `torneios`
--

INSERT INTO `torneios` (`id`, `nome`, `jogo`, `data_inicio`, `data_fim`, `formato`, `estado`) VALUES
(1, 'CS:GO Legends Cup', 'CS:GO', '2026-01-10', '2026-01-25', 'BO1', 'Concluido'),
(2, 'Winter Cup Portugal', 'CS2', '2026-02-05', '2026-02-20', 'BO3', 'Concluido'),
(3, 'Spring Masters Europe', 'CS2', '2026-03-10', '2026-03-28', 'BO3', 'Concluido'),
(4, 'Atlantic Invitational', 'CS2', '2026-04-05', '2026-04-18', 'BO1', 'Concluido'),
(5, 'Iberia & LatAm Clash', 'CS2', '2026-05-01', '2026-05-20', 'BO5', 'Concluido'),
(6, 'Nordic vs Alps Series', 'CS2', '2026-06-08', '2026-06-22', 'BO3', 'Concluido'),
(7, 'Summer Showdown', 'CS2', '2026-07-12', '2026-07-26', 'BO1', 'Concluido'),
(8, 'Autumn Championship', 'CS2', '2026-08-15', '2026-08-30', 'BO5', 'Concluido'),
(9, 'CS2 Portugal Cup 2026', 'CS2', '2026-11-15', '2026-12-10', 'BO3', 'Em andamento'),
(10, 'Lisbon Esports Masters', 'CS2', '2026-11-20', '2026-12-15', 'BO3', 'Em andamento'),
(11, 'Winter Finals 2026', 'CS2', '2026-12-18', '2026-12-28', 'BO3', 'Planeado'),
(12, 'New Year Grand Slam', 'CS2', '2027-01-05', '2027-01-20', 'BO5', 'Planeado');

-- --------------------------------------------------------

--
-- Estrutura da tabela `utilizadores`
--

CREATE TABLE `utilizadores` (
  `id` int(11) NOT NULL,
  `nickname` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `role` enum('user','admin') NOT NULL DEFAULT 'user',
  `password` varchar(255) NOT NULL,
  `data_registo` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Extraindo dados da tabela `utilizadores`
--

INSERT INTO `utilizadores` (`id`, `nickname`, `email`, `role`, `password`, `data_registo`) VALUES
(1, 'diogo2', 'diogo@email.com', 'user', 'pbkdf2_sha256$1500000$ayFxrZcXc7LgUMVHrQ5wxw$r1QGuxwekHPcZyIVQnxsLvMmZvolJ7UzcvSOEfWOzlw=', '2026-11-13 16:14:24'),
(2, 'Teste', 'teste@email.com', 'user', 'pbkdf2_sha256$1500000$0fWtoXDaUhD8yqXONOQNRb$rDuqksWvuo8NoYBoRLTZFBkTQZNNYmVSwcAT0/7ZU/c=', '2026-11-30 12:01:20'),
(3, 'teste1', 'teste1@email.com', 'user', 'pbkdf2_sha256$1500000$WWKICTWX9VpAHG9QiNGjVD$n9LqOJ3mfkxrfhI0g2perMbuqwJxs49iuo93XAm48d0=', '2026-11-30 13:03:02'),
(4, 'Admin', 'Admin@admin.com', 'admin', 'pbkdf2_sha256$1500000$bXiDbk4Op3RfaUArbBIC1q$NEGrvPTTKSsi2os4vr8sGoSOKelJXEIwgm/qv34tpUM=', '2026-12-03 14:33:19'),
(5, 'Joana', 'joana@email.com', 'user', 'pbkdf2_sha256$1500000$NG0oOTWnaXvaPa6qZJdR9a$DBabABRqs3KZagy5T3oxAM4Axo+T+toGuUhhHVXIrl4=', '2026-12-03 14:38:02');

--
-- Índices para tabelas despejadas
--

--
-- Índices para tabela `convites_equipa`
--
ALTER TABLE `convites_equipa`
  ADD PRIMARY KEY (`id`),
  ADD KEY `equipa_id` (`equipa_id`),
  ADD KEY `remetente_id` (`remetente_id`),
  ADD KEY `destinatario_id` (`destinatario_id`);

--
-- Índices para tabela `equipas`
--
ALTER TABLE `equipas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nome` (`nome`),
  ADD UNIQUE KEY `tag` (`tag`),
  ADD KEY `criador_id` (`criador_id`),
  ADD KEY `equipas_ibfk_2` (`criador_id`,`id`);

--
-- Índices para tabela `estatisticas_jogador`
--
ALTER TABLE `estatisticas_jogador`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `partida_mapa_id` (`partida_mapa_id`,`jogador_id`),
  ADD KEY `jogador_id` (`jogador_id`);

--
-- Índices para tabela `inscricoes_torneio`
--
ALTER TABLE `inscricoes_torneio`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `torneio_id` (`torneio_id`,`equipa_id`),
  ADD KEY `equipa_id` (`equipa_id`);

--
-- Índices para tabela `jogadores`
--
ALTER TABLE `jogadores`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nickname` (`nickname`);

--
-- Índices para tabela `jogador_equipa`
--
ALTER TABLE `jogador_equipa`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `jogador_id` (`jogador_id`),
  ADD UNIQUE KEY `jogador_equipa_idx` (`jogador_id`,`equipa_id`),
  ADD KEY `equipa_id` (`equipa_id`);

--
-- Índices para tabela `mapas`
--
ALTER TABLE `mapas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nome` (`nome`);

--
-- Índices para tabela `partidas_torneio`
--
ALTER TABLE `partidas_torneio`
  ADD PRIMARY KEY (`id`),
  ADD KEY `torneio_id` (`torneio_id`),
  ADD KEY `equipa1_id` (`equipa1_id`),
  ADD KEY `equipa2_id` (`equipa2_id`),
  ADD KEY `vencedor_id` (`vencedor_id`);

--
-- Índices para tabela `partida_mapa`
--
ALTER TABLE `partida_mapa`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `partida_id` (`partida_id`,`numero_mapa`),
  ADD KEY `mapa_id` (`mapa_id`),
  ADD KEY `vencedor_id` (`vencedor_id`);

--
-- Índices para tabela `torneios`
--
ALTER TABLE `torneios`
  ADD PRIMARY KEY (`id`);

--
-- Índices para tabela `utilizadores`
--
ALTER TABLE `utilizadores`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nickname` (`nickname`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT de tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `convites_equipa`
--
ALTER TABLE `convites_equipa`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de tabela `equipas`
--
ALTER TABLE `equipas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de tabela `estatisticas_jogador`
--
ALTER TABLE `estatisticas_jogador`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=471;

--
-- AUTO_INCREMENT de tabela `inscricoes_torneio`
--
ALTER TABLE `inscricoes_torneio`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=43;

--
-- AUTO_INCREMENT de tabela `jogadores`
--
ALTER TABLE `jogadores`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=66;

--
-- AUTO_INCREMENT de tabela `jogador_equipa`
--
ALTER TABLE `jogador_equipa`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=62;

--
-- AUTO_INCREMENT de tabela `mapas`
--
ALTER TABLE `mapas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de tabela `partidas_torneio`
--
ALTER TABLE `partidas_torneio`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=35;

--
-- AUTO_INCREMENT de tabela `partida_mapa`
--
ALTER TABLE `partida_mapa`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=48;

--
-- AUTO_INCREMENT de tabela `torneios`
--
ALTER TABLE `torneios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT de tabela `utilizadores`
--
ALTER TABLE `utilizadores`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Restrições para despejos de tabelas
--

--
-- Limitadores para a tabela `convites_equipa`
--
ALTER TABLE `convites_equipa`
  ADD CONSTRAINT `convites_equipa_ibfk_1` FOREIGN KEY (`equipa_id`) REFERENCES `equipas` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `convites_equipa_ibfk_2` FOREIGN KEY (`remetente_id`) REFERENCES `jogadores` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `convites_equipa_ibfk_3` FOREIGN KEY (`destinatario_id`) REFERENCES `jogadores` (`id`) ON DELETE CASCADE;

--
-- Limitadores para a tabela `equipas`
--
ALTER TABLE `equipas`
  ADD CONSTRAINT `equipas_ibfk_1` FOREIGN KEY (`criador_id`) REFERENCES `jogadores` (`id`),
  ADD CONSTRAINT `equipas_ibfk_2` FOREIGN KEY (`criador_id`,`id`) REFERENCES `jogador_equipa` (`jogador_id`, `equipa_id`);

--
-- Limitadores para a tabela `estatisticas_jogador`
--
ALTER TABLE `estatisticas_jogador`
  ADD CONSTRAINT `estatisticas_jogador_ibfk_1` FOREIGN KEY (`partida_mapa_id`) REFERENCES `partida_mapa` (`id`),
  ADD CONSTRAINT `estatisticas_jogador_ibfk_2` FOREIGN KEY (`jogador_id`) REFERENCES `jogadores` (`id`);

--
-- Limitadores para a tabela `inscricoes_torneio`
--
ALTER TABLE `inscricoes_torneio`
  ADD CONSTRAINT `inscricoes_torneio_ibfk_1` FOREIGN KEY (`torneio_id`) REFERENCES `torneios` (`id`),
  ADD CONSTRAINT `inscricoes_torneio_ibfk_2` FOREIGN KEY (`equipa_id`) REFERENCES `equipas` (`id`);

--
-- Limitadores para a tabela `jogador_equipa`
--
ALTER TABLE `jogador_equipa`
  ADD CONSTRAINT `jogador_equipa_ibfk_1` FOREIGN KEY (`jogador_id`) REFERENCES `jogadores` (`id`),
  ADD CONSTRAINT `jogador_equipa_ibfk_2` FOREIGN KEY (`equipa_id`) REFERENCES `equipas` (`id`);

--
-- Limitadores para a tabela `partidas_torneio`
--
ALTER TABLE `partidas_torneio`
  ADD CONSTRAINT `partidas_torneio_ibfk_1` FOREIGN KEY (`torneio_id`) REFERENCES `torneios` (`id`),
  ADD CONSTRAINT `partidas_torneio_ibfk_2` FOREIGN KEY (`equipa1_id`) REFERENCES `equipas` (`id`),
  ADD CONSTRAINT `partidas_torneio_ibfk_3` FOREIGN KEY (`equipa2_id`) REFERENCES `equipas` (`id`),
  ADD CONSTRAINT `partidas_torneio_ibfk_4` FOREIGN KEY (`vencedor_id`) REFERENCES `equipas` (`id`);

--
-- Limitadores para a tabela `partida_mapa`
--
ALTER TABLE `partida_mapa`
  ADD CONSTRAINT `partida_mapa_ibfk_1` FOREIGN KEY (`partida_id`) REFERENCES `partidas_torneio` (`id`),
  ADD CONSTRAINT `partida_mapa_ibfk_2` FOREIGN KEY (`mapa_id`) REFERENCES `mapas` (`id`),
  ADD CONSTRAINT `partida_mapa_ibfk_3` FOREIGN KEY (`vencedor_id`) REFERENCES `equipas` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
