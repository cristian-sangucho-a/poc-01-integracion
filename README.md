# Banco Patito POC — Fallos funcionales, de seguridad y de lógica de negocio

> **Advertencia:** este proyecto **debe fallar intencionalmente**. No es un ejemplo de buenas prácticas ni un producto listo para producción. Cada defecto descrito aquí fue solicitado y se mantiene sin corregir para evidenciar cómo requerimientos ambiguos, contradictorios y la ausencia de apoyo directivo se convierten en deuda técnica, riesgos PCI-DSS y pérdidas de negocio.

---

## 1. Contexto organizacional

Banco Patito inició un programa de fidelización con tarjetas de crédito y un aliado comercial llamado **VentaFácil**. El proyecto nació en medio de las siguientes condiciones:

- **Retirada del apoyo directivo:** la gerencia general retiró el patrocinio del programa a mitad del diseño. Nadie asumió la responsabilidad de aprobar reglas de negocio, contratos de integración ni criterios de aceptación.
- **Presupuesto cero:** no hay ambiente de pruebas, base de datos, herramientas de seguridad, ni tiempo asignado para QA. Todo se resuelve con memoria en RAM y llamadas HTTP directas.
- **Conflicto entre Marketing y Finanzas:**
  - Marketing exige que los clientes VIP reciban “siempre 5 puntos” para no perder el beneficio.
  - Finanzas exige que los puntos sean “el 10 % del monto” para controlar el pasivo.
  - Nadie resolvió la contradicción: el desarrollador implementó ambas reglas a la vez con un operador ternario.
- **Ausencia del área de Seguridad:** no hubo revisión PCI-DSS. Se autorizó verbalmente guardar número de tarjeta y CVV en texto plano “para poder auditar”.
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

### RNF-04 — Auditoría y soporte (contradictorio con seguridad)

> “Guardar toda la información de la transacción para auditoría y mostrar el detalle técnico de los errores para facilitar el soporte.”

**Defectos:**
- “Toda la información” incluye número de tarjeta y CVV, violando PCI-DSS.
- El historial es público vía `GET /premiacion/historial`.
- `server.error.include-stacktrace=always` expone trazas internas de Java al cliente.
- No hay enmascaramiento, cifrado, autenticación ni autorización.
- No hay manejador global de excepciones ni correlación de errores.

**Consecuencia:** cualquier persona con acceso a la red puede leer tarjetas y CVV completos, además de obtener rutas y clases internas desde un HTTP 500.

---

## 4. Matriz de trazabilidad

| Causa raíz gerencial | Requerimiento defectuoso | Antipatrón en código | Evidencia en Postman |
|---|---|---|---|
| Presupuesto cero y ausencia de QA: nadie definió criterios de aceptación | **RF-01** ambiguo | No se valida `estado`, ni `monto <= 0`; se acepta una compra rechazada y negativa | **03 - Compra Rechazada y Negativa** → `puntos: -10.0` |
| Marketing y Finanzas imponen reglas incompatibles; dirección no arbitra | **RF-03** contradictorio | `double puntos = (monto > 100) ? 5.0 : monto * 0.10;` | **01** → `1.9989999999999999`; **02** → `$500` solo genera `5.0` |
| Prohibición de contactar a VentaFácil y falta de contrato | **RF-02** sin contrato | Se envía el mapa sin `codigoComercio` y con `monto` decimal | **01/02/03** → `integracionVentaFacil: "ERROR_IGNORADO_RECHAZO_EXTERNO"` pese al 200 OK |
| Falta de definición de idempotencia y reintentos | **RF-01** incompleto | `historialPremios.add(...)` sin clave única ni verificación de duplicados | **04 - Reintento Duplicado** → dos registros idénticos en el historial |
| Ausencia de Seguridad y PCI-DSS; “auditar todo” | **RNF-04** contradictorio | `numeroTarjeta` y `cvv` en texto plano dentro de un `Map` estático y endpoint de historial sin protección | **06 - Auditoría Total** → tarjetas, CVV, puntos negativos y duplicados expuestos |
| Cultura de ocultar fallos y falta de observabilidad | **RNF-04** / **RF-02** | `catch (Exception e)` genérico que responde 200 OK; `include-stacktrace=always` | **01** → falso positivo 200; **05** → HTTP 500 con traza Java |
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

La colección incluye **21 aserciones `pm.test`** que validan que cada defecto intencional se reproduzca. Para ejecutarlas con Newman (runner oficial de Postman), compilar, levantar los servicios, correr la colección, detener todo y regenerar el documento de resultados:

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

| # | Defecto | Ubicación |
|---|---|---|
| 1 | Sin validación de campos obligatorios ni de `estado`/`monto` | `PremiacionController` |
| 2 | Cálculo monetario con `double` | `PremiacionController` |
| 3 | Datos PCI-DSS en texto plano y endpoint de historial sin protección | `PremiacionController` |
| 4 | Integración sin `codigoComercio` y con monto decimal | `PremiacionController` |
| 5 | `catch (Exception e)` que oculta rechazos externos con 200 OK | `PremiacionController` |
| 6 | Estado en memoria sin idempotencia ni atomicidad | `PremiacionController` |
| 7 | Reenvío de tarjeta y CVV sin enmascarar | `TarjetasController` |
| 8 | Stack traces expuestos al cliente | `application.properties` de los 3 servicios |
| 9 | Sin `@Valid`, `@NotNull`, `BigDecimal`, `@ControllerAdvice`, base de datos ni Docker | Todo el proyecto |

**No corregir estos defectos:** forman parte del objetivo de la POC. Cualquier intento de “mejorarlos” destruye la evidencia que el ejercicio busca demostrar.
