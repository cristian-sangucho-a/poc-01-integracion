package com.bancopatito.premiacion;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * POC Banco Patito - ms-premiacion.
 *
 * Falla intencional: sin validacion de estado/monto, calculo con double,
 * historial en memoria sin idempotencia, datos PCI-DSS expuestos y
 * exception swallowing en la integracion con VentaFacil.
 */
@RestController
@RequestMapping("/premiacion")
public class PremiacionController {

    private static final List<Map<String, Object>> historialPremios = new ArrayList<>();

    private final RestClient restClient = RestClient.create();

    @PostMapping("/procesar")
    @SuppressWarnings("unchecked")
    public ResponseEntity<Map<String, Object>> procesar(@RequestBody Map<String, Object> payload) {
        String consumidor = payload.get("consumidor").toString();

        // Sin validacion: si "monto" no viene, se lanza NullPointerException sin capturar.
        double monto = Double.parseDouble(payload.get("monto").toString());

        String numeroTarjeta = payload.get("numeroTarjeta").toString();
        String cvv = payload.get("cvv").toString();

        // RF-03 contradictorio: gastar mas de 100 otorga solo 5 puntos.
        double puntos = (monto > 100) ? 5.0 : monto * 0.10;

        // Se registra ANTES de llamar a VentaFacil, sin verificar duplicados y con datos sensibles.
        Map<String, Object> registro = new LinkedHashMap<>();
        registro.put("consumidor", consumidor);
        registro.put("numeroTarjeta", numeroTarjeta);
        registro.put("cvv", cvv);
        registro.put("monto", monto);
        registro.put("puntos", puntos);
        registro.put("fecha", LocalDateTime.now().toString());
        historialPremios.add(registro);

        Map<String, Object> respuesta = new LinkedHashMap<>();
        respuesta.put("consumidor", consumidor);
        respuesta.put("puntos", puntos);
        respuesta.put("mensaje", "Puntos calculados por ms-premiacion");

        try {
            // Contrato supuesto: sin codigoComercio y con monto decimal.
            Map<String, Object> payloadIntegracion = new LinkedHashMap<>();
            payloadIntegracion.put("consumidor", consumidor);
            payloadIntegracion.put("numeroTarjeta", numeroTarjeta);
            payloadIntegracion.put("cvv", cvv);
            payloadIntegracion.put("monto", monto);
            payloadIntegracion.put("puntos", puntos);

            Map<String, Object> respuestaIntegracion = (Map<String, Object>) restClient.post()
                    .uri("http://localhost:8083/integracion/ventafacil")
                    .body(payloadIntegracion)
                    .retrieve()
                    .body(Map.class);

            respuesta.put("integracionVentaFacil", respuestaIntegracion);
        } catch (Exception e) {
            // Exception swallowing: cualquier rechazo externo se convierte en un falso 200 OK.
            respuesta.put("integracionVentaFacil", "ERROR_IGNORADO_RECHAZO_EXTERNO");
        }

        return ResponseEntity.ok(respuesta);
    }

    @GetMapping("/historial")
    public ResponseEntity<List<Map<String, Object>>> historial() {
        return ResponseEntity.ok(historialPremios);
    }
}
