# Feature Specification: Mini CRM — MVP integrado

**Feature Branch**: `001-mini-crm-mvp` (identificador de feature; el proyecto no es un repositorio Git, no existe la rama)

**Created**: 2026-12-28

**Status**: Implementada según las propuestas de plan.md; pendiente de revisión y aprobación

**Input**: User description: "MVP integrado de Mini CRM: acceso con una cuenta local, gestión de clientes, búsqueda por nombre o teléfono, gestión de compras e historial, ejecutado en local y accesible desde una LAN de confianza."

> Fuente de comportamiento del MVP. El contexto global está en [`docs/`](../../docs/README.md), el enfoque técnico en [plan.md](plan.md) y el trabajo en [tasks.md](tasks.md).
>
> Convención: lo que no lleva marca está **confirmado**. `PROPUESTO` es una recomendación sin aceptar. `[NEEDS CLARIFICATION: D-xx …]` es una decisión abierta, detallada en el registro de [plan.md](plan.md#registro-de-decisiones-abiertas).

## User Scenarios & Testing *(mandatory)*

La prioridad y el orden de las historias son una propuesta basada en sus dependencias.

```text
US1 Login ──► US2 Clientes ──┬──► US3 Búsqueda
                             └──► US4 Compras ──► US5 Historial
```

### User Story 1 - Acceso con la cuenta local (Priority: P1)

La persona responsable entra con el usuario `jefe` y su contraseña, y cierra sesión cuando termina.

**Why this priority**: protege los datos de clientes; todas las demás historias requieren sesión.

**Independent Test**: con una cuenta configurada, iniciar sesión, comprobar que se accede a la aplicación, cerrar sesión y comprobar que se deja de acceder.

**Acceptance Scenarios**:

1. **Given** la cuenta `jefe` configurada, **When** se envían credenciales correctas, **Then** se concede el acceso.
2. **Given** la cuenta configurada, **When** el usuario o la contraseña son incorrectos, **Then** se deniega el acceso sin revelar cuál de los dos falla (PROPUESTO).
3. **Given** ninguna sesión válida, **When** se pide cualquier operación sobre clientes o compras, **Then** se rechaza.
4. **Given** una sesión iniciada, **When** se cierra la sesión, **Then** las siguientes operaciones se rechazan.
5. **Given** una instalación sin contraseña configurada, **When** se intenta entrar, **Then** no se concede acceso con ninguna contraseña por defecto (PROPUESTO).

---

### User Story 2 - Gestión de clientes (Priority: P2)

Registrar, listar, abrir la ficha, modificar y eliminar clientes.

**Why this priority**: es la entidad de la que dependen búsqueda, compras e historial.

**Independent Test**: crear un cliente, verlo en el listado, abrir su ficha, modificarlo y eliminarlo.

**Acceptance Scenarios**:

1. **Given** una sesión, **When** se registra un cliente con nombre y apellidos, **Then** se guarda, aunque no tenga teléfono ni email, y el servidor le asigna las fechas.
2. **Given** una sesión, **When** falta nombre o apellidos, **Then** no se guarda y se informa del campo.
3. **Given** más de cinco clientes, **When** se abre el listado, **Then** se muestran del más reciente al más antiguo, según la fecha de alta, con cinco por página y sin opciones de orden ni tamaño.
4. **Given** un cliente, **When** se modifica un campo, **Then** la ficha muestra el nuevo valor y la fecha de actualización cambia.
5. **Given** un cliente con compras, **When** se elimina, **Then** desaparecen el cliente y todas sus compras.

---

### User Story 3 - Búsqueda de clientes (Priority: P3)

Encontrar un cliente por parte de su nombre o por su teléfono.

**Why this priority**: localizar la ficha es necesario cuando el listado crece.

**Independent Test**: con clientes de ejemplo, buscar por un fragmento de nombre en mayúsculas y por un teléfono con y sin `+34`.

**Acceptance Scenarios**:

1. **Given** un cliente `Aitor` con apellidos `Perez Martinez`, **When** se escribe `pere`, **Then** aparece sin pulsar Enter ni Buscar; al escribir `itor` o `martinez`, no aparece.
2. **Given** un teléfono guardado como `+34600000000`, **When** se busca `600000000`, **Then** aparece.
3. **Given** un teléfono guardado como `600000000`, **When** se busca `+34600000000`, **Then** aparece.
4. **Given** una búsqueda por teléfono, **When** los dígitos solo figuran en otro campo, **Then** no hay coincidencia.
5. **Given** ningún cliente coincidente, **When** se busca, **Then** se muestra un resultado vacío, sin error.
6. **Given** los teléfonos `600111222` y `6001112223`, **When** se busca `600111222`, **Then** solo aparece el exacto; **When** se busca `60011122`, **Then** aparecen los dos.
7. **Given** una búsqueda en curso, **When** se cambia el texto o el tipo, **Then** se vuelve a la primera página y una respuesta anterior que llegue tarde no sustituye a la nueva.

---

### User Story 4 - Gestión de compras (Priority: P4)

Registrar una compra en un cliente y consultarla, modificarla o eliminarla.

**Why this priority**: es el segundo objetivo del producto y necesita clientes.

**Independent Test**: desde la ficha de un cliente, registrar una compra, consultarla, cambiar su importe y eliminarla.

**Acceptance Scenarios**:

1. **Given** un cliente, **When** se registra una compra con descripción e importe, **Then** queda asociada a él, en EUR, con fecha asignada por el servidor.
2. **Given** un cliente, **When** el importe es negativo, **Then** la compra se rechaza.
3. **Given** un cliente, **When** el importe es `0.00`, **Then** la compra se acepta.
4. **Given** un cliente inexistente, **When** se intenta registrar una compra, **Then** se rechaza.
5. **Given** una compra, **When** se modifica o elimina, **Then** el cambio se refleja al consultarla y el cliente se conserva.

---

### User Story 5 - Historial de compras (Priority: P5)

Ver en la ficha las compras de un cliente.

**Why this priority**: presenta las compras ya registradas.

**Independent Test**: con dos clientes y compras en ambos, abrir cada historial y comprobar contenido, orden y páginas.

**Acceptance Scenarios**:

1. **Given** dos clientes con compras, **When** se abre el historial de uno, **Then** solo aparecen las suyas.
2. **Given** un cliente sin compras, **When** se abre su historial, **Then** se muestra vacío, sin error.
3. **Given** más de cinco compras, **When** se abre el historial, **Then** se muestran de la más reciente a la más antigua, según la fecha de compra, cinco por página.
4. **Given** un cliente inexistente, **When** se pide su historial, **Then** se informa de que no existe.

---

### Edge Cases

- Dos registros con la misma fecha: el orden debe ser estable entre páginas (PROPUESTO: desempate por `id` descendente).
- Página posterior a la última, o número de página no válido. [NEEDS CLARIFICATION: D-05]
- Se elimina el único elemento de la última página. [NEEDS CLARIFICATION: D-05]
- Búsqueda vacía: se muestra el listado completo. Teléfono que queda vacío al normalizar (p. ej. solo `+34`): sin resultados.
- Caracteres `%` o `_` en una búsqueda: se tratan como texto literal (PROPUESTO).
- Los acentos se distinguen (`García` no coincide con `garcia`); no se ha pedido cambiarlo.
- Importe con más de dos decimales o superior a `99999999.99`: no debe guardarse alterado sin aviso (PROPUESTO: rechazar). [NEEDS CLARIFICATION: D-07]
- Sesión caducada mientras hay un formulario abierto. [NEEDS CLARIFICATION: D-09]
- Edición simultánea desde dos dispositivos. [NEEDS CLARIFICATION: D-15]
- Cliente eliminado desde otro dispositivo mientras está abierta su ficha: la operación informa de que no existe.
- Base de datos no disponible: se muestra un error sin detalles internos (PROPUESTO).

## Requirements *(mandatory)*

### Functional Requirements

La columna de trazabilidad remite a los `RF` de [02-requirements.md](../../docs/02-requirements.md).

**Acceso**

- **FR-001**: El sistema MUST ofrecer una única cuenta local con usuario `jefe`. (US1)
- **FR-002**: El sistema MUST exigir autenticación para toda operación sobre clientes y compras. (US1)
- **FR-003**: La contraseña MUST poder configurarse localmente y MUST NOT figurar en el código ni en el repositorio. Debe ser fácil de recordar. [NEEDS CLARIFICATION: D-09 configuración, almacenamiento, sesión, cambio y recuperación]
- **FR-004**: El usuario MUST poder cerrar sesión. (US1) El detalle de la sesión depende de D-09.

**Clientes (RF-001, RF-002, RF-004, RF-006)**

- **FR-005**: El usuario MUST poder registrar clientes con nombre (máx. 100) y apellidos (máx. 150) obligatorios, y teléfono (máx. 30) y email (máx. 255) opcionales.
- **FR-006**: El usuario MUST poder listar, abrir la ficha, modificar y eliminar clientes.
- **FR-007**: Eliminar un cliente MUST eliminar sus compras (`ON DELETE CASCADE`).
- **FR-008**: El sistema SHOULD pedir confirmación antes de eliminar un cliente o una compra (PROPUESTO). [NEEDS CLARIFICATION: D-14]

**Búsqueda (RF-002)**

- **FR-009**: La búsqueda por nombre MUST encontrar el texto, sin distinguir mayúsculas, como prefijo del valor completo de `nombre` o del de `apellidos`.
- **FR-010**: La búsqueda por teléfono MUST consultar solo el campo teléfono.
- **FR-011**: La búsqueda por teléfono MUST considerar equivalentes un número con prefijo `+34` y sin él, ignorando separadores. Si hay coincidencias exactas MUST mostrar solo esas; si no, las que contienen la secuencia de dígitos seguida y en el mismo orden.
- **FR-011a**: Los resultados MUST actualizarse al escribir, volver a la primera página al cambiar el texto o el tipo, y corresponder siempre al criterio actual.

**Compras e historial (RF-003, RF-004, RF-005, RF-007)**

- **FR-012**: El usuario MUST poder registrar, consultar, modificar y eliminar compras; cada compra pertenece a un cliente.
- **FR-013**: Una compra MUST tener descripción obligatoria (máx. 255) e importe obligatorio, no negativo, en EUR, con precisión `NUMERIC(10,2)`.
- **FR-014**: El usuario MUST poder consultar el historial de compras de un cliente, sin compras de otros.

**Fechas y listados**

- **FR-015**: El servidor MUST asignar automáticamente las fechas. `fecha_compra` es el momento del registro, no se edita y no se admiten compras con fecha pasada. (La feature posterior [002](../002-importacion-excel/spec.md) permite fecha histórica solo en compras importadas.)
- **FR-016**: Los listados MUST ordenarse de más reciente a más antiguo: clientes por fecha de alta y compras por fecha de compra.
- **FR-017**: Los listados MUST mostrar cinco elementos por página, sin opciones de orden ni tamaño.

**Ejecución (RF-008)**

- **FR-018**: La solución MUST ejecutarse en Windows con Docker Compose y ser accesible desde dispositivos de la misma LAN de confianza.
- **FR-019**: El acceso MUST ser por HTTP, con frontend y API en el mismo origen. El tráfico, incluidas las credenciales, no va cifrado; riesgo aceptado, ver [03-architecture.md](../../docs/03-architecture.md#seguridad-y-riesgo-aceptado).
- **FR-020**: Los datos MUST persistir al reiniciar o recrear los contenedores.

### Key Entities *(include if feature involves data)*

- **Cuenta**: la única identidad de acceso (`jefe`) y su credencial protegida.
- **Sesión**: acceso temporal concedido tras autenticarse (depende de D-09).
- **Cliente**: nombre, apellidos, teléfono, email y fechas. Tiene cero o más compras.
- **Compra**: descripción, importe en EUR y fechas. Pertenece a un solo cliente.

Detalle en [04-data-model.md](../../docs/04-data-model.md).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de las operaciones sobre clientes y compras sin sesión válida se rechazan.
- **SC-002**: Desde un segundo dispositivo de la LAN se completa el recorrido entrar → crear cliente → registrar compra → ver historial → salir.
- **SC-003**: Todos los casos de búsqueda de US3 devuelven exactamente los clientes esperados de un conjunto de prueba.
- **SC-004**: Ningún historial contiene compras de otro cliente y, tras eliminar un cliente, no queda ninguna compra suya.
- **SC-005**: Los datos creados siguen presentes tras detener y volver a arrancar la solución.
- **SC-006**: La contraseña no aparece en el repositorio, en los registros ni almacenada en claro.

No se han acordado objetivos de rendimiento, capacidad ni tiempos (D-16).

## Assumptions

- Una sola persona responsable usa la cuenta; puede haber acceso desde varios dispositivos.
- La LAN es de confianza y la aplicación no se expone a Internet.
- Fuera del MVP, salvo decisión posterior: roles y multiusuario, importación/exportación, informes y totales, pagos, facturas y albaranes, integraciones externas y funcionamiento sin conexión con el servidor.
- El archivo `.claude/skills/sdd-workflow/a.md` contiene notas sobre albaranes, facturas y extracción con IA; no se trata como requisito. [NEEDS CLARIFICATION: D-18]
