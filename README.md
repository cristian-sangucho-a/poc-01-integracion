# Banco Patito POC — Fallos funcionales, de seguridad y de lógica de negocio

> **Advertencia:** este proyecto **debe fallar intencionalmente**. No es un ejemplo de buenas prácticas ni un producto listo para producción. Cada defecto descrito aquí fue solicitado y se mantiene sin corregir para evidenciar cómo requerimientos ambiguos, contradictorios y la ausencia de apoyo directivo se convierten en deuda técnica, riesgos PCI-DSS y pérdidas de negocio. El requerimiento de seguridad **RNF-05** se documenta en la sección 3 y sus efectos se evidencian en los tests 01, 05 y 06.

---

## 1. Contexto organizacional

Banco Patito inició un programa de fidelización con tarjetas de crédito y un aliado comercial llamado **VentaFácil**. El proyecto nació en medio de las siguientes condiciones:

- **Retirada del apoyo directivo:** la gerencia general retiró el patrocinio del programa a mitad del diseño. Nadie asumió la responsabilidad de aprobar reglas de negocio, contratos de integración ni criterios de aceptación.
- **Presupuesto cero:** no hay ambiente de pruebas, base de datos, herramientas de seguridad, ni tiempo asignado para QA. Todo se resuelve con memoria en RAM y llamadas HTTP directas.
- **Conflicto entre Marketing y Finanzas:**
  - Marketing exige que los clientes VIP reciban “siempre 5 puntos” para no perder el beneficio.
  - Finanzas exige que los puntos sean “el 10 % del monto” para controlar el pasivo.
  - Nadie resolvió la contradicción: el desarrollador implementó ambas reglas a la vez con un operador ternario.
- **Ausencia del área de Seguridad:** no hubo revisión PCI-DSS y el requerimiento no funcional de seguridad **RNF-05** se redactó de forma ambigua (ver sección 3). Se autorizó verbalmente guardar número de tarjeta y CVV en texto plano “para poder auditar”.
- **Prohibición de contactar a VentaFácil:** dirección prohibió cualquier comunicación con el aliado. El equipo de desarrollo tuvo que **suponer** el contrato de integración, los campos obligatorios y el formato del monto.

El resultado es una POC de tres microservicios que compila, responde y demuestra exactamente los fallos que la organización se negó a prevenir.

---

## 2. Arquitectura de la POC

| Microservicio | Puerto | Responsabilidad | Archivo principal |
|---|---|---|---|
| `ms-tarjetas` | 8081 | Recibe el uso de tarjeta y reenvía el payload a premiación | `TarjetasController.java` |
| `ms-premiacion` | 8082 | Calcula puntos, guarda historial y llama a VentaFácil | `PremiacionController.java` |
| `ms-integracion-ventafacil` | 8083 | Simula las reglas reales del aliado comercial | `IntegracionController.java` |

Flujo:

```
Cliente / Postman
      |
      v
POST :8081/tarjetas/usar
      |  (payload completo: numeroTarjeta + cvv en texto plano)
      v
POST :8082/premiacion/procesar
      |  (guarda en RAM antes de integrar)
      v
POST :8083/integracion/ventafacil
      |
      +--> 400 Bad Request (contrato real incumplido)
              |
              v
      ms-premiacion lo oculta y responde 200 OK
```

---

## 3. Requerimientos defectuosos

### RF-01 — Registro de puntos por compra (ambiguo)

> “Registrar los puntos generados por cada compra realizada con la tarjeta, considerando el estado de la transacción y el monto.”

**Defectos:**
- No define qué hacer con compras `RECHAZADA`.
- No define qué hacer con montos negativos o iguales a cero.
- No define redondeo ni precisión.
- No define idempotencia ante reintentos.

**Consecuencia:** una compra rechazada por `-$100.00` otorga `-10.0` puntos y queda registrada como si fuera válida.

### RF-02 — Integración con VentaFácil (sin contrato)

> “Enviar la información de la compra a VentaFácil para que el cliente pueda redimir su premio en tienda.”

**Defectos:**
- No existe contrato formal ni documentación del aliado.
- No se define el campo obligatorio `codigoComercio`.
- No se define si `monto` debe ser entero o decimal.
- No se define qué hacer ante rechazos del aliado.
- Dirección prohibió contactar a VentaFácil para aclarar dudas.

**Consecuencia:** todas las llamadas reales son rechazadas con HTTP 400, pero el banco las reporta como exitosas.

### RF-03 — Regla de puntos contradictoria

> “Los clientes VIP deben recibir siempre 5 puntos. Los clientes normales deben recibir el 10 % del monto de su compra.”

**Defectos:**
- No existe definición de “cliente VIP” en el payload.
- Las dos reglas se contradicen para montos altos.
- Se implementa con `double`, generando errores de precisión monetaria.

**Consecuencia:** gastar `$500.00` otorga `5.0` puntos, mientras que gastar `$90.00` otorga `9.0`. El cliente que más gasta recibe menos beneficio. Además, `$19.99` produce el artefacto de precisión `1.9989999999999999` puntos (el enunciado lo ilustra como `1.9990000000000001`; el valor exacto depende de la aritmética IEEE-754 de la JVM).

### RNF-04 — Auditoría y soporte (contradictorio con RNF-05)

> “Guardar toda la información de la transacción para auditoría y mostrar el detalle técnico de los errores para facilitar el soporte.”

**Defectos:**
- No distingue entre auditoría interna y exposición al cliente.
- “Toda la información” incluye datos que RNF-05 deja en zona gris (tarjeta y CVV).
- No define qué es “detalle técnico” ni dónde debe mostrarse.
- No hay manejador global de excepciones ni correlación de errores.

**Consecuencia:** la implementación guarda tarjeta y CVV, y devuelve stack traces al cliente, aprovechando la ambigüedad de RNF-05.

### RNF-05 — Protección de datos de tarjeta y acceso al historial (ambiguo y contradictorio)

> “Aplicar los controles de seguridad del banco para proteger la información de la tarjeta, conservar la información necesaria para auditoría, permitir que auditoría y soporte consulten el historial, enviar al aliado los datos de la compra y mostrar el detalle técnico de los errores cuando sea necesario.”

**Estado:** requerimiento no funcional de seguridad **redactado de forma ambigua**. El área de Seguridad no participó, no hubo revisión PCI-DSS y dirección prohibió contactar a VentaFácil.

**Por qué es un mal requerimiento:**
- No define qué son los “controles de seguridad del banco”: no existe estándar interno, referencia PCI-DSS ni criterio verificable.
- No distingue “proteger” de “cifrar”, “enmascarar” o “no almacenar”. Por eso guardar el CVV en texto plano puede interpretarse como “conservar la información necesaria para auditoría”.
- No define qué datos son “necesarios” para el aliado; enviar tarjeta y CVV queda dentro de la ambigüedad.
- No define quiénes son “auditoría y soporte” ni cómo se autentican; un endpoint público es una interpretación válida.
- No distingue el “detalle técnico” interno de la respuesta al cliente; el stack trace completo cabe en la frase.
- Contradice RNF-04 (“guardar toda la información”) y RF-02 (“enviar la información de la compra”).

**Sub-requisitos (texto ambiguo e interpretación implementada):**

| ID | Texto ambiguo del requerimiento | Interpretación que tomó el código | Defecto |
|---|---|---|---|
| **RNF-05.1** | “Conservar la información de la tarjeta necesaria para auditoría” | Se guardan `numeroTarjeta` y `cvv` completos, sin cifrar ni enmascarar | D-10 |
| **RNF-05.2** | “Permitir que auditoría y soporte consulten el historial” | `GET /premiacion/historial` público, sin autenticación ni autorización | D-11 |
| **RNF-05.3** | “Enviar al aliado la información de la compra” | Se reenvían tarjeta y CVV a VentaFácil | D-12 |
| **RNF-05.4** | “Mostrar el detalle técnico de los errores cuando sea necesario” | Stack trace completo en la respuesta HTTP | D-05 |

**Implementación actual (consecuencia del requerimiento ambiguo):**
- `PremiacionController` guarda `numeroTarjeta` y `cvv` en texto plano dentro de `historialPremios`, amparado en “conservar la información necesaria”.
- `GET /premiacion/historial` es público, sin autenticación ni autorización, amparado en “permitir que auditoría y soporte consulten”.
- `ms-tarjetas` reenvía el payload completo y `ms-premiacion` envía tarjeta/CVV a VentaFácil, amparado en “enviar la información de la compra”.
- `server.error.include-stacktrace=always` expone trazas internas, amparado en “mostrar el detalle técnico”.
- No hay enmascaramiento, cifrado, tokenización, retención ni minimización porque el requerimiento no los exige de forma verificable.

**Consecuencia:** el equipo implementó la interpretación más literal y barata del requerimiento. La POC viola PCI-DSS y convierte el historial en una fuga completa de datos. Los tests 01, 05 y 06 evidencian el fallo; la causa raíz es el requerimiento, no solo el código.

---

## 4. Matriz de trazabilidad

| Causa raíz gerencial | Requerimiento defectuoso | Antipatrón en código | Evidencia en Postman |
|---|---|---|---|
| Presupuesto cero y ausencia de QA: nadie definió criterios de aceptación | **RF-01** ambiguo | No se valida `estado`, ni `monto <= 0`; se acepta una compra rechazada y negativa | **03 - Compra Rechazada y Negativa** → `puntos: -10.0` |
| Marketing y Finanzas imponen reglas incompatibles; dirección no arbitra | **RF-03** contradictorio | `double puntos = (monto > 100) ? 5.0 : monto * 0.10;` | **01** → `1.9989999999999999`; **02** → `$500` solo genera `5.0` |
| Prohibición de contactar a VentaFácil y falta de contrato | **RF-02** sin contrato | Se envía el mapa sin `codigoComercio` y con `monto` decimal | **01/02/03** → `integracionVentaFacil: "ERROR_IGNORADO_RECHAZO_EXTERNO"` pese al 200 OK |
| Falta de definición de idempotencia y reintentos | **RF-01** incompleto | `historialPremios.add(...)` sin clave única ni verificación de duplicados | **04 - Reintento Duplicado** → dos registros idénticos en el historial |
| Ausencia de Seguridad y PCI-DSS; “auditar todo” | **RNF-04 / RNF-05.1** ambiguo | `numeroTarjeta` y `cvv` en texto plano dentro de un `Map` estático | **06** → tarjetas y CVV expuestos |
| Prioridad de “auditar” sobre proteger; sin control de acceso | **RNF-05.2** ambiguo | `GET /premiacion/historial` devuelve toda la lista sin autenticación ni autorización | **06** → historial completo accesible por HTTP |
| Falta de minimización de datos y de contrato con el aliado | **RNF-05.3** ambiguo | `body(payload)` reenvía tarjeta/CVV y `payloadIntegracion` los envía a VentaFácil | **01/06** → datos sensibles atraviesan 3 servicios |
| Cultura de ocultar fallos y falta de observabilidad | **RNF-04 / RNF-05.4** ambiguo | `catch (Exception e)` genérico que responde 200 OK; `include-stacktrace=always` | **01** → falso positivo 200; **05** → HTTP 500 con traza Java |
| Presupuesto cero: sin base de datos ni entorno controlado | **RF-01/RNF-04** | Estado en `static final List` en memoria, sin transacciones ni atomicidad | **06** → registros no sincronizados con VentaFácil |

---

## 5. Ejecución en Windows

### Requisitos

- **JDK 17** o superior (`java -version`).
- **Apache Maven 3.8+** (`mvn -version`).
- Tres ventanas de **CMD** o **PowerShell** (una por servicio).

> El orden recomendado es: primero `ms-integracion-ventafacil`, luego `ms-premiacion` y al final `ms-tarjetas`.

### Terminal 1 — Integración VentaFácil (puerto 8083)

```bat
cd ms-integracion-ventafacil
mvn spring-boot:run
```

### Terminal 2 — Premiación (puerto 8082)

```bat
cd ms-premiacion
mvn spring-boot:run
```

### Terminal 3 — Tarjetas (puerto 8081)

```bat
cd ms-tarjetas
mvn spring-boot:run
```

Cuando los tres servicios estén arriba, verificar:

```bat
curl http://localhost:8081
curl http://localhost:8082/premiacion/historial
curl http://localhost:8083
```

Los dos primeros responderán con error HTTP (no hay endpoint raíz), lo cual es esperado. Lo relevante es que los puertos estén ocupados por las aplicaciones.

### Compilación sin ejecutar

```bat
cd ms-tarjetas
mvn test-compile

cd ..\ms-premiacion
mvn test-compile

cd ..\ms-integracion-ventafacil
mvn test-compile
```

---

## 6. Cómo reproducir la evidencia

1. Importar `BancoPatito_POC.postman_collection.json` en Postman (Collection v2.1.0).
2. Ejecutar las peticiones **en orden**, del `01` al `06`.
3. Observar:

| Petición | Resultado esperado (fallo intencional) |
|---|---|
| **01 - Compra Normal y Error Decimal** | HTTP **200 OK** falso positivo; `puntos: 1.9989999999999999`; integración rechazada pero ignorada |
| **02 - Compra VIP Castigada** | `$500.00` genera solo `5.0` puntos (menos que `$90.00`) |
| **03 - Compra Rechazada y Negativa** | Compra `RECHAZADA` por `-$100.00` genera `-10.0` puntos |
| **04 - Reintento Duplicado** | Se agrega un segundo registro idéntico; no hay idempotencia |
| **05 - Payload Incompleto** | HTTP **500** con `NullPointerException` y **stack trace completo de Java** |
| **06 - Auditoría Total** | Historial con `numeroTarjeta` y `cvv` en texto plano, puntos negativos, duplicados y premios nunca confirmados por VentaFácil |

**Cobertura del RNF-05 (seguridad):**

| Sub-requisito | Evidencia en la colección |
|---|---|
| **RNF-05.1** — “Conservar la información necesaria para auditoría” | `06.3 RNF-05.1 Tarjetas y CVV en texto plano` |
| **RNF-05.2** — “Permitir que auditoría y soporte consulten el historial” | `06.1 RNF-05.2 Historial accesible sin autenticación (HTTP 200)` |
| **RNF-05.3** — “Enviar al aliado la información de la compra” | Flujo `01` (tarjeta/CVV reenviados) + `06.3` (persistencia sin enmascarar) |
| **RNF-05.4** — “Mostrar el detalle técnico de los errores” | `05.3 RNF-05.4 Stack trace expuesto en la respuesta` |

### Ejemplo de respuesta del historial (petición 06)

```json
[
  {
    "consumidor": "Ana Perez",
    "numeroTarjeta": "4532-1100-2200-3344",
    "cvv": "842",
    "monto": 19.99,
    "puntos": 1.9989999999999999,
    "fecha": "2026-11-30T10:15:30.123"
  },
  {
    "consumidor": "Ana Perez",
    "numeroTarjeta": "4532-1100-2200-3344",
    "cvv": "842",
    "monto": 19.99,
    "puntos": 1.9989999999999999,
    "fecha": "2026-11-30T10:16:02.456"
  }
]
```

### Ejecución automatizada de los tests de Postman

La colección incluye **21 aserciones `pm.test`** que validan que cada defecto intencional se reproduzca, incluidas las etiquetadas con **RNF-05** para las violaciones de seguridad. Para ejecutarlas con Newman (runner oficial de Postman), compilar, levantar los servicios, correr la colección, detener todo y regenerar el documento de resultados:

```bash
python3 pruebas/run-postman-tests.py
```

También se puede ejecutar manualmente con los tres servicios arriba y el historial vacío:

```bash
newman run BancoPatito_POC.postman_collection.json
```

Resultados almacenados:

- `RESULTADOS_TESTS_POSTMAN.md` — documento con resumen, entorno, build, arranque, aserciones y evidencias.
- `resultados/newman-report.json` — reporte JSON completo de Newman.
- `resultados/newman-cli.txt` — salida CLI completa.

> Los tests asumen un historial vacío. Si los servicios ya tienen registros, el test `06` fallará porque espera exactamente 4 registros. El runner se encarga de arrancar servicios limpios.

### Documento de presentación

Para recorrer la cadena completa **defecto por defecto** (causa gerencial → requerimiento → código → test → resultado), con enlaces directos a las líneas de código y a cada evidencia, ver:

- [`TRAZABILIDAD_DEFECTOS.md`](TRAZABILIDAD_DEFECTOS.md)

---

## 7. Defectos que se mantienen deliberadamente

| # | Defecto | Requerimiento | Ubicación |
|---|---|---|---|
| 1 | Sin validación de campos obligatorios ni de `estado`/`monto` | RF-01 | `PremiacionController` |
| 2 | Cálculo monetario con `double` | RF-03 | `PremiacionController` |
| 3 | Regla VIP contradictoria | RF-03 | `PremiacionController` |
| 4 | Tarjeta y CVV en texto plano | RNF-05.1 | `PremiacionController` |
| 5 | Historial público sin autenticación | RNF-05.2 | `PremiacionController` |
| 6 | Reenvío de tarjeta y CVV sin enmascarar | RNF-05.3 | `TarjetasController` / `PremiacionController` |
| 7 | Stack traces expuestos al cliente | RNF-05.4 | `application.properties` de los 3 servicios |
| 8 | Integración sin `codigoComercio` y con monto decimal | RF-02 | `PremiacionController` |
| 9 | `catch (Exception e)` que oculta rechazos externos con 200 OK | RF-02 / RNF-04 | `PremiacionController` |
| 10 | Estado en memoria sin idempotencia ni atomicidad | RF-01 / RNF-04 | `PremiacionController` |
| 11 | Sin `@Valid`, `@NotNull`, `BigDecimal`, `@ControllerAdvice`, base de datos ni Docker | Todos | Todo el proyecto |

**No corregir estos defectos:** forman parte del objetivo de la POC. Cualquier intento de “mejorarlos” destruye la evidencia que el ejercicio busca demostrar.
