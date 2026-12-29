-- DATOS FICTICIOS DE DEMOSTRACIÓN (TASK-002). Ninguna persona, correo ni teléfono es real.
-- 30 clientes y 70 compras. Identificadores a partir de 900000001, separados de los reales.
-- Solo inserta: no modifica ni borra nada. Repetirlo no duplica registros.
-- Las compras solo se insertan para los clientes creados en esa misma ejecución.
-- Cómo cargarlo y retirarlo: database/docs/datos-demo.md

SET client_encoding = 'UTF8';

WITH datos (n, nombre, apellidos, telefono, email) AS (
    VALUES
        (1, 'Aitor', 'Perez Martinez', '+34 000 100 001', 'aitor.perez@example.com'),
        (2, 'Marta', 'García López', '000 100 002', 'marta.garcia@example.com'),
        (3, 'Lucía', 'Fernández Ruiz', '+34 000 100 003', 'lucia.fernandez@example.com'),
        (4, 'Hugo', 'Sánchez Gil', '000-100-004', 'hugo.sanchez@example.com'),
        (5, 'Carmen', 'Romero Vidal', '000 100 005', NULL),
        (6, 'Pablo', 'Navarro Cruz', '+34000100006', 'pablo.navarro@example.com'),
        (7, 'Elena', 'Torres Marín', NULL, 'elena.torres@example.com'),
        (8, 'Javier', 'Ramos Ortega', '+34 000 100 008', 'javier.ramos@example.com'),
        (9, 'Nuria', 'Castro Peña', '000 100 009', 'nuria.castro@example.com'),
        (10, 'Sergio', 'Molina Rey', '+34 000 100 010', 'sergio.molina@example.com'),
        (11, 'Laura', 'Delgado Sanz', '000 100 011', 'laura.delgado@example.com'),
        (12, 'Iker', 'Etxeberria Arana', '+34 000 100 012', NULL),
        (13, 'Sofía', 'Morales Cano', '000 100 013', 'sofia.morales@example.com'),
        (14, 'Daniel', 'Iglesias Mora', NULL, 'daniel.iglesias@example.com'),
        (15, 'Alba', 'Herrera Pons', '+34 000 100 015', 'alba.herrera@example.com'),
        (16, 'Rubén', 'Méndez Soler', '000 100 016', 'ruben.mendez@example.com'),
        (17, 'Claudia', 'Vega Roldán', '+34 000 100 017', 'claudia.vega@example.com'),
        (18, 'Mario', 'Pastor Lozano', '000 100 018', 'mario.pastor@example.com'),
        (19, 'Irene', 'Cabrera Font', '+34 000 100 019', NULL),
        (20, 'Álvaro', 'Suárez Bravo', '000 100 020', 'alvaro.suarez@example.com'),
        (21, 'Noelia', 'Pardo Rivas', NULL, 'noelia.pardo@example.com'),
        (22, 'Adrián', 'Bermúdez Casas', '+34 000 100 022', 'adrian.bermudez@example.com'),
        (23, 'Paula', 'Serrano Ibáñez', '000 100 023', 'paula.serrano@example.com'),
        (24, 'Víctor', 'Prieto Luna', '+34 000 100 024', 'victor.prieto@example.com'),
        (25, 'Ana María', 'Gallego Ferrer', '000 100 025', 'anamaria.gallego@example.com'),
        (26, 'Óscar', 'Benítez Mir', '+34 000 100 026', NULL),
        (27, 'Silvia', 'Campos Nieto', '000 100 027', 'silvia.campos@example.com'),
        (28, 'Gorka', 'Zubizarreta', NULL, NULL),
        (29, 'Teresa', 'Aguilar Rius', '+34 000 100 029', 'teresa.aguilar@example.com'),
        (30, 'Manuel', 'Pereira Solís', '000 100 030', 'manuel.pereira@example.com')
),
nuevos AS (
    INSERT INTO clientes (id, nombre, apellidos, telefono, email, fecha_creacion, fecha_actualizacion)
    OVERRIDING SYSTEM VALUE
    SELECT 900000000 + n, nombre, apellidos, telefono, email,
           now() - (31 - n) * interval '5 days', now() - (31 - n) * interval '5 days'
    FROM datos
    ON CONFLICT (id) DO NOTHING
    RETURNING id, fecha_creacion
),
-- Sin compras: clientes 6, 13, 21, 24 y 29.
compras_demo (k, n, descripcion, importe) AS (
    VALUES
        (1, 1, 'Cafetera de goteo', 39.90), (2, 1, 'Filtros de papel', 4.50), (3, 1, 'Molinillo eléctrico', 28.00),
        (4, 2, 'Silla de oficina', 119.00), (5, 2, 'Reposapiés', 22.95), (6, 2, 'Lámpara de escritorio', 31.50),
        (7, 2, 'Alfombrilla', 9.99), (8, 2, 'Soporte de monitor', 45.00), (9, 2, 'Organizador de cables', 7.25),
        (10, 2, 'Cuaderno A4', 3.20), (11, 2, 'Archivador', 12.80),
        (12, 3, 'Teclado inalámbrico', 54.90), (13, 3, 'Ratón óptico', 18.75),
        (14, 4, 'Taladro percutor', 89.00), (15, 4, 'Juego de brocas', 16.40),
        (16, 5, 'Mantel de lino', 27.00), (17, 5, 'Servilletas (6 uds.)', 14.00), (18, 5, 'Vajilla 12 piezas', 72.50),
        (19, 7, 'Zapatillas de running', 84.95), (20, 7, 'Calcetines técnicos', 11.90),
        (21, 8, 'Monitor 27 pulgadas', 229.00), (22, 8, 'Cable HDMI', 8.50), (23, 8, 'Webcam', 49.99),
        (24, 8, 'Auriculares', 65.00), (25, 8, 'Micrófono USB', 58.00), (26, 8, 'Regleta', 13.45),
        (27, 9, 'Maceta grande', 24.00), (28, 9, 'Sustrato 20 l', 9.80),
        (29, 10, 'Bicicleta urbana', 345.00), (30, 10, 'Casco', 39.00), (31, 10, 'Candado', 21.50),
        (32, 11, 'Perfume 50 ml', 47.00),
        (33, 12, 'Mochila 30 l', 59.95), (34, 12, 'Botella térmica', 19.90),
        (35, 14, 'Sartén antiadherente', 26.30), (36, 14, 'Olla a presión', 68.00),
        (37, 15, 'Cortinas', 52.00), (38, 15, 'Barra de cortina', 17.60), (39, 15, 'Cojines (2 uds.)', 23.00),
        (40, 16, 'Impresora láser', 139.00), (41, 16, 'Tóner', 62.90),
        (42, 17, 'Libro de cocina', 29.50),
        (43, 18, 'Set de destornilladores', 33.00), (44, 18, 'Cinta métrica', 6.75), (45, 18, 'Nivel láser', 41.00),
        (46, 19, 'Manta de sofá', 34.90), (47, 19, 'Vela aromática', 12.00),
        (48, 20, 'Tablet 10 pulgadas', 199.00), (49, 20, 'Funda', 18.00), (50, 20, 'Protector de pantalla', 0.00),
        (51, 22, 'Batidora', 44.50), (52, 22, 'Báscula de cocina', 15.99),
        (53, 23, 'Raqueta de pádel', 95.00), (54, 23, 'Bote de pelotas', 5.90),
        (55, 25, 'Colchón 150 cm', 389.00), (56, 25, 'Almohadas (2 uds.)', 36.00), (57, 25, 'Sábanas', 42.75),
        (58, 26, 'Cargador rápido', 24.90),
        (59, 27, 'Plancha de vapor', 57.00), (60, 27, 'Tabla de planchar', 32.00),
        (61, 28, 'Reparación de pequeño electrodoméstico', 25.00),
        (62, 30, 'Escritorio elevable', 279.00), (63, 30, 'Cajonera', 74.00), (64, 30, 'Silla ergonómica', 189.00),
        (65, 30, 'Flexo LED', 26.00), (66, 30, 'Pizarra blanca', 38.50), (67, 30, 'Rotuladores', 6.40),
        (68, 4, 'Caja de tornillería', 10.20), (69, 11, 'Neceser', 14.50), (70, 17, 'Delantal', 13.00)
)
INSERT INTO compras (id, cliente_id, descripcion, importe, fecha_compra, fecha_creacion, fecha_actualizacion)
OVERRIDING SYSTEM VALUE
SELECT 900000000 + c.k, nuevos.id, c.descripcion, c.importe, f.fecha, f.fecha, f.fecha
FROM compras_demo AS c
JOIN nuevos ON nuevos.id = 900000000 + c.n
CROSS JOIN LATERAL (
    -- Posterior al alta del cliente y nunca futura.
    SELECT least(now(), nuevos.fecha_creacion + (c.k % 9) * interval '12 hours' + c.k * interval '1 minute') AS fecha
) AS f
ON CONFLICT (id) DO NOTHING;
