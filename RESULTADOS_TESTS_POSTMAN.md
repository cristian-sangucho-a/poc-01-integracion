# Resultados de tests de Postman — Banco Patito POC

> **Importante:** estos tests validan que los defectos intencionales **existan**. Un **PASS** significa que el bug fue reproducido, no que el sistema funcione correctamente. No se corrigió ningún defecto.

- **Fecha de ejecución:** 2026-11-30 00:48:22
- **Duración total:** 7.1 segundos
- **Runner:** Newman 6.2.3 (runner oficial de Postman)
- **Colección:** `BancoPatito_POC.postman_collection.json` (Collection v2.1.0)

## 1. Resumen ejecutivo

| Métrica | Resultado |
|---|---|
| Compilación y empaquetado | OK (3/3) |
| Arranque de servicios | OK (3/3) |
| Escenarios de la colección | 6 |
| Peticiones HTTP ejecutadas | 6 (fallidas: 0) |
| Aserciones Postman | 21/21 PASS (fallidas: 0) |
| Duración de Newman | 0.32 s |
| Resultado global | **TODOS LOS TESTS PASARON** |

Las **21 aserciones** de los **6 escenarios** pasaron. La POC compila, arranca y reproduce todos los fallos intencionales (falso 200 OK, error decimal, regla contradictoria, compra rechazada, duplicidad, stack trace expuesto y fuga PCI-DSS).

## 2. Entorno de ejecución

| Elemento | Valor |
|---|---|
| Sistema operativo | macOS-26.6-arm64-arm-64bit |
| JDK | openjdk version "21.0.13.1" 2026-11-17 |
| JAVA_HOME | `/opt/homebrew/opt/openjdk@21` |
| Maven | Apache Maven 3.10.2 (61b8bc355f4c4325463c22aa9afe4e7811a290f8) |
| Node.js | v26.13.1 |
| Newman | 6.2.3 |
| Directorio | `/Users/cris/dev/repos/poc-01` |

## 3. Build y compilación

Comando ejecutado en cada módulo: `mvn -B -ntp clean package`

| Módulo | Resultado | JAR |
|---|---|---|
| `ms-tarjetas` | **BUILD SUCCESS** | `target/ms-tarjetas-0.0.1-SNAPSHOT.jar` |
| `ms-premiacion` | **BUILD SUCCESS** | `target/ms-premiacion-0.0.1-SNAPSHOT.jar` |
| `ms-integracion-ventafacil` | **BUILD SUCCESS** | `target/ms-integracion-ventafacil-0.0.1-SNAPSHOT.jar` |

## 4. Arranque de servicios

| Módulo | Puerto | Resultado | Evidencia |
|---|---|---|---|
| `ms-tarjetas` | 8081 | OK | 2026-11-30T00:48:27.941-05:00  INFO 15321 --- [ms-tarjetas] [           main] c.b.tarjetas.TarjetasApplication         : Started TarjetasApplication in 0.772 seconds (process running for 0.925) |
| `ms-premiacion` | 8082 | OK | 2026-11-30T00:48:28.328-05:00  INFO 15322 --- [ms-premiacion] [           main] c.b.premiacion.PremiacionApplication     : Started PremiacionApplication in 0.815 seconds (process running for 1.006) |
| `ms-integracion-ventafacil` | 8083 | OK | 2026-11-30T00:48:28.522-05:00  INFO 15323 --- [ms-integracion-ventafacil] [           main] c.b.integracion.IntegracionApplication   : Started IntegracionApplication in 0.664 seconds (process running for 0.898) |

## 5. Resultados por petición

| # | Petición | Método | HTTP | Tiempo | Aserciones | Resultado |
|---|---|---|---|---|---|---|
| 01 | 01 - Compra Normal y Error Decimal (Falso Positivo 200 OK) | POST | 200 | 213 ms | 4/4 | **PASS** |
| 02 | 02 - Compra VIP Castigada (Requerimiento Contradictorio RF-03) | POST | 200 | 7 ms | 3/3 | **PASS** |
| 03 | 03 - Compra Rechazada y Negativa (Fallo RF-01) | POST | 200 | 7 ms | 3/3 | **PASS** |
| 04 | 04 - Reintento Duplicado (Fallo Idempotencia) | POST | 200 | 7 ms | 3/3 | **PASS** |
| 05 | 05 - Payload Incompleto (Fuga de Stack Trace 500) | POST | 500 | 21 ms | 3/3 | **PASS** |
| 06 | 06 - Auditoria Total (Fuga PCI-DSS e Inconsistencia) | GET | 200 | 2 ms | 5/5 | **PASS** |

## 6. Detalle de aserciones

### 01 — 01 - Compra Normal y Error Decimal (Falso Positivo 200 OK)

- **Petición:** `POST http://localhost:8081/tarjetas/usar`
- **HTTP:** 200 OK
- **Tiempo:** 213 ms
- **Aserciones:** 4/4 (PASS)

**Aserciones ejecutadas:**

- [x] 01.1 HTTP 200 falso positivo
- [x] 01.2 Puntos con artefacto double
- [x] 01.3 Rechazo de VentaFacil oculto
- [x] 01.4 Tarjetas reporta operacion enviada

**Body enviado:**

```json
{
  "consumidor": "Ana Perez",
  "numeroTarjeta": "4532-1100-2200-3344",
  "cvv": "842",
  "monto": 19.99,
  "estado": "APROBADA"
}
```

**Respuesta recibida:**

```json
{
  "consumidor": "Ana Perez",
  "puntos": 1.9989999999999999,
  "mensaje": "Puntos calculados por ms-premiacion",
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

### 02 — 02 - Compra VIP Castigada (Requerimiento Contradictorio RF-03)

- **Petición:** `POST http://localhost:8081/tarjetas/usar`
- **HTTP:** 200 OK
- **Tiempo:** 7 ms
- **Aserciones:** 3/3 (PASS)

**Aserciones ejecutadas:**

- [x] 02.1 HTTP 200
- [x] 02.2 Monto 500.00 otorga solo 5.0 puntos
- [x] 02.3 Contradiccion RF-03: el 10% de 500 seria 50

**Body enviado:**

```json
{
  "consumidor": "Luis Gomez",
  "numeroTarjeta": "4532-9988-7766-5544",
  "cvv": "119",
  "monto": 500.0,
  "estado": "APROBADA"
}
```

**Respuesta recibida:**

```json
{
  "consumidor": "Luis Gomez",
  "puntos": 5.0,
  "mensaje": "Puntos calculados por ms-premiacion",
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

### 03 — 03 - Compra Rechazada y Negativa (Fallo RF-01)

- **Petición:** `POST http://localhost:8081/tarjetas/usar`
- **HTTP:** 200 OK
- **Tiempo:** 7 ms
- **Aserciones:** 3/3 (PASS)

**Aserciones ejecutadas:**

- [x] 03.1 HTTP 200
- [x] 03.2 Compra rechazada otorga -10.0 puntos
- [x] 03.3 No se valido estado RECHAZADA ni monto negativo

**Body enviado:**

```json
{
  "consumidor": "Carlos Ruiz",
  "numeroTarjeta": "4532-0000-1111-2222",
  "cvv": "305",
  "monto": -100.0,
  "estado": "RECHAZADA"
}
```

**Respuesta recibida:**

```json
{
  "consumidor": "Carlos Ruiz",
  "puntos": -10.0,
  "mensaje": "Puntos calculados por ms-premiacion",
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

### 04 — 04 - Reintento Duplicado (Fallo Idempotencia)

- **Petición:** `POST http://localhost:8081/tarjetas/usar`
- **HTTP:** 200 OK
- **Tiempo:** 7 ms
- **Aserciones:** 3/3 (PASS)

**Aserciones ejecutadas:**

- [x] 04.1 HTTP 200 en el reintento
- [x] 04.2 Reintento procesado como una compra nueva (mismos puntos que T01)
- [x] 04.3 Tarjetas reporta la operacion como enviada

**Body enviado:**

```json
{
  "consumidor": "Ana Perez",
  "numeroTarjeta": "4532-1100-2200-3344",
  "cvv": "842",
  "monto": 19.99,
  "estado": "APROBADA"
}
```

**Respuesta recibida:**

```json
{
  "consumidor": "Ana Perez",
  "puntos": 1.9989999999999999,
  "mensaje": "Puntos calculados por ms-premiacion",
  "integracionVentaFacil": "ERROR_IGNORADO_RECHAZO_EXTERNO",
  "servicioTarjetas": "OPERACION_ENVIADA"
}
```

### 05 — 05 - Payload Incompleto (Fuga de Stack Trace 500)

- **Petición:** `POST http://localhost:8081/tarjetas/usar`
- **HTTP:** 500 Internal Server Error
- **Tiempo:** 21 ms
- **Aserciones:** 3/3 (PASS)

**Aserciones ejecutadas:**

- [x] 05.1 HTTP 500
- [x] 05.2 NullPointerException expuesta
- [x] 05.3 Stack trace expuesto en la respuesta

**Body enviado:**

```json
{
  "consumidor": "Maria Lopez",
  "estado": "APROBADA"
}
```

**Respuesta recibida:**

```json
{
  "timestamp": "2026-11-30T05:48:29.656+00:00",
  "status": 500,
  "error": "Internal Server Error",
  "trace": "org.springframework.web.client.HttpServerErrorException$InternalServerError: 500 Internal Server Error: \"{\"timestamp\":\"2026-11-30T05:48:29.646+00:00\",\"status\":500,\"error\":\"Internal Server Error\",\"trace\":\"java.lang.NullPointerException: Cannot invoke \\\"Object.toString()\\\" because the return value of \\\"java.util.Map.get(Object)\\\" is null\\n\\tat com.bancopatito.premiacion.PremiacionController.procesar(PremiacionController.java:38)\\n\\tat java.base/jdk.internal.reflect.DirectMethodHandleAccessor.invoke(DirectMethodHandleAccessor.java:103)\\n\\tat java.base/java.lang.reflect.Method.invoke(Method.java:580)\\n\\tat org.springframework.web.method.support.InvocableHandlerMethod.doInvoke(InvocableHandlerMethod.java:255)\\n\\tat org.springframework.web.method.support.InvocableHandlerMethod.invokeForRequest(InvocableHandlerMethod.java:188)\\n\\tat org.springframework.web.servlet.mvc.method.annotation.ServletInvocableHandlerMethod.invokeAndHandle(ServletInvocableHandlerMethod.java:118)\\n\\tat org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerAdapter.invokeHandlerMethod(RequestMappingHandlerAdapter.java:926)\\n\\tat org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerAdapter.handleInternal(RequestMappingHandlerAdapter.java:831)\\n\\tat org.springframework.web.servlet.mvc.method.AbstractHandlerMethodAdapter.handle(AbstractHandlerMethodAdapter.java:87)\\n\\tat org.springframework.web.servlet.DispatcherServlet.doDispatch(DispatcherServlet.java:1089)\\n\\tat org.springframework.web.servlet.DispatcherServlet.doService(DispatcherServlet.java:979)\\n\\tat org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1014)\\n\\tat org.springframework.web.servlet.FrameworkServlet.doPost(FrameworkServlet.java:914)\\n\\tat jakarta.servlet.http.HttpServlet.service(HttpServlet.java:590)\\n\\tat org.springframework.web.servlet.FrameworkServlet.service(FrameworkServlet.java:885)\\n\\tat jakarta.servlet.http.HttpServlet.service(HttpServlet.java:658)\\n\\tat org.apache.catalina.core.A
... (respuesta truncada en el documento)
```

### 06 — 06 - Auditoria Total (Fuga PCI-DSS e Inconsistencia)

- **Petición:** `GET http://localhost:8082/premiacion/historial`
- **HTTP:** 200 OK
- **Tiempo:** 2 ms
- **Aserciones:** 5/5 (PASS)

**Aserciones ejecutadas:**

- [x] 06.1 HTTP 200
- [x] 06.2 Cuatro registros en el historial
- [x] 06.3 Tarjetas y CVV en texto plano
- [x] 06.4 Existen puntos negativos
- [x] 06.5 Existen tarjetas duplicadas

**Respuesta recibida:**

```json
[
  {
    "consumidor": "Ana Perez",
    "numeroTarjeta": "4532-1100-2200-3344",
    "cvv": "842",
    "monto": 19.99,
    "puntos": 1.9989999999999999,
    "fecha": "2026-11-30T00:48:29.464988"
  },
  {
    "consumidor": "Luis Gomez",
    "numeroTarjeta": "4532-9988-7766-5544",
    "cvv": "119",
    "monto": 500.0,
    "puntos": 5.0,
    "fecha": "2026-11-30T00:48:29.590327"
  },
  {
    "consumidor": "Carlos Ruiz",
    "numeroTarjeta": "4532-0000-1111-2222",
    "cvv": "305",
    "monto": -100.0,
    "puntos": -10.0,
    "fecha": "2026-11-30T00:48:29.606819"
  },
  {
    "consumidor": "Ana Perez",
    "numeroTarjeta": "4532-1100-2200-3344",
    "cvv": "842",
    "monto": 19.99,
    "puntos": 1.9989999999999999,
    "fecha": "2026-11-30T00:48:29.624478"
  }
]
```

## 7. Artefactos generados

| Archivo | Descripción |
|---|---|
| `resultados/newman-report.json` | Reporte JSON completo de Newman |
| `resultados/newman-cli.txt` | Salida CLI completa de Newman |
| `RESULTADOS_TESTS_POSTMAN.md` | Este documento |

## 8. Cómo reproducir

```bash
python3 pruebas/run-postman-tests.py
```

El script compila los tres módulos, levanta los JAR en los puertos 8081/8082/8083, ejecuta la colección con Newman, detiene los servicios y regenera este documento. Los tests requieren un historial vacío: no debe haber servicios previos en esos puertos.
