-- =====================================================================
-- Base de datos de SushiCode (bd_sushicode)
-- Exportada desde phpMyAdmin / MariaDB (XAMPP).
--
-- Se puede ejecutar completa desde la consola de MySQL o importarla en
-- phpMyAdmin. Crea la base si no existe y REEMPLAZA las tablas con los
-- datos de este archivo (si ya tenías tablas con el mismo nombre se borran).
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `bd_sushicode` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `bd_sushicode`;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `detallepedido`;
DROP TABLE IF EXISTS `pedidos`;
DROP TABLE IF EXISTS `platillos_menu`;
DROP TABLE IF EXISTS `platillos`;
DROP TABLE IF EXISTS `menu`;
DROP TABLE IF EXISTS `clientes`;
SET FOREIGN_KEY_CHECKS = 1;

-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 05-12-2026 a las 22:58:29
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `bd_sushicode`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clientes`
--

CREATE TABLE `clientes` (
  `id_cliente` int(3) NOT NULL,
  `nombre` tinytext NOT NULL,
  `apellido_paterno` tinytext NOT NULL,
  `apellido_materno` tinytext DEFAULT NULL,
  `telefono` bigint(15) DEFAULT NULL,
  `correo` tinytext DEFAULT NULL,
  `calle` tinytext DEFAULT NULL,
  `numero_exterior` smallint(5) DEFAULT NULL,
  `colonia` tinytext DEFAULT NULL,
  `ciudad` tinytext NOT NULL,
  `estado` tinytext NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `clientes`
--

INSERT INTO `clientes` (`id_cliente`, `nombre`, `apellido_paterno`, `apellido_materno`, `telefono`, `correo`, `calle`, `numero_exterior`, `colonia`, `ciudad`, `estado`) VALUES
(1, 'emiliano', 'cortes', '', 1234567, '', '', 0, '', 'durang', 'durango'),
(2, 'diana', 'soto', '', 12345, '', '', 0, '', 'durangoi', 'durango'),
(3, 'ana', 'corral', '', 123456, '', '', 0, '', 'durango', 'durango'),
(4, 'Diego', 'Aguilar', '', 6183337836, '', '', 0, '', 'Durango', 'Durango'),
(5, 'Lesly', 'Rodrgiuez', '', 6182979559, '', '', 0, '', 'Durango', 'Durango'),
(6, 'Eliza', 'Simental', '', 618, '', '', 0, '', 'Durango', 'Durango'),
(7, 'emii', 'cortes', '', 12345, '', '', 0, '', 'DUrango', 'Durango');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `detallepedido`
--

CREATE TABLE `detallepedido` (
  `id_detalle` int(3) NOT NULL,
  `id_pedido` int(3) NOT NULL,
  `id_platillo` int(3) NOT NULL,
  `cantidad` int(5) NOT NULL,
  `costo_unitario` decimal(10,2) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `detallepedido`
--

INSERT INTO `detallepedido` (`id_detalle`, `id_pedido`, `id_platillo`, `cantidad`, `costo_unitario`, `subtotal`) VALUES
(1, 1, 1, 1, 300.00, 300.00),
(2, 2, 2, 1, 119.00, 119.00),
(3, 2, 11, 1, 20.00, 20.00),
(4, 2, 9, 1, 20.00, 20.00),
(5, 3, 1, 1, 300.00, 300.00),
(6, 4, 2, 1, 119.00, 119.00),
(7, 4, 3, 1, 139.00, 139.00),
(8, 4, 1, 1, 300.00, 300.00),
(9, 4, 7, 1, 15.00, 15.00),
(10, 5, 5, 1, 109.00, 109.00),
(11, 6, 12, 1, 59.00, 59.00),
(12, 7, 11, 1, 20.00, 20.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `menu`
--

CREATE TABLE `menu` (
  `id_menu` int(3) NOT NULL,
  `nombre` tinytext NOT NULL,
  `descripcion` text DEFAULT NULL,
  `disponibilidad` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `menu`
--

INSERT INTO `menu` (`id_menu`, `nombre`, `descripcion`, `disponibilidad`) VALUES
(1, 'noche', 'noche', 1),
(2, 'Rolls', 'Rolls de la casa y arroz para sushi', 1),
(3, 'Salsas', 'Para acompañar tu sushi', 1),
(4, 'Menú infantil', 'Opciones suaves para los más pequeños', 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedidos`
--

CREATE TABLE `pedidos` (
  `id_pedido` int(3) NOT NULL,
  `id_cliente` int(3) NOT NULL,
  `fecha_hora` datetime NOT NULL DEFAULT current_timestamp(),
  `estado` enum('en preparacion','listo') NOT NULL DEFAULT 'en preparacion',
  `total` decimal(10,2) NOT NULL DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `pedidos`
--

INSERT INTO `pedidos` (`id_pedido`, `id_cliente`, `fecha_hora`, `estado`, `total`) VALUES
(1, 1, '2026-11-22 11:51:15', 'en preparacion', 300.00),
(2, 2, '2026-11-22 18:33:23', 'en preparacion', 159.00),
(3, 3, '2026-11-23 07:56:14', 'listo', 300.00),
(4, 4, '2026-11-26 12:54:44', 'en preparacion', 573.00),
(5, 5, '2026-11-27 10:30:31', 'listo', 109.00),
(6, 6, '2026-11-27 10:34:49', 'en preparacion', 59.00),
(7, 7, '2026-12-04 07:39:43', 'en preparacion', 20.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `platillos`
--

CREATE TABLE `platillos` (
  `id_platillo` int(20) NOT NULL,
  `id_menu` int(20) NOT NULL,
  `nombre` text NOT NULL,
  `descripcion` text DEFAULT NULL,
  `categoria` text DEFAULT NULL,
  `precio` decimal(10,2) NOT NULL,
  `disponibilidad` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `platillos`
--

INSERT INTO `platillos` (`id_platillo`, `id_menu`, `nombre`, `descripcion`, `categoria`, `precio`, `disponibilidad`) VALUES
(1, 1, 'sushi', 'noce', 'gala', 300.00, 1),
(2, 2, 'California Roll', 'Por fuera con ajonjolí | 1 hoja de alga nori, 1 taza de arroz para sushi, 1/2 aguacate en tiras, 1/2 pepino en tiras, 100 g de surimi (o cangrejo), Ajonjolí tostado, Queso crema (opcional)', 'Rolls', 119.00, 1),
(3, 2, 'Philadelphia Roll', 'Por dentro con salmón | 1 hoja de alga nori, 1 taza de arroz para sushi, 150 g de salmón fresco, 1/2 aguacate en tiras, Queso crema, Pepino en tiras (opcional)', 'Rolls', 139.00, 1),
(4, 2, 'Spicy Tuna Roll', 'Picante y delicioso | 1 hoja de alga nori, 1 taza de arroz para sushi, 150 g de atún fresco, 1 cda. de mayonesa, 1 cda. de sriracha o salsa picante, Pepino en tiras, Cebollín picado', 'Rolls', 149.00, 1),
(5, 2, 'Roll Vegetariano', 'Fresco y saludable | 1 hoja de alga nori, 1 taza de arroz para sushi, Aguacate en tiras, Pepino en tiras, Zanahoria en tiras, Pimientos en tiras, Hojas de espinaca o lechuga', 'Rolls', 109.00, 1),
(6, 2, 'Arroz para sushi', 'Base para todos | 2 tazas de arroz para sushi, 2 1/2 tazas de agua, 1/4 taza de vinagre de arroz, 2 cdas. de azúcar, 1 cdta. de sal', 'Base', 35.00, 1),
(7, 3, 'Salsa de soya', 'Clásica para mojar tu sushi | 1/2 taza de salsa de soya, 1 cda. de jugo de limón (opcional)', 'Salsas', 15.00, 1),
(8, 3, 'Spicy Mayo', 'Cremosa y picante | 4 cdas. de mayonesa, 2 cdas. de sriracha, 1 cdta. de jugo de limón', 'Salsas', 20.00, 1),
(9, 3, 'Salsa Anguila (Unagi)', 'Dulce y salada | 1/4 taza de salsa de soya, 2 cdas. de azúcar moreno, 2 cdas. de mirin o miel', 'Salsas', 20.00, 1),
(10, 3, 'Ponzu', 'Cítrica y ligera | 1/4 taza de salsa de soya, 2 cdas. de jugo de limón, 1 cda. de vinagre de arroz', 'Salsas', 20.00, 1),
(11, 3, 'Salsa de ajonjolí', 'Suave y cremosa | 3 cdas. de mayonesa, 2 cdas. de aceite de ajonjolí, 1 cda. de vinagre de arroz, 1 cda. de ajonjolí tostado', 'Salsas', 20.00, 1),
(12, 4, 'Mini roll de queso', 'Suave y sin picante | Alga nori, Arroz para sushi, Queso crema, Pepino en tiras', 'Infantil', 59.00, 1),
(13, 4, 'Nuggets de pollo', 'Con arroz | Nuggets de pollo, Arroz blanco, Salsa de soya aparte', 'Infantil', 69.00, 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `platillos_menu`
--

CREATE TABLE `platillos_menu` (
  `id_platillo` int(3) NOT NULL,
  `id_menu` int(3) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `platillos_menu`
--

INSERT INTO `platillos_menu` (`id_platillo`, `id_menu`) VALUES
(1, 1),
(2, 2),
(3, 2),
(4, 2),
(5, 2),
(6, 2),
(7, 3),
(8, 3),
(9, 3),
(10, 3),
(11, 3),
(12, 4),
(13, 4);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD PRIMARY KEY (`id_cliente`);

--
-- Indices de la tabla `detallepedido`
--
ALTER TABLE `detallepedido`
  ADD PRIMARY KEY (`id_detalle`),
  ADD KEY `fk_detalle_pedido` (`id_pedido`),
  ADD KEY `fk_detalle_platillo` (`id_platillo`);

--
-- Indices de la tabla `menu`
--
ALTER TABLE `menu`
  ADD PRIMARY KEY (`id_menu`);

--
-- Indices de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD PRIMARY KEY (`id_pedido`),
  ADD KEY `fk_pedido_cliente` (`id_cliente`);

--
-- Indices de la tabla `platillos`
--
ALTER TABLE `platillos`
  ADD PRIMARY KEY (`id_platillo`),
  ADD KEY `fk_platillo_menu` (`id_menu`);

--
-- Indices de la tabla `platillos_menu`
--
ALTER TABLE `platillos_menu`
  ADD PRIMARY KEY (`id_platillo`,`id_menu`),
  ADD KEY `fk_pm_menu` (`id_menu`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `clientes`
--
ALTER TABLE `clientes`
  MODIFY `id_cliente` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `detallepedido`
--
ALTER TABLE `detallepedido`
  MODIFY `id_detalle` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT de la tabla `menu`
--
ALTER TABLE `menu`
  MODIFY `id_menu` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  MODIFY `id_pedido` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `platillos`
--
ALTER TABLE `platillos`
  MODIFY `id_platillo` int(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `detallepedido`
--
ALTER TABLE `detallepedido`
  ADD CONSTRAINT `fk_detalle_pedido` FOREIGN KEY (`id_pedido`) REFERENCES `pedidos` (`id_pedido`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_detalle_platillo` FOREIGN KEY (`id_platillo`) REFERENCES `platillos` (`id_platillo`);

--
-- Filtros para la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD CONSTRAINT `fk_pedido_cliente` FOREIGN KEY (`id_cliente`) REFERENCES `clientes` (`id_cliente`);

--
-- Filtros para la tabla `platillos`
--
ALTER TABLE `platillos`
  ADD CONSTRAINT `fk_platillo_menu` FOREIGN KEY (`id_menu`) REFERENCES `menu` (`id_menu`);

--
-- Filtros para la tabla `platillos_menu`
--
ALTER TABLE `platillos_menu`
  ADD CONSTRAINT `fk_pm_menu` FOREIGN KEY (`id_menu`) REFERENCES `menu` (`id_menu`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_pm_platillo` FOREIGN KEY (`id_platillo`) REFERENCES `platillos` (`id_platillo`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
