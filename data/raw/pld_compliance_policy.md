# Política Institucional de Prevención de Lavado de Dinero y Financiamiento al Terrorismo (PLD/FT)

**Institución:** FinShield Bank S.A.  
**Versión:** 3.2 — Enero 2026  
**Clasificación:** Uso Interno — Cumplimiento Regulatorio  
**Marco normativo de referencia:** LFPIORPI, Disposiciones CNBV en materia PLD/FT, Recomendaciones GAFI/FATF

---

## 1. Objetivo y Alcance

**Artículo 1.** La presente política establece los lineamientos institucionales de FinShield Bank S.A. para prevenir, detectar y reportar operaciones con recursos de procedencia ilícita y financiamiento al terrorismo, en cumplimiento de la Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (LFPIORPI) y las disposiciones emitidas por la Comisión Nacional Bancaria y de Valores (CNBV).

**Artículo 2.** Aplica a todas las unidades de negocio, canales digitales, corresponsales y proveedores que procesen operaciones en nombre de la institución.

---

## 2. Principios de Conocimiento del Cliente (KYC)

**Artículo 3.** Todo cliente persona física deberá proporcionar identificación oficial vigente (INE/IFE o pasaporte), comprobante de domicilio no mayor a 3 meses, CURP y RFC.

**Artículo 4.** Clientes persona moral deberán presentar acta constitutiva, poder del representante legal, RFC, identificación del representante y declaración de beneficiario controlador con participación igual o superior al 25%.

**Artículo 5.** El perfil transaccional inicial se documentará en el expediente KYC y se revisará cuando las operaciones superen el 150% del perfil declarado en un periodo de 30 días calendario.

**Artículo 6.** Cuentas de alto riesgo (PEP, clientes de países no cooperantes GAFI, industrias sensibles) requieren aprobación del Oficial de Cumplimiento antes de apertura.

---

## 3. Umbrales de Reporte y Alertas Internas

**Artículo 7.** Operaciones en efectivo iguales o superiores a **$500,000 MXN** en una sola operación o en operaciones relacionadas en 24 horas requieren revisión obligatoria del área de Monitoreo Transaccional.

**Artículo 8.** Operaciones iguales o superiores a **$750,000 MXN** en transferencias internacionales SWIFT/SPID deberán escalarse al Oficial de Cumplimiento en un plazo máximo de 4 horas hábiles.

**Artículo 9.** Se considerará posible estructuración (smurfing) cuando se detecten tres o más depósitos en efectivo inferiores al umbral del Artículo 7, realizados por el mismo cliente o beneficiario en un periodo de 24 horas, cuya suma total supere **$300,000 MXN**.

**Artículo 10.** Las operaciones inusuales deberán reportarse internamente mediante el sistema GRC-FinShield dentro de las 24 horas siguientes a su detección. Las operaciones relevantes se reportarán a la Unidad de Inteligencia Financiera (UIF) conforme a los plazos legales vigentes.

---

## 4. Listas Restrictivas y Personas Políticamente Expuestas (PEP)

**Artículo 11.** FinShield Bank consultará diariamente las listas OFAC, ONU, UE, SAT (Artículo 69-B CFF) y listas internas de bloqueo antes de autorizar cualquier operación.

**Artículo 12.** Coincidencia exacta o fuzzy score superior al 85% en listas restrictivas generará bloqueo automático de la operación y apertura de alerta CRITICAL en el módulo de fraude.

**Artículo 13.** Clientes clasificados como PEP nacionales o extranjeros serán sometidos a Enhanced Due Diligence (EDD) semestral, incluyendo verificación de origen de fondos y aprobación de la Dirección de Cumplimiento.

---

## 5. Monitoreo Transaccional y Detección de Fraude

**Artículo 14.** El motor de reglas FinShield Fraud Detection API evaluará cada transacción en tiempo real asignando un risk_score de 0 a 100. Decisiones automáticas:

| Rango risk_score | Decisión | Acción |
|------------------|----------|--------|
| 0–39 | ALLOW | Procesamiento normal |
| 40–69 | REVIEW | Retención temporal y revisión analista |
| 70–100 | BLOCK | Bloqueo y escalamiento a cumplimiento |

**Artículo 15.** Patrones de alerta prioritarios incluyen: velocity spike (>5 transacciones en 10 minutos), geolocalización inconsistente, cuentas nuevas (<30 días) con retiros superiores a **$200,000 MXN**, y operaciones hacia jurisdicciones de alto riesgo (lista GAFI actualizada trimestralmente).

**Artículo 16.** Toda alerta HIGH o CRITICAL deberá documentarse en un caso de investigación con número de referencia CASE-YYYY-NNNNN dentro de 48 horas.

---

## 6. Retención Documental y Trazabilidad

**Artículo 17.** Los expedientes KYC, evidencia de operaciones, alertas, dictámenes y reportes a autoridades se conservarán por un mínimo de **5 años** contados a partir del cierre de la relación comercial o de la operación reportada.

**Artículo 18.** Los logs de auditoría del API de fraude y del agente de consulta documental FinShield AI se retendrán por **7 años** en formato inmutable (JSON Lines) para fines de supervisión CNBV.

**Artículo 19.** La destrucción de documentación vencida requerirá acta firmada por Cumplimiento y Archivo Institucional.

---

## 7. Escalamiento y Roles de Cumplimiento

**Artículo 20.** El Oficial de Cumplimiento (OC) es el responsable final de la interpretación de esta política y de la comunicación con reguladores.

**Artículo 21.** Escalamiento obligatorio al OC cuando: (a) monto acumulado sospechoso supere **$1,000,000 MXN**; (b) exista vinculación con PEP sin EDD vigente; (c) se identifique posible terrorismo o proliferación de armas.

**Artículo 22.** El Comité de Riesgos se reunirá mensualmente para revisar métricas de alertas, falsos positivos y casos abiertos mayores a 15 días.

---

## 8. Sanciones Internas y Capacitación

**Artículo 23.** El incumplimiento de procedimientos PLD/FT por personal autorizado será sancionado conforme al Reglamento Interno de Trabajo, incluyendo amonestaciones, suspensión o terminación laboral según gravedad.

**Artículo 24.** Todo colaborador con acceso a sistemas transaccionales deberá completar capacitación PLD/FT anual con calificación mínima de 80%.

**Artículo 25.** Proveedores críticos deberán firmar cláusulas PLD/FT y permitir auditorías anuales de FinShield Bank.

---

## 9. Revisión y Vigencia

**Artículo 26.** Esta política será revisada anualmente o cuando la CNBV o la UIF emitan nuevas disposiciones.

**Artículo 27.** Vigencia a partir del 1 de enero de 2026. Sustituye la versión 3.1 de julio 2025.

**Contacto de cumplimiento:** cumplimiento@finshield.internal | Ext. 4400
