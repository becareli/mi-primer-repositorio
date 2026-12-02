# Decisión: embudo comercial para equipamientos de uso público

Fecha: 2 de diciembre de 2026 · Complementa a docs/ficha_diseno_funcional.md (RF-04, RF-06 y RF-11 a RF-14) y a docs/decision-arquitectura.md (elección de modelo).

## Decisión

El servicio deja de ser un chat que el arquitecto aprueba respuesta por respuesta y pasa a ser un **recorrido corto, calculado en Python, que termina en un presupuesto del informe favorable**. El arquitecto ya no atiende consultas gratuitas: su único tiempo manual es **validar presupuestos** de clientes ya calificados.

## A quién sirve

Mandantes, inmobiliarias y arquitectos con proyectos de uso público y equipamiento (jardines infantiles, colegios, edificios de oficinas, salud, comercio). Para ellos el informe suele ser **obligatorio por ley**: no comparan ahorro ni rapidez contra un trámite sin revisor. Lo que buscan es certeza de cumplimiento y un precio claro. Por eso el ahorro del 30 % de los derechos se informa, pero no se usa como argumento de venta.

## Recorrido

```mermaid
flowchart TD
  A["Interesado: arquitecto, inmobiliaria o mandante"] --> B["1. Carga de ocupación y uso público (Python)"]
  B --> C["2. ¿Requiere informe favorable? Norma citada"]
  C -->|Sí| D["3. Derechos municipales con y sin descuento 30 %"]
  C -->|No| Z["Cierre cortés, sin presupuesto"]
  D --> E["4. Datos del proyecto: CIP, planta, superficies, materialidad, acta si existe"]
  E --> F["5. Presupuesto automático y triaje de complejidad (Python)"]
  F --> G["6. Arquitecto valida el presupuesto (única aprobación manual)"]
  G --> H["Cliente acepta: cuota 1 y checklist de observaciones"]
  H --> I["Cuota 2 contra informe favorable"]
```

Reparto de tareas: Python calcula carga, derechos, honorario y triaje. El modelo de lenguaje solo explica la base legal con la norma citada y, más adelante, puede ayudar a leer actas de observaciones. **Nunca decide un precio.**

## Honorario

- Piso: **$800.000 líquidos** más boleta de honorarios, en dos cuotas.
- Boleta bruta con retención de 15,25 %: 800.000 ÷ 0,8475 = **$943.953** (cuotas de $471.977 y $471.976).
- Cuota 1: al aprobarse el presupuesto; el producto es el **checklist de observaciones** del proyecto.
- Cuota 2: contra la **emisión del informe favorable**, no contra el permiso de edificación (las municipalidades pueden demorar el permiso).
- Recepción final: etapa separada, con informe nuevo y honorario estudiado de nuevo.
- Proyectos grandes: el honorario crece con los derechos (referencia comercial de unos 30 %, no es norma). Fórmula prevista: el mayor entre el piso y ese porcentaje. **El porcentaje exacto está pendiente.**
- Con boleta de honorarios no hay IVA. La retención se descuenta de lo que recibe el arquitecto y no encarece el trámite para el cliente.

## Proyectos de 1.ª categoría

Se aceptan y los revisa un revisor independiente de 1.ª categoría del equipo. Regla de transparencia: el presupuesto y el contrato indican **quién firma el informe**. El arquitecto sigue siendo el contacto. El umbral que define "1.ª categoría" y la comisión por derivación están pendientes.

## Datos y su estado

| Dato | Valor | Fuente | Estado |
|---|---|---|---|
| Tasas de derechos | 1,5 % obra nueva y ampliación; 1,0 % alteración, reparación, obra menor y reconstrucción; 0,75 % modificación de proyecto; 0,5 % demolición | LGUC art. 130 (texto de junio 2026) | VERIFICADO |
| Descuento por revisor | 30 % de los derechos (permiso y recepción) | LGUC art. 116 bis | VERIFICADO |
| Plazo de la DOM con revisor | 15 días hábiles en vez de 25 (30 en vez de 50 desde 1.000 personas) | LGUC art. 118 | VERIFICADO |
| Presupuesto de modificaciones | Proporcional a lo que cambia; con aumento de superficie, como ampliación | OGUC 5.1.14 | VERIFICADO |
| Acta de observaciones | Informe complementario del revisor, cada observación cita su norma; 60 días antes del rechazo | OGUC 1.4.9 | VERIFICADO |
| Tabla de costos unitarios 4.º trim. 2026 | Valor testigo $490.463/m² (clase A, cat. 1); factor 1,0336 | Modulor (cita el Oficio ORD. 558 del MINVU, 20-10-2026) | PENDIENTE: contrastar con el oficio oficial |
| Retención de boleta de honorarios | 15,25 % en 2026 | Dato del arquitecto | PENDIENTE: confirmar con el contador |
| Responsabilidad del revisor | LGUC dice solidaria; OGUC 1.2.5 dice subsidiaria | Textos oficiales | PENDIENTE: confirmar |
| Porcentaje del honorario, umbral de 1.ª categoría, comisión | Sin definir | Arquitecto | PENDIENTE |

## Qué ofrece este recorrido que otros no ofrecen

El estudio de competencia (docs/estudio_competencia.pdf, 2-12-2026) encontró calculadoras de carga y de derechos en otros sitios, pero **no encontró** un recorrido que una el evaluador "¿necesito revisor?", el presupuesto automático del informe y la validación de un revisor inscrito. La ventaja es el recorrido, no una calculadora aislada. Limitación: "no encontré" no prueba que no exista; antes de afirmarlo en público hay que revisarlo a mano.

Errores de otros que no se deben repetir, y que se convierten en casos de prueba:
- usar superficie construida en vez de útil para la carga;
- simplificar usos mixtos, asientos fijos y destinos no listados;
- publicar porcentajes sin fuente ni vigencia;
- no etiquetar el resultado como "estimación preliminar sujeta a revisión".

## Fuera del código

- El sitio muestra "desde $497.000", que contradice el piso de $800.000 líquidos. Corregirlo al tocar la web.
- Páginas por intención de búsqueda ("¿requiere revisor independiente?", carga de ocupación, derechos municipales, una por tipo de equipamiento), con fuentes oficiales y fecha de actualización.

## Qué no cambia en el programa

El MVP sigue siendo RF-01 a RF-05. Docker (H3) empaqueta el servicio tal como está. La etapa siguiente (RF-11 a RF-14) se construye después y no cuenta en las 40 horas.
