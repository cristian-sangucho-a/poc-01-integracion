package com.bancopatito.integracion;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * POC Banco Patito - ms-integracion-ventafacil.
 *
 * Simula las reglas reales del aliado comercial, desconocidas por Banco Patito:
 * codigoComercio es obligatorio y el monto debe ser entero.
 */
@RestController
@RequestMapping("/integracion")
public class IntegracionController {

    @PostMapping("/ventafacil")
    public ResponseEntity<Map<String, Object>> ventaFacil(@RequestBody Map<String, Object> payload) {
        Object codigoComercio = payload.get("codigoComercio");
        double monto = Double.parseDouble(payload.get("monto").toString());

        if (codigoComercio == null || codigoComercio.toString().isEmpty() || monto % 1 != 0) {
            return ResponseEntity.badRequest()
                    .body(Map.<String, Object>of(
                            "error",
                            "Contrato invalido: codigoComercio obligatorio y monto debe ser entero"));
        }

        return ResponseEntity.ok(Map.<String, Object>of("status", "PREMIO_REDIMIBLE_EN_TIENDA"));
    }
}
