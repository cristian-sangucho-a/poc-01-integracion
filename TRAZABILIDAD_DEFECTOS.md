# Trazabilidad completa de defectos — Banco Patito POC

> **Propósito:** este documento conecta, defecto por defecto, la cadena completa:
> **causa raíz gerencial → requerimiento defectuoso → código → test de Postman → resultado real**.
>
> **Cómo leer los enlaces:**
> - Los enlaces con `#Lxx` abren la **línea exacta** del archivo (GitHub, VS Code o IDE compatible).
> - Los enlaces con `#t01`…`#t06` abren el **resultado de la prueba** en `RESULTADOS_TESTS_POSTMAN.md`.
> - Un **PASS** en este proyecto significa que el **defecto fue reproducido**, no que el sistema esté correcto.

- **Proyecto:** `/Users/cris/dev/repos/poc-01`
- **Fecha del documento:** 2026-11-30
- **Colección:** [BancoPatito_POC.postman_collection.json](BancoPatito_POC.postman_collection.json)
- **Resultados:** [RESULTADOS_TESTS_POSTMAN.md](RESULTADOS_TESTS_POSTMAN.md)
- **Runner:** [pruebas/run-postman-tests.py](pruebas/run-postman-tests.py)
- **Resultado global:** **21/21 aserciones PASS**, 6/6 escenarios, 0 fallos de build o arranque. Recordatorio: PASS = defecto reproducido.

---

## 1. Resumen de la cadena de trazabilidad

```
Causa raíz gerencial
        ↓
Requerimiento defectuoso (RF-01 / RF-02 / RF-03 / RNF-04 / RNF-05)
        ↓
Decisión de implementación en código
        ↓
Test de Postman (pm.test)
        ↓
Resultado real (PASS = defecto reproducido)
```

| ID | Defecto | Requerimiento | Código | Test | Resultado | Severidad |
|---|---|---|---|---|---|---|
| **D-01** | Compra RECHAZADA y negativa otorga puntos | [RF-01](README.md#L56) | [PremiacionController:34-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L34-L44) | [Postman 03](BancoPatito_POC.postman_collection.json#L123-L177) | [T03](RESULTADOS_TESTS_POSTMAN.md#t03) | Crítica |
| **D-02** | Precisión monetaria con `double` | [RF-03](README.md#L81) | [PremiacionController:38-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L38-L44) | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) | Alta |
| **D-03** | Regla VIP contradictoria | [RF-03](README.md#L81) | [PremiacionController:43-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L43-L44) | [Postman 02](BancoPatito_POC.postman_collection.json#L68-L122) | [T02](RESULTADOS_TESTS_POSTMAN.md#t02) | Crítica |
| **D-04** | Payload incompleto provoca NPE 500 | [RF-01](README.md#L56) | [PremiacionController:38](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L38) | [Postman 05](BancoPatito_POC.postman_collection.json#L233-L286) | [T05](RESULTADOS_TESTS_POSTMAN.md#t05) | Alta |
| **D-05** | Stack trace expuesto al cliente | [RNF-05.4](README.md#L125) | [application.properties:3](ms-premiacion/src/main/resources/application.properties#L3) | [Postman 05](BancoPatito_POC.postman_collection.json#L233-L286) | [T05](RESULTADOS_TESTS_POSTMAN.md#t05) | Alta |
| **D-06** | Contrato VentaFácil supuesto | [RF-02](README.md#L68) | [PremiacionController:63-74](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L63-L74) | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) | Crítica |
| **D-07** | Exception swallowing / falso 200 OK | [RF-02](README.md#L68) | [PremiacionController:61-82](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L61-L82) | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) | Crítica |
| **D-08** | Registro antes de confirmar integración | [RF-02](README.md#L68) | [PremiacionController:46-54](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L46-L54) | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) | Alta |
| **D-09** | Falta de idempotencia y duplicados | [RF-01](README.md#L56) | [PremiacionController:28-54](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L28-L54) | [Postman 04](BancoPatito_POC.postman_collection.json#L178-L232) | [T04](RESULTADOS_TESTS_POSTMAN.md#t04) | Alta |
| **D-10** | Tarjeta y CVV almacenados en texto plano | [RNF-05.1](README.md#L122) | [PremiacionController:40-50](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L40-L50) | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) | Crítica |
| **D-11** | Historial público sin autenticación | [RNF-05.2](README.md#L123) | [PremiacionController:85-87](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L85-L87) | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) | Crítica |
| **D-12** | Reenvío de tarjeta/CVV sin enmascarar | [RNF-05.3](README.md#L124) | [TarjetasController:26-31](ms-tarjetas/src/main/java/com/bancopatito/tarjetas/TarjetasController.java#L26-L31) | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) | Crítica |
| **D-13** | Estado en memoria, sin persistencia ni atomicidad | [RNF-04](README.md#L92) | [PremiacionController:28](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L28) | [Postman 04](BancoPatito_POC.postman_collection.json#L178-L232) | [T04](RESULTADOS_TESTS_POSTMAN.md#t04) | Alta |

---

## 2. Mapa de servicios y flujo de la evidencia

| Servicio | Puerto | Archivo | Rol en los defectos |
|---|---|---|---|
| `ms-tarjetas` | 8081 | [TarjetasController.java](ms-tarjetas/src/main/java/com/bancopatito/tarjetas/TarjetasController.java) | Recibe y reenvía tarjeta/CVV sin validar ni enmascarar |
| `ms-premiacion` | 8082 | [PremiacionController.java](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java) | Calcula puntos, guarda historial y llama a VentaFácil |
| `ms-integracion-ventafacil` | 8083 | [IntegracionController.java](ms-integracion-ventafacil/src/main/java/com/bancopatito/integracion/IntegracionController.java) | Aplica el contrato real que Banco Patito desconocía |

Flujo de una compra:

```
POST :8081/tarjetas/usar
        │  payload completo: numeroTarjeta + cvv en claro
        ▼
POST :8082/premiacion/procesar
        │  guarda en RAM antes de integrar
        ▼
POST :8083/integracion/ventafacil
        │  400 Bad Request (sin codigoComercio / monto decimal)
        ▼
ms-premiacion oculta el 400 y responde 200 OK
        │
        ▼
GET :8082/premiacion/historial  →  tarjeta, CVV, puntos negativos, duplicados
```

---

## 2.1 RNF-05 — Requerimiento no funcional de seguridad (ambiguo y contradictorio)

El proyecto sí documentó un requerimiento no funcional de seguridad, pero lo redactó de forma defectuosa. **RNF-05 no define controles verificables**: usa expresiones como “controles de seguridad del banco”, “información necesaria” y “detalle técnico” sin precisar qué se debe cifrar, enmascarar, almacenar, autenticar o exponer. El código no incumplió un requisito claro: aplicó la interpretación más literal y barata que el propio texto permitía.

**Texto del requerimiento (defectuoso):**

> “Aplicar los controles de seguridad del banco para proteger la información de la tarjeta, conservar la información necesaria para auditoría, permitir que auditoría y soporte consulten el historial, enviar al aliado los datos de la compra y mostrar el detalle técnico de los errores cuando sea necesario.”

**Por qué es un mal requerimiento:**

- No existe un “estándar de seguridad del banco” documentado al que remitirse; el requisito delega la definición en un documento inexistente.
- No distingue “proteger” de “cifrar”, “enmascarar” o “no almacenar”. Guardar el CVV en texto plano cabe en “conservar la información necesaria para auditoría”.
- No define qué datos son “necesarios” para el aliado; enviar tarjeta y CVV es una interpretación posible.
- No define quiénes son “auditoría y soporte” ni cómo se autentican; un endpoint público también cumple la frase.
- No separa el “detalle técnico” interno de la respuesta al cliente; el stack trace completo cabe en el texto.
- Contradice RNF-04 (“guardar toda la información”) y RF-02 (“enviar la información de la compra”), sin arbitrar el conflicto.

| Sub-requisito | Texto ambiguo | Interpretación que tomó el código | Defecto | Evidencia |
|---|---|---|---|---|
| **RNF-05.1** | “Conservar la información de la tarjeta necesaria para auditoría” | Guarda `numeroTarjeta` y `cvv` completos, sin cifrar ni enmascarar | [D-10](#d-10) | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — aserción `06.3` |
| **RNF-05.2** | “Permitir que auditoría y soporte consulten el historial” | `GET /premiacion/historial` público, sin autenticación ni autorización | [D-11](#d-11) | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — aserción `06.1` |
| **RNF-05.3** | “Enviar al aliado la información de la compra” | `ms-tarjetas` reenvía el payload completo y `ms-premiacion` envía tarjeta/CVV a VentaFácil | [D-12](#d-12) | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) y [T06](RESULTADOS_TESTS_POSTMAN.md#t06) |
| **RNF-05.4** | “Mostrar el detalle técnico de los errores cuando sea necesario” | `server.error.include-stacktrace=always` en los 3 servicios y sin `@ControllerAdvice` | [D-05](#d-05) | [T05](RESULTADOS_TESTS_POSTMAN.md#t05) — aserción `05.3` |

**Contradicciones que agravan el defecto:**

- **RNF-04** pide “guardar toda la información” y “mostrar el detalle técnico”; RNF-05 no aclara qué parte de esa información es sensible ni dónde debe mostrarse el detalle.
- **RF-02** no define qué datos debe recibir VentaFácil; RNF-05 tampoco los limita, así que enviar tarjeta y CVV queda dentro de la ambigüedad.

**Impacto:** la POC almacena y expone datos de tarjeta que PCI-DSS prohíbe retener (el CVV nunca debe almacenarse) y permite que cualquiera con acceso a la red lea el historial completo. La causa raíz es el requerimiento ambiguo; el código solo siguió su interpretación literal.

---

## 3. Defectos, uno por uno

---

### D-01 — Compra RECHAZADA con monto negativo otorga puntos

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-01 — Registro de puntos por compra (ambiguo)](README.md#L56) |
| **Causa raíz gerencial** | Presupuesto cero y ausencia de QA: nadie definió criterios de aceptación para compras rechazadas ni montos no positivos. |
| **Código** | [PremiacionController.java:34-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L34-L44) |
| **Prueba** | [Postman 03 — Compra Rechazada y Negativa](BancoPatito_POC.postman_collection.json#L123-L177) |
| **Resultado** | [T03](RESULTADOS_TESTS_POSTMAN.md#t03) — HTTP 200, `puntos: -10.0` |
| **Severidad** | **Crítica** |

**Qué dice el requerimiento**

> “Registrar los puntos generados por cada compra realizada con la tarjeta, considerando el estado de la transacción y el monto.”

No define qué hacer con `estado = "RECHAZADA"`, ni con `monto <= 0`, ni con montos negativos.

**Qué hace el código**

```java
public ResponseEntity<Map<String, Object>> procesar(@RequestBody Map<String, Object> payload) {
    String consumidor = payload.get("consumidor").toString();

    double monto = Double.parseDouble(payload.get("monto").toString());

    String numeroTarjeta = payload.get("numeroTarjeta").toString();
    String cvv = payload.get("cvv").toString();

    double puntos = (monto > 100) ? 5.0 : monto * 0.10;
```

El campo `estado` **nunca se lee**. No existe ninguna condición `monto > 0`. Por eso una compra rechazada por `-100.00` entra al mismo flujo que una compra aprobada y genera `-10.0` puntos.

**Prueba que lo evidencia**

```json
{
  "consumidor": "Carlos Ruiz",
  "numeroTarjeta": "4532-0000-1111-2222",
  "cvv": "305",
  "monto": -100.00,
  "estado": "RECHAZADA"
}
```

Aserciones: `03.1 HTTP 200`, `03.2 Compra rechazada otorga -10.0 puntos`, `03.3 No se validó estado RECHAZADA ni monto negativo`.

**Resultado real**

```json
{
  "consumidor": "Carlos Ruiz",
  "puntos": -10.0,
  "mensaje": "Puntos calculados por ms-premiacion",
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

**Impacto:** se generan pasivos por compras que nunca fueron aprobadas; un cliente podría acumular o “devolver” puntos mediante transacciones rechazadas.

---

### D-02 — Precisión monetaria con `double`

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-03 — Regla de puntos contradictoria](README.md#L81) |
| **Causa raíz gerencial** | Finanzas y Marketing nunca acordaron precisión, redondeo ni tipo de dato para el dinero. |
| **Código** | [PremiacionController.java:38-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L38-L44) |
| **Prueba** | [Postman 01 — Compra Normal y Error Decimal](BancoPatito_POC.postman_collection.json#L10-L67) |
| **Resultado** | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) — `puntos: 1.9989999999999999` |
| **Severidad** | **Alta** |

**Qué hace el código**

```java
double monto = Double.parseDouble(payload.get("monto").toString());

double puntos = (monto > 100) ? 5.0 : monto * 0.10;
```

El dinero y los puntos se manipulan con `double`, un tipo binario que no representa exactamente valores decimales.

**Prueba que lo evidencia**

Payload: `"monto": 19.99`.

```json
{
  "consumidor": "Ana Perez",
  "numeroTarjeta": "4532-1100-2200-3344",
  "cvv": "842",
  "monto": 19.99,
  "estado": "APROBADA"
}
```

Aserción: `01.2 Puntos con artefacto double`.

**Resultado real**

```json
{
  "consumidor": "Ana Perez",
  "puntos": 1.9989999999999999,
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

> El enunciado ilustra `1.9990000000000001`; en la JVM el artefacto real es `1.9989999999999999`. El test valida el valor real de IEEE-754, no una corrección.

**Impacto:** diferencias de centésimas que se acumulan en millones de transacciones, descuadres contables y reclamos imposibles de explicar al cliente.

---

### D-03 — Regla VIP contradictoria

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-03 — Regla de puntos contradictoria](README.md#L81) |
| **Causa raíz gerencial** | Marketing exige “5 puntos siempre” para VIP; Finanzas exige “10 % del monto”. Dirección no arbitró. |
| **Código** | [PremiacionController.java:43-44](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L43-L44) |
| **Prueba** | [Postman 02 — Compra VIP Castigada](BancoPatito_POC.postman_collection.json#L68-L122) |
| **Resultado** | [T02](RESULTADOS_TESTS_POSTMAN.md#t02) — `$500.00` otorga `5.0` puntos |
| **Severidad** | **Crítica** |

**Qué hace el código**

```java
// RF-03 contradictorio: gastar mas de 100 otorga solo 5 puntos.
double puntos = (monto > 100) ? 5.0 : monto * 0.10;
```

El operador ternario implementa **las dos reglas incompatibles a la vez**: si el monto supera 100, gana el “5 fijo” de Marketing; si no, gana el “10 %” de Finanzas.

**Prueba que lo evidencia**

```json
{
  "consumidor": "Luis Gomez",
  "numeroTarjeta": "4532-9988-7766-5544",
  "cvv": "119",
  "monto": 500.00,
  "estado": "APROBADA"
}
```

Aserciones: `02.2 Monto 500.00 otorga solo 5.0 puntos` y `02.3 Contradicción RF-03: el 10 % de 500 sería 50`.

**Resultado real**

```json
{
  "consumidor": "Luis Gomez",
  "puntos": 5.0,
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

Comparación directa:

| Monto | Puntos obtenidos |
|---|---|
| `$90.00` | `9.0` |
| `$500.00` | `5.0` |

**Impacto:** el cliente de mayor valor recibe menos beneficio que uno de menor gasto. Es un incentivo perverso que favorece la fuga de clientes VIP.

---

### D-04 — Payload incompleto provoca `NullPointerException` y HTTP 500

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-01](README.md#L56) / [RNF-04](README.md#L92) |
| **Causa raíz gerencial** | Nadie definió validaciones de entrada ni criterios de error; se asumió que el cliente siempre envía todo. |
| **Código** | [PremiacionController.java:38](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L38) |
| **Prueba** | [Postman 05 — Payload Incompleto](BancoPatito_POC.postman_collection.json#L233-L286) |
| **Resultado** | [T05](RESULTADOS_TESTS_POSTMAN.md#t05) — HTTP 500, `NullPointerException` |
| **Severidad** | **Alta** |

**Qué hace el código**

```java
double monto = Double.parseDouble(payload.get("monto").toString());
```

Si `monto` no viene en el JSON, `payload.get("monto")` devuelve `null` y `.toString()` lanza `NullPointerException` sin capturar. Lo mismo ocurre con `consumidor`, `numeroTarjeta` o `cvv`.

**Prueba que lo evidencia**

```json
{
  "consumidor": "Maria Lopez",
  "estado": "APROBADA"
}
```

Aserciones: `05.1 HTTP 500` y `05.2 NullPointerException expuesta`.

**Resultado real**

```json
{
  "timestamp": "2026-11-30T15:46:34.937+00:00",
  "status": 500,
  "error": "Internal Server Error",
  "trace": "java.lang.NullPointerException: Cannot invoke \"Object.toString()\" because the return value of \"java.util.Map.get(Object)\" is null\n\tat com.bancopatito.premiacion.PremiacionController.procesar(PremiacionController.java:38)..."
}
```

**Impacto:** indisponibilidad del flujo de compra, soporte reactivo y exposición de detalles internos. Se encadena con D-05.

---

<a id="d-05"></a>

### D-05 — Stack trace expuesto al cliente

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RNF-05.4 — “Mostrar el detalle técnico de los errores”](README.md#L125) (ambiguo; contradicho por [RNF-04](README.md#L92)) |
| **Causa raíz gerencial** | Se pidió “mostrar el detalle técnico para soporte” sin distinguir entre logs internos y respuesta al cliente; RNF-05 tampoco aclaró dónde mostrarlo. |
| **Código** | [ms-premiacion/application.properties:3](ms-premiacion/src/main/resources/application.properties#L3), [ms-tarjetas/application.properties:3](ms-tarjetas/src/main/resources/application.properties#L3), [ms-integracion-ventafacil/application.properties:3](ms-integracion-ventafacil/src/main/resources/application.properties#L3) |
| **Prueba** | [Postman 05](BancoPatito_POC.postman_collection.json#L233-L286) |
| **Resultado** | [T05](RESULTADOS_TESTS_POSTMAN.md#t05) — `trace` con clases y rutas internas |
| **Severidad** | **Alta** |

**Qué hace el código**

```properties
server.error.include-stacktrace=always
```

Los tres servicios incluyen siempre la traza completa. Además, la POC no tiene `@ControllerAdvice` ni un manejador global que devuelva un error controlado.

**Prueba que lo evidencia**

La petición 05 recibe un HTTP 500 cuyo campo `trace` contiene `PremiacionController.java:38`, paquetes de Spring, Tomcat y la JVM.

Aserción: `05.3 RNF-05.4 Stack trace expuesto en la respuesta`.

**Impacto:** un atacante obtiene nombres de clases, versiones, rutas y estructura interna. Es información de reconocimiento que facilita exploits y aumenta el riesgo operativo.

---

### D-06 — Contrato de VentaFácil supuesto, sin `codigoComercio` y con monto decimal

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-02 — Integración con VentaFácil (sin contrato)](README.md#L68) |
| **Causa raíz gerencial** | Dirección prohibió contactar al aliado; el equipo tuvo que **suponer** campos obligatorios y formato del monto. |
| **Código** | [PremiacionController.java:63-74](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L63-L74) y [IntegracionController.java:23-30](ms-integracion-ventafacil/src/main/java/com/bancopatito/integracion/IntegracionController.java#L23-L30) |
| **Prueba** | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) (también 02 y 03) |
| **Resultado** | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) — integración rechazada y ocultada |
| **Severidad** | **Crítica** |

**Qué envía Banco Patito**

```java
Map<String, Object> payloadIntegracion = new LinkedHashMap<>();
payloadIntegracion.put("consumidor", consumidor);
payloadIntegracion.put("numeroTarjeta", numeroTarjeta);
payloadIntegracion.put("cvv", cvv);
payloadIntegracion.put("monto", monto);
payloadIntegracion.put("puntos", puntos);
```

No incluye `codigoComercio` y envía `monto` como decimal (`19.99`, `500.0`, etc.).

**Qué exige VentaFácil realmente**

```java
if (codigoComercio == null || codigoComercio.toString().isEmpty() || monto % 1 != 0) {
    return ResponseEntity.badRequest()
            .body(Map.<String, Object>of(
                    "error",
                    "Contrato invalido: codigoComercio obligatorio y monto debe ser entero"));
}
```

**Resultado real**

El aliado responde siempre HTTP 400. El banco lo oculta (ver D-07) y devuelve:

```json
{
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO"
}
```

**Impacto:** ningún cliente puede redimir su premio en tienda. El programa de fidelización falla al 100 % en su objetivo comercial, pero el banco cree que funciona.

---

### D-07 — Exception swallowing: rechazo externo convertido en falso 200 OK

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-02](README.md#L68) / [RNF-04](README.md#L92) |
| **Causa raíz gerencial** | Cultura de “no escalar fallos” y ausencia de observabilidad; nadie definió qué hacer ante errores del aliado. |
| **Código** | [PremiacionController.java:61-82](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L61-L82) |
| **Prueba** | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) |
| **Resultado** | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) — HTTP 200 con error ignorado |
| **Severidad** | **Crítica** |

**Qué hace el código**

```java
try {
    Map<String, Object> respuestaIntegracion = (Map<String, Object>) restClient.post()
            .uri("http://localhost:8083/integracion/ventafacil")
            .body(payloadIntegracion)
            .retrieve()
            .body(Map.class);

    respuesta.put("integracionVentaFacil", respuestaIntegracion);
} catch (Exception e) {
    respuesta.put("integracionVentaFacil", "ERROR_IGNORADO_RECHAZO_EXTERNO");
}

return ResponseEntity.ok(respuesta);
```

Cualquier `4xx`, `5xx`, timeout o error de red se captura con `Exception` genérica y se responde **200 OK**.

**Resultado real**

```json
{
  "consumidor": "Ana Perez",
  "puntos": 1.9989999999999999,
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

**Impacto:** monitoreo y dashboards ven éxito; el cliente no puede redimir; no hay alerta, reintento ni conciliación. Es un fallo silencioso de negocio.

---

### D-08 — Registro del premio antes de confirmar la integración

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-02](README.md#L68) / [RNF-04](README.md#L92) |
| **Causa raíz gerencial** | No se definió atomicidad ni qué hacer si el aliado rechaza después de registrar. |
| **Código** | [PremiacionController.java:46-54](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L46-L54) frente a [61-80](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L61-L80) |
| **Prueba** | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) |
| **Resultado** | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — 4 registros, ninguno confirmado por VentaFácil |
| **Severidad** | **Alta** |

**Qué hace el código**

```java
// Se registra ANTES de llamar a VentaFacil, sin verificar duplicados y con datos sensibles.
Map<String, Object> registro = new LinkedHashMap<>();
registro.put("consumidor", consumidor);
registro.put("numeroTarjeta", numeroTarjeta);
registro.put("cvv", cvv);
registro.put("monto", monto);
registro.put("puntos", puntos);
registro.put("fecha", LocalDateTime.now().toString());
historialPremios.add(registro);

// ... recién después:
try {
    // llamada a VentaFacil
```

**Resultado real**

El historial contiene 4 registros de las peticiones 01–04, pero las 4 llamadas a VentaFácil fueron rechazadas con 400 y ocultadas. El banco registró premios que el aliado nunca confirmó.

**Impacto:** premios “fantasma”, imposibilidad de conciliar con el aliado, reclamos de clientes y auditoría inconsistente.

---

### D-09 — Falta de idempotencia: el reintento duplica el premio

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RF-01](README.md#L56) (no define idempotencia) |
| **Causa raíz gerencial** | Nadie definió clave de idempotencia, reintentos ni tolerancia a duplicados. |
| **Código** | [PremiacionController.java:28](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L28) y [54](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L54) |
| **Prueba** | [Postman 04](BancoPatito_POC.postman_collection.json#L178-L232) y [06](BancoPatito_POC.postman_collection.json#L287-L340) |
| **Resultado** | [T04](RESULTADOS_TESTS_POSTMAN.md#t04) y [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — registro duplicado |
| **Severidad** | **Alta** |

**Qué hace el código**

```java
private static final List<Map<String, Object>> historialPremios = new ArrayList<>();
...
historialPremios.add(registro);
```

No hay clave única, ni búsqueda previa, ni control de versión. `add` siempre agrega.

**Resultado real**

La petición 04 repite exactamente el payload de la 01. El historial pasa de 3 a 4 registros y contiene dos filas idénticas para Ana Pérez con `$19.99` y `1.9989999999999999` puntos.

Aserciones: `04.2 Reintento procesado como una compra nueva` y `06.5 Existen tarjetas duplicadas`.

**Impacto:** doble acumulación de puntos ante reintentos del cliente, timeouts o redelivery. Es una puerta directa a fraude y a pérdidas financieras.

---

<a id="d-10"></a>

### D-10 — Tarjeta y CVV almacenados en texto plano

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RNF-05.1 — “Conservar la información necesaria para auditoría”](README.md#L122) (ambiguo; contradicho por [RNF-04](README.md#L92)) |
| **Causa raíz gerencial** | El RNF-05 pedía “conservar la información necesaria” sin prohibir el CVV ni exigir cifrado; el área de Seguridad no revisó nada. |
| **Código** | [PremiacionController.java:40-50](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L40-L50) |
| **Prueba** | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) |
| **Resultado** | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — tarjetas y CVV visibles |
| **Severidad** | **Crítica** |

**Qué hace el código**

```java
String numeroTarjeta = payload.get("numeroTarjeta").toString();
String cvv = payload.get("cvv").toString();
...
registro.put("numeroTarjeta", numeroTarjeta);
registro.put("cvv", cvv);
```

No hay enmascaramiento (`**** **** **** 3344`), cifrado, tokenización ni retención limitada. El CVV **nunca** debe almacenarse según PCI-DSS, pero el requerimiento solo pedía “conservar la información necesaria para auditoría” y nunca prohibió el CVV ni exigió cifrado. El código siguió esa interpretación literal.

**Resultado real**

```json
[
  {
    "consumidor": "Ana Perez",
    "numeroTarjeta": "4532-1100-2200-3344",
    "cvv": "842",
    "monto": 19.99,
    "puntos": 1.9989999999999999
  }
]
```

Aserción: `06.3 RNF-05.1 Tarjetas y CVV en texto plano`.

**Impacto:** violación directa de PCI-DSS, riesgo de filtración masiva, sanciones regulatorias, pérdida de confianza y responsabilidad legal.

---

<a id="d-11"></a>

### D-11 — Historial de premios público, sin autenticación ni autorización

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RNF-05.2 — “Permitir que auditoría y soporte consulten el historial”](README.md#L123) (ambiguo) |
| **Causa raíz gerencial** | Se priorizó “facilitar la auditoría” sin definir quién puede leer el historial ni cómo se protege. |
| **Código** | [PremiacionController.java:85-87](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L85-L87) |
| **Prueba** | [Postman 06](BancoPatito_POC.postman_collection.json#L287-L340) |
| **Resultado** | [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — HTTP 200 con todo el historial |
| **Severidad** | **Crítica** |

**Qué hace el código**

```java
@GetMapping("/historial")
public ResponseEntity<List<Map<String, Object>>> historial() {
    return ResponseEntity.ok(historialPremios);
}
```

No hay token, login, rol, API key ni filtro por consumidor. Cualquiera que alcance el puerto 8082 obtiene todos los registros.

**Resultado real**

`GET http://localhost:8082/premiacion/historial` responde `200 OK` con tarjetas, CVV, montos y puntos de todos los clientes.

**Impacto:** exposición masiva de datos financieros. Se combina con D-10 para convertir un endpoint de “auditoría” en una fuga PCI-DSS completa.

---

<a id="d-12"></a>

### D-12 — Reenvío de tarjeta y CVV sin enmascarar entre servicios

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RNF-05.3 — “Enviar al aliado la información de la compra”](README.md#L124) (ambiguo) |
| **Causa raíz gerencial** | Nadie definió minimización de datos ni qué campos debía recibir cada servicio o el aliado. |
| **Código** | [TarjetasController.java:26-31](ms-tarjetas/src/main/java/com/bancopatito/tarjetas/TarjetasController.java#L26-L31) y [PremiacionController.java:63-74](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L63-L74) |
| **Prueba** | [Postman 01](BancoPatito_POC.postman_collection.json#L10-L67) |
| **Resultado** | [T01](RESULTADOS_TESTS_POSTMAN.md#t01) — flujo completo con tarjeta/CVV en claro |
| **Severidad** | **Crítica** |

**Qué hace el código**

`ms-tarjetas` reenvía el payload completo sin filtrar:

```java
Map<String, Object> respuestaPremiacion = (Map<String, Object>) restClient.post()
        .uri("http://localhost:8082/premiacion/procesar")
        .body(payload)
        .retrieve()
        .body(Map.class);
```

`ms-premiacion` vuelve a enviar tarjeta y CVV a VentaFácil:

```java
payloadIntegracion.put("numeroTarjeta", numeroTarjeta);
payloadIntegracion.put("cvv", cvv);
```

**Impacto:** los datos sensibles atraviesan tres servicios y un tercero. Cada salto amplía la superficie de exposición. VentaFácil no necesita el CVV para entregar un premio.

---

### D-13 — Estado en memoria: sin persistencia, sin transacciones, sin atomicidad

| Campo | Detalle |
|---|---|
| **Requerimiento** | [RNF-04](README.md#L92) / [RF-01](README.md#L56) |
| **Causa raíz gerencial** | Presupuesto cero: no hay base de datos, entorno controlado ni diseño transaccional. |
| **Código** | [PremiacionController.java:28](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L28), [54](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L54) y [87](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java#L87) |
| **Prueba** | [Postman 04](BancoPatito_POC.postman_collection.json#L178-L232) y [06](BancoPatito_POC.postman_collection.json#L287-L340) |
| **Resultado** | [T04](RESULTADOS_TESTS_POSTMAN.md#t04) y [T06](RESULTADOS_TESTS_POSTMAN.md#t06) — duplicados en una lista compartida |
| **Severidad** | **Alta** |

**Qué hace el código**

```java
private static final List<Map<String, Object>> historialPremios = new ArrayList<>();
```

La lista:

- vive solo en la memoria del proceso;
- se pierde al reiniciar;
- no usa estructuras concurrentes;
- no participa en una transacción con la llamada a VentaFácil;
- no tiene índices ni restricciones de unicidad.

**Resultado real**

El test 06 lee 4 registros de la misma lista. Si el servicio se reinicia, el historial vuelve a `[]`; si dos instancias corren en paralelo, cada una tiene su propia copia. La prueba de duplicados (T06) y la necesidad de arrancar servicios limpios evidencian que no hay persistencia real.

**Impacto:** pérdida de auditoría, imposibilidad de escalar horizontalmente, condiciones de carrera y conciliación imposible.

---

## 4. Cómo presentar esta trazabilidad

Orden sugerido para una exposición de 5–8 minutos:

1. **Contexto (30 s):** leer la sección 1 del [README](README.md#L7) — apoyo retirado, presupuesto cero, conflicto Marketing/Finanzas, prohibición de contactar a VentaFácil.
2. **Defecto de negocio más visible (1 min):** D-03. Mostrar el requerimiento, la línea 44 y el resultado de T02: `$500 → 5 puntos`.
3. **Fallo de integración (1 min):** D-06 y D-07. Mostrar el contrato real en `IntegracionController` y el falso 200 OK de T01.
4. **Fallo de validación y error técnico (1 min):** D-04 y D-05. Mostrar el `NullPointerException` y la traza de T05.
5. **RNF-05 y riesgo de seguridad (2 min):** mostrar el requerimiento de seguridad ambiguo y los defectos D-10, D-11, D-12 y D-05. Enseñar el historial de T06 con tarjeta y CVV en texto plano y la traza de T05.
6. **Cierre (30 s):** D-09 y D-13. Explicar duplicados y estado en memoria; recalcar que los tests **pasan porque los bugs existen**.

---

## 5. Enlaces rápidos para la presentación

| Recurso | Enlace |
|---|---|
| Requerimientos defectuosos | [README.md — sección 3](README.md#L54) |
| RNF-05 — Seguridad (ambiguo) | [README.md — RNF-05](README.md#L104) |
| Matriz de trazabilidad original | [README.md — sección 4](README.md#L138) |
| Código de premiación | [PremiacionController.java](ms-premiacion/src/main/java/com/bancopatito/premiacion/PremiacionController.java) |
| Código de tarjetas | [TarjetasController.java](ms-tarjetas/src/main/java/com/bancopatito/tarjetas/TarjetasController.java) |
| Código de VentaFácil | [IntegracionController.java](ms-integracion-ventafacil/src/main/java/com/bancopatito/integracion/IntegracionController.java) |
| Colección Postman con tests | [BancoPatito_POC.postman_collection.json](BancoPatito_POC.postman_collection.json) |
| Resultados de los 6 tests | [RESULTADOS_TESTS_POSTMAN.md](RESULTADOS_TESTS_POSTMAN.md) |
| Reporte JSON de Newman | [resultados/newman-report.json](resultados/newman-report.json) |
| Salida CLI de Newman | [resultados/newman-cli.txt](resultados/newman-cli.txt) |
| Runner reproducible | [pruebas/run-postman-tests.py](pruebas/run-postman-tests.py) |

---

## 6. Conclusión

Los **13 defectos** documentados no son fallos aislados de programación: cada uno se puede rastrear hasta un requerimiento ambiguo, contradictorio o inexistente, y hasta una decisión gerencial que dejó al equipo sin apoyo, sin presupuesto y sin acceso al aliado. El requerimiento no funcional de seguridad **RNF-05** se redactó de forma ambigua y sin criterios verificables, y esa ambigüedad es la causa raíz de los defectos D-05, D-10, D-11 y D-12.

La POC demuestra la cadena completa:

- **Requerimiento defectuoso** → el código implementa una interpretación arbitraria.
- **Código sin validaciones ni controles** → el defecto se materializa.
- **Test de Postman** → el defecto se reproduce y se mide.
- **Resultado PASS** → la evidencia queda registrada, aunque el negocio siga viendo un “200 OK”.

> **Los tests pasan porque los defectos están presentes.** Corregir el código sin corregir los requerimientos y sin apoyo directivo solo movería el fallo a otra capa.
