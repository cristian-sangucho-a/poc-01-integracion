package com.bancopatito.tarjetas;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;

import java.util.Map;

/**
 * POC Banco Patito - ms-tarjetas.
 *
 * Falla intencional: este servicio no valida ni enmascara datos sensibles.
 * Reenvia el payload completo (numeroTarjeta y cvv en texto plano) a ms-premiacion.
 */
@RestController
@RequestMapping("/tarjetas")
public class TarjetasController {

    private final RestClient restClient = RestClient.create();

    @PostMapping("/usar")
    @SuppressWarnings("unchecked")
    public ResponseEntity<Map<String, Object>> usarTarjeta(@RequestBody Map<String, Object> payload) {
        Map<String, Object> respuestaPremiacion = (Map<String, Object>) restClient.post()
                .uri("http://localhost:8082/premiacion/procesar")
                .body(payload)
                .retrieve()
                .body(Map.class);

        respuestaPremiacion.put("servicioTarjetas", "OPERACION_ENVIADA");

        return ResponseEntity.ok(respuestaPremiacion);
    }
}
